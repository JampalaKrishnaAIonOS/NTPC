import os
import pandas as pd
import duckdb
import json
import numpy as np
import io
from decimal import Decimal
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from google import genai

# Initialize Google AI client
gg_api = genai.Client(api_key="AIzaSyDpBN0bCQzZnr4RoF_i_XI8gHjS7uSQJZs")

def clean_dataframe_for_json(df):
    """
    Clean dataframe to ensure JSON serialization compatibility.
    Handles inf, -inf, NaN values, timestamps, and other problematic data types.
    """
    df_clean = df.copy()
    
    for col in df_clean.columns:
        if df_clean[col].dtype in ['float64', 'float32']:
            # Replace inf, -inf with None (which becomes null in JSON)
            df_clean[col] = df_clean[col].replace([np.inf, -np.inf], None)
            # Replace NaN with None
            df_clean[col] = df_clean[col].where(pd.notnull(df_clean[col]), None)
            # Convert very large floats to strings to avoid JSON overflow
            max_float = 1e15  # Safe limit for JSON
            min_float = -1e15
            df_clean[col] = df_clean[col].where(
                (df_clean[col] <= max_float) & (df_clean[col] >= min_float),
                df_clean[col].astype(str)
            )
        elif df_clean[col].dtype == 'object':
            # Handle object columns that might contain problematic values
            df_clean[col] = df_clean[col].astype(str)
            # Replace string representations of inf/nan
            df_clean[col] = df_clean[col].replace(['inf', '-inf', 'nan', 'NaN', 'None'], None)
        elif df_clean[col].dtype in ['int64', 'int32', 'int8', 'int16']:
            # Convert large integers to strings to avoid JSON overflow
            max_int = 2**53 - 1  # JavaScript safe integer limit
            min_int = -(2**53 - 1)
            df_clean[col] = df_clean[col].where(
                (df_clean[col] <= max_int) & (df_clean[col] >= min_int),
                df_clean[col].astype(str)
            )
        elif 'bigint' in str(df_clean[col].dtype).lower():
            # Handle BIGINT columns specifically
            df_clean[col] = df_clean[col].astype(str)
        elif 'datetime' in str(df_clean[col].dtype).lower() or 'timestamp' in str(df_clean[col].dtype).lower():
            # Handle datetime/timestamp columns - convert to ISO format strings
            df_clean[col] = df_clean[col].dt.strftime('%Y-%m-%d %H:%M:%S')
        elif pd.api.types.is_datetime64_any_dtype(df_clean[col]):
            # Handle pandas datetime columns
            df_clean[col] = df_clean[col].dt.strftime('%Y-%m-%d %H:%M:%S')
    
    return df_clean

def safe_json_serialize(obj):
    """
    Safely serialize objects to JSON, handling problematic values including timestamps.
    """
    def json_serializer(obj):
        if isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            # Check if integer is too large for JSON
            if abs(int(obj)) > 2**53 - 1:
                return str(obj)
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32)):
            if np.isnan(obj) or np.isinf(obj):
                return None
            # Check if float is too large for JSON
            if abs(float(obj)) > 1e15:
                return str(obj)
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif pd.isna(obj):
            return None
        elif isinstance(obj, Decimal):
            # Check if Decimal is too large
            if abs(float(obj)) > 1e15:
                return str(obj)
            return float(obj)
        elif hasattr(obj, 'dtype') and 'bigint' in str(obj.dtype).lower():
            return str(obj)
        elif isinstance(obj, (datetime, pd.Timestamp)):
            # Handle datetime objects
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        elif hasattr(obj, 'dtype') and 'datetime' in str(obj.dtype).lower():
            # Handle datetime columns
            return str(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
    
    try:
        return json.dumps(obj, default=json_serializer, ensure_ascii=False)
    except (TypeError, ValueError) as e:
        # Fallback: convert to string representation
        return json.dumps(str(obj), ensure_ascii=False)

def robust_dataframe_to_csv(df, max_rows=None):
    """
    Convert dataframe to CSV string with robust error handling.
    """
    try:
        # Clean the dataframe first
        df_clean = clean_dataframe_for_json(df)
        
        # Limit rows if specified
        if max_rows and len(df_clean) > max_rows:
            df_clean = df_clean.head(max_rows)
        
        # Convert to CSV with error handling
        csv_buffer = io.StringIO()
        df_clean.to_csv(csv_buffer, index=False, na_rep='NULL')
        return csv_buffer.getvalue()
    except Exception as e:
        # Fallback: create a simple representation
        try:
            return f"Data conversion error: {str(e)}\nColumns: {list(df.columns)}\nRows: {len(df)}"
        except:
            return "Unable to process data"

def validate_and_clean_sql_result(result_df):
    """
    Validate and clean SQL query results to prevent JSON serialization errors.
    """
    if result_df is None or result_df.empty:
        return pd.DataFrame({'message': ['No data found']})
    
    try:
        # Clean the dataframe
        cleaned_df = clean_dataframe_for_json(result_df)
        
        # Additional validation
        if len(cleaned_df) > 10000:  # Limit very large results
            cleaned_df = cleaned_df.head(10000)
        
        return cleaned_df
    except Exception as e:
        return pd.DataFrame({'error': [f'Data processing failed: {str(e)}']})

def setup_duckdb_from_database(db_path="dadri_data.db"):
    """Setup DuckDB connection to persistent database"""
    if not os.path.exists(db_path):
        return None
    
    try:
        con = duckdb.connect(db_path)
        return con
    except Exception as e:
        return None

def get_database_schema(con):
    """Get schema information from the persistent database"""
    try:
        # Get table metadata
        metadata_query = "SELECT original_name, table_name, rows, columns, dtypes FROM table_metadata"
        metadata_df = con.execute(metadata_query).df()
        
        schema_info = {}
        for _, row in metadata_df.iterrows():
            original_name = row['original_name']
            table_name = row['table_name']
            rows = row['rows']
            columns = json.loads(row['columns'])
            dtypes = json.loads(row['dtypes'])
            
            schema_info[original_name] = {
                'table_name': table_name,
                'rows': rows,
                'columns': columns,
                'dtypes': dtypes
            }
        
        return schema_info
    except Exception as e:
        return {}

def setup_duckdb(sheets_data=None):
    """Setup DuckDB - now uses persistent database by default"""
    # Try to use persistent database first
    con = setup_duckdb_from_database()
    if con is not None:
        return con
    
    # Fallback to old method if database doesn't exist
    if sheets_data is None:
        return None
    
    con = duckdb.connect()
    
    # Register each sheet as a table with optimized data types
    for sheet_name, df in sheets_data.items():
        # Clean sheet name for SQL (remove spaces, special chars, and problematic characters)
        clean_name = sheet_name.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace('@', 'at').replace('#', 'hash').replace('%', 'pct').replace('+', 'plus').replace('=', 'eq').replace('!', 'excl').replace('?', 'q').replace('*', 'star').replace('^', 'caret').replace('~', 'tilde').replace('`', 'backtick').replace('|', 'pipe').replace('\\', 'backslash').replace('/', 'slash').replace(':', 'colon').replace(';', 'semicolon').replace('"', 'quote').replace("'", 'apostrophe').replace('<', 'lt').replace('>', 'gt').replace(',', 'comma').replace('.', 'dot')
        
        # Optimize dataframe for DuckDB
        df_optimized = df.copy()
        
        # Convert object columns to string to avoid mixed types
        for col in df_optimized.columns:
            if df_optimized[col].dtype == 'object':
                df_optimized[col] = df_optimized[col].astype(str)
        
        # Register the optimized dataframe
        con.register(clean_name, df_optimized)
    
    return con

def load_excel_sheets(uploaded_file):
    """Load all sheets from Excel file"""
    try:
        if uploaded_file.name.endswith(".xlsx"):
            # Read all sheets
            excel_file = pd.ExcelFile(uploaded_file)
            sheets_data = {}
            for sheet_name in excel_file.sheet_names:
                sheets_data[sheet_name] = pd.read_excel(uploaded_file, sheet_name=sheet_name)
            return sheets_data, excel_file.sheet_names
        else:
            # For CSV files, treat as single sheet
            df = pd.read_csv(uploaded_file)
            return {uploaded_file.name: df}, [uploaded_file.name]
    except Exception as e:
        return None, None

def generate_sql_from_question(question: str, con=None, sheets_data: dict = None) -> str:
    """Use LLM to generate SQL query from natural language question based on database schema."""
    try:
        # Get schema from database if available
        if con is not None:
            schema_info = get_database_schema(con)
            if schema_info:
                tables_schema = []
                for original_name, info in schema_info.items():
                    tables_schema.append({
                        "table": info['table_name'], 
                        "columns": info['columns']
                    })
            else:
                # Fallback to sheets_data if schema not available
                if sheets_data is None:
                    raise Exception("No schema information available")
                tables_schema = []
                for sheet_name, df in sheets_data.items():
                    clean_name = sheet_name.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace('@', 'at').replace('#', 'hash').replace('%', 'pct').replace('+', 'plus').replace('=', 'eq').replace('!', 'excl').replace('?', 'q').replace('*', 'star').replace('^', 'caret').replace('~', 'tilde').replace('`', 'backtick').replace('|', 'pipe').replace('\\', 'backslash').replace('/', 'slash').replace(':', 'colon').replace(';', 'semicolon').replace('"', 'quote').replace("'", 'apostrophe').replace('<', 'lt').replace('>', 'gt').replace(',', 'comma').replace('.', 'dot')
                    col_list = [str(c) for c in df.columns]
                    tables_schema.append({"table": clean_name, "columns": col_list})
        else:
            # Use sheets_data as fallback
            if sheets_data is None:
                raise Exception("No database connection or sheets data provided")
            tables_schema = []
            for sheet_name, df in sheets_data.items():
                clean_name = sheet_name.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace('@', 'at').replace('#', 'hash').replace('%', 'pct').replace('+', 'plus').replace('=', 'eq').replace('!', 'excl').replace('?', 'q').replace('*', 'star').replace('^', 'caret').replace('~', 'tilde').replace('`', 'backtick').replace('|', 'pipe').replace('\\', 'backslash').replace('/', 'slash').replace(':', 'colon').replace(';', 'semicolon').replace('"', 'quote').replace("'", 'apostrophe').replace('<', 'lt').replace('>', 'gt').replace(',', 'comma').replace('.', 'dot')
                col_list = [str(c) for c in df.columns]
                tables_schema.append({"table": clean_name, "columns": col_list})

        # Build schema text
        schema_lines = []
        for t in tables_schema:
            schema_lines.append(f"Table: {t['table']}\nColumns: {t['columns']}")
        schema_text = "\n\n".join(schema_lines)

        prompt = f"""You are a SQL expert for DuckDB. Convert the user's question into a single valid SQL query.

DATABASE SCHEMA (no data, only names):
{schema_text}

INSTRUCTIONS:
- Use EXACT table and column names from the schema above.
- Prefer the most relevant table(s) and columns for the question.
- If aggregation is implied, include proper GROUP BY.
- Add ORDER BY when it improves readability.
- Return ONLY the SQL (no explanations or markdown).
- If the question asks for "details" or "information", use SELECT * with LIMIT 100.
- For vendor-related questions, look for columns containing 'vendor', 'supplier', 'company'.
- For coal-related questions, look for columns containing 'coal', 'type', 'consumption'.
- For consumption questions, use Daywise_CoalConsumption table.
- For cost questions, use Daywise_CoalReceipt_CandFCost table.
- For date-related questions, look for date columns and use appropriate date functions.
- The main vendor data is in Daywise_CoalReceipt_CandFCost table with columns like 'Coal Vendor', 'Vendor Id'.
- For consumption analysis, use Daywise_CoalConsumption table with consumption data.
- For highest/lowest values, use MAX() or MIN() functions with appropriate columns."""

        messages = [
            {"role": "system", "content": "You convert natural language into a single DuckDB SQL query using only the provided table and column names."},
            {"role": "user", "content": f"Question: {question}\n\n{prompt}"}
        ]

        resp = gg_api.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages[1]['content'],
            config = {"system_instruction" : messages[0]['content']}
        )

        return resp.text.strip()
    
    except Exception as e:
        print(f"SQL generation error: {str(e)}")
        # Fallback: generate a simple query based on question analysis
        return generate_fallback_sql(question, con, sheets_data)

def generate_fallback_sql(question: str, con=None, sheets_data: dict = None) -> str:
    """Generate a fallback SQL query when LLM fails."""
    question_lower = question.lower()
    
    # Try to get schema from database first
    if con is not None:
        try:
            schema_info = get_database_schema(con)
            if schema_info:
                # Find the most relevant table from database schema
                best_table = None
                best_score = 0
                
                for original_name, info in schema_info.items():
                    score = 0
                    sheet_lower = original_name.lower()
                    
                    # Score based on sheet name relevance
                    if any(keyword in sheet_lower for keyword in ['coal', 'vendor', 'consumption', 'stock']):
                        score += 2
                    if any(keyword in question_lower for keyword in ['vendor', 'coal', 'details', 'information', 'consumption', 'cost']):
                        score += 1
                        
                    # Score based on column relevance
                    for col in info['columns']:
                        col_lower = str(col).lower()
                        if any(keyword in col_lower for keyword in ['vendor', 'coal', 'company', 'supplier', 'consumption', 'cost', 'date']):
                            score += 1
                    
                    if score > best_score:
                        best_score = score
                        best_table = info['table_name']
                
                if best_table:
                    # Generate specific queries based on question type
                    if 'consumption' in question_lower and 'highest' in question_lower:
                        return f"SELECT * FROM {best_table} ORDER BY \"Consumption\" DESC LIMIT 1"
                    elif 'consumption' in question_lower and 'day' in question_lower:
                        return f"SELECT \"Date\", \"Consumption\" FROM {best_table} ORDER BY \"Consumption\" DESC LIMIT 1"
                    elif 'cost' in question_lower:
                        return f"SELECT * FROM {best_table} LIMIT 100"
                    else:
                        return f"SELECT * FROM {best_table} LIMIT 100"
                else:
                    # Ultimate fallback - use first table
                    first_table = list(schema_info.values())[0]['table_name']
                    return f"SELECT * FROM {first_table} LIMIT 50"
        except:
            pass
    
    # Fallback to sheets_data method
    if sheets_data is not None:
        # Find the most relevant table
        best_table = None
        best_score = 0
        
        for sheet_name, df in sheets_data.items():
            score = 0
            sheet_lower = sheet_name.lower()
            
            # Score based on sheet name relevance
            if any(keyword in sheet_lower for keyword in ['coal', 'vendor', 'consumption', 'stock']):
                score += 2
            if any(keyword in question_lower for keyword in ['vendor', 'coal', 'details', 'information', 'consumption', 'cost']):
                score += 1
                
            # Score based on column relevance
            for col in df.columns:
                col_lower = str(col).lower()
                if any(keyword in col_lower for keyword in ['vendor', 'coal', 'company', 'supplier', 'consumption', 'cost', 'date']):
                    score += 1
            
            if score > best_score:
                best_score = score
                best_table = sheet_name
        
        if best_table:
            clean_name = best_table.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and')
            return f"SELECT * FROM {clean_name} LIMIT 100"
        else:
            # Ultimate fallback
            first_table = list(sheets_data.keys())[0]
            clean_name = first_table.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and')
            return f"SELECT * FROM {clean_name} LIMIT 50"
    
    # Last resort fallback
    return "SELECT * FROM Daywise_CoalConsumption LIMIT 50"

def clean_sql_query(sql_query: str) -> str:
    """Clean SQL query by removing markdown code blocks and extra formatting"""
    # Remove markdown code blocks
    sql_query = sql_query.strip()
    if sql_query.startswith('```sql'):
        sql_query = sql_query[6:]
    elif sql_query.startswith('```'):
        sql_query = sql_query[3:]
    
    if sql_query.endswith('```'):
        sql_query = sql_query[:-3]
    
    # Remove any leading/trailing whitespace and newlines
    sql_query = sql_query.strip()
    
    # Remove any extra text before the SQL
    lines = sql_query.split('\n')
    sql_lines = []
    in_sql = False
    
    for line in lines:
        line = line.strip()
        if line.upper().startswith(('SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP')):
            in_sql = True
        
        if in_sql:
            sql_lines.append(line)
    
    return '\n'.join(sql_lines).strip()

def execute_sql_and_explain(con, sql_query: str, question: str) -> tuple:
    """Execute SQL query and get explanation from LLM based ONLY on the returned results."""
    try:
        clean_query = clean_sql_query(sql_query)
        result_df = con.execute(clean_query).df()

        # Validate and clean the results to prevent JSON serialization errors
        result_df = validate_and_clean_sql_result(result_df)

        # Create a compact textual representation of ONLY the results
        # Use robust CSV conversion
        max_rows_for_llm = 50
        if len(result_df) <= max_rows_for_llm:
            results_text = robust_dataframe_to_csv(result_df)
        else:
            head_text = robust_dataframe_to_csv(result_df.head(25))
            tail_text = robust_dataframe_to_csv(result_df.tail(25))
            results_text = f"HEAD(25):\n{head_text}\n\nTAIL(25):\n{tail_text}"

        # Ensure results_text is not empty or problematic
        if not results_text or len(results_text.strip()) == 0:
            results_text = "No data returned from query"

        # Try to get LLM explanation, but don't fail if LLM is unavailable
        try:
            messages = [
                {"role": "system", "content": "You are a data analyst. Given ONLY the query results, provide concise insights and key takeaways."},
                {"role": "user", "content": results_text}
            ]

            resp = gg_api.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages[1]['content'],
                config = {"system_instruction" : messages[0]['content']}
            )
            explanation = resp.text.strip()
        except Exception as llm_error:
            print(f"LLM explanation failed: {llm_error}")
            # Provide a simple fallback explanation
            explanation = f"Query returned {len(result_df)} rows with {len(result_df.columns)} columns. Data includes: {', '.join(list(result_df.columns)[:5])}..."

        return result_df, explanation, None

    except Exception as e:
        error_msg = f"Query execution error: {str(e)}"
        return None, None, error_msg

def create_visualization_from_sql_result(result_df: pd.DataFrame, question: str):
    """
    Auto-select a best-fit Plotly chart based on data shape and question intent.
    Rules implemented:
      - Single metric across categories -> Bar chart (sorted desc)
      - Category share -> Pie chart
      - Time-based metric -> Line chart
      - Two numeric metrics across categories -> Grouped bar
      - Trends per item over time -> Multi-line (color by item)
      - Fallbacks to histogram or bar of value counts
    """
    df = result_df.copy()
    cols = list(df.columns)
    if len(cols) == 0:
        return go.Figure()

    # Helpers
    def is_time(s: pd.Series) -> bool:
        try:
            if pd.api.types.is_datetime64_any_dtype(s) or 'datetime' in str(s.dtype).lower() or 'timestamp' in str(s.dtype).lower():
                return True
            # Attempt parse for object types
            if s.dtype == 'object':
                parsed = pd.to_datetime(s, errors='coerce', infer_datetime_format=True)
                return parsed.notna().mean() > 0.7
        except Exception:
            return False
        return False

    def is_numeric_like(s: pd.Series) -> bool:
        if pd.api.types.is_numeric_dtype(s):
            return True
        try:
            converted = pd.to_numeric(s, errors='coerce')
            return converted.notna().mean() > 0.7
        except Exception:
            return False

    def num_cols(d: pd.DataFrame):
        return [c for c in d.columns if is_numeric_like(d[c])]

    def cat_cols(d: pd.DataFrame):
        return [c for c in d.columns if not pd.api.types.is_numeric_dtype(d[c])]

    q = (question or '').lower()
    mentions_share = any(k in q for k in ['share', 'percentage', '%', 'distribution', 'proportion', 'contribution', 'share of', 'market share'])
    mentions_trend = any(k in q for k in ['trend', 'over time', 'time', 'per month', 'per day'])

    # Detect shapes
    numeric_columns = num_cols(df)
    categorical_columns = cat_cols(df)
    time_columns = [c for c in cols if is_time(df[c])]

    fig = None

    # Trends per item over time -> need time, category, numeric
    if time_columns and numeric_columns and categorical_columns:
        t = time_columns[0]
        # pick a category that is not time and not numeric
        cat = [c for c in categorical_columns if c != t][0]
        y = numeric_columns[0]
        df_sorted = df.sort_values(by=t)
        # ensure numeric
        df_sorted[y] = pd.to_numeric(df_sorted[y], errors='coerce')
        fig = px.line(df_sorted, x=t, y=y, color=cat, markers=True, hover_data=cols)

    # Time-based metric -> line
    if fig is None and time_columns and numeric_columns:
        t = time_columns[0]
        y = numeric_columns[0]
        df_sorted = df.sort_values(by=t)
        df_sorted[y] = pd.to_numeric(df_sorted[y], errors='coerce')
        fig = px.line(df_sorted, x=t, y=y, markers=True, hover_data=cols)

    # Category share -> pie (top 10)
    if fig is None and mentions_share and categorical_columns and numeric_columns:
        cat = categorical_columns[0]
        y = numeric_columns[0]
        df[y] = pd.to_numeric(df[y], errors='coerce')
        # Avoid numeric_only for compatibility across pandas versions
        agg = df.groupby(cat, dropna=False)[y].sum().reset_index().sort_values(y, ascending=False)
        fig = px.pie(agg.head(10), names=cat, values=y, hole=0.3)

    # Single metric across categories -> bar
    if fig is None and categorical_columns and numeric_columns and (len(numeric_columns) == 1 or len(categorical_columns) >= 1):
        cat = categorical_columns[0]
        y = numeric_columns[0]
        df[y] = pd.to_numeric(df[y], errors='coerce')
        agg = df.groupby(cat, dropna=False)[y].sum(numeric_only=True).reset_index().sort_values(y, ascending=False)
        fig = px.bar(agg.head(25), x=cat, y=y, hover_data=list(agg.columns))

    # Two metrics comparison -> grouped bar across first categorical if available else index
    if fig is None and len(numeric_columns) >= 2:
        y1, y2 = numeric_columns[:2]
        # If no category, create one row label
        if not categorical_columns:
            df['_item'] = [f'Row {i+1}' for i in range(len(df))]
            categorical_columns = ['_item']
        cat = categorical_columns[0]
        df[y1] = pd.to_numeric(df[y1], errors='coerce')
        df[y2] = pd.to_numeric(df[y2], errors='coerce')
        # Avoid numeric_only for compatibility across pandas versions
        agg = df.groupby(cat, dropna=False)[[y1, y2]].sum().reset_index()
        fig = px.bar(agg, x=cat, y=[y1, y2], barmode='group', hover_data=list(agg.columns))

    # Fallbacks
    if fig is None and len(cols) == 1:
        col = cols[0]
        if pd.api.types.is_numeric_dtype(df[col]):
            fig = px.histogram(df, x=col, nbins=20)
        else:
            vc = df[col].value_counts().reset_index().rename(columns={"index": col, col: "count"})
            fig = px.bar(vc.head(20), x=col, y="count")

    if fig is None and len(cols) >= 2:
        fig = px.scatter(df, x=cols[0], y=cols[1], hover_data=cols)

    # Final touches
    fig.update_layout(
        margin=dict(l=10, r=10, t=40, b=10),
        hovermode='x unified'
    )
    return fig
