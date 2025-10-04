from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
import uvicorn
import pandas as pd
import io
import json
import duckdb
import os
import socket
from typing import Optional
from google import genai

# Import functions from the existing Streamlit app for reuse
from app import (
    setup_duckdb,
    setup_duckdb_from_database,
    get_database_schema,
    load_excel_sheets,
    clean_sql_query,
    generate_sql_from_question,
    execute_sql_and_explain,
    create_visualization_from_sql_result,
    clean_dataframe_for_json,
    robust_dataframe_to_csv,
    validate_and_clean_sql_result,
)

# Initialize Google AI client
gg_api = genai.Client(api_key="AIzaSyDpBN0bCQzZnr4RoF_i_XI8gHjS7uSQJZs")

def load_preloaded_datasets():
    """Load pre-existing datasets from the system"""
    datasets = {}
    
    # Check for common dataset files
    dataset_files = [
        'data/Dadri_Data_April.xlsx',
        'Dadri_Data_April.xlsx', 
        'dadri.xlsx',
        'dadri.xlsx'
    ]
    
    for file_path in dataset_files:
        try:
            if os.path.exists(file_path):
                if file_path.endswith('.xlsx'):
                    # Load Excel file with all sheets
                    excel_file = pd.ExcelFile(file_path)
                    sheets_data = {}
                    for sheet_name in excel_file.sheet_names:
                        sheets_data[sheet_name] = pd.read_excel(file_path, sheet_name=sheet_name)
                    datasets[f"preloaded_{len(datasets)}"] = {
                        'file_path': file_path,
                        'sheets_data': sheets_data,
                        'sheet_names': excel_file.sheet_names
                    }
                elif file_path.endswith('.csv'):
                    # Load CSV file
                    df = pd.read_csv(file_path)
                    datasets[f"preloaded_{len(datasets)}"] = {
                        'file_path': file_path,
                        'sheets_data': {file_path: df},
                        'sheet_names': [file_path]
                    }
        except Exception as e:
            print(f"Could not load {file_path}: {e}")
            continue
    
    return datasets

app = FastAPI(title="NTPC AI Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory file store keyed by a simple id
FILE_STORE = {}
COUNTER = 0

# Load pre-existing datasets
PRELOADED_DATASETS = load_preloaded_datasets()

# Keep a handle to the launched Streamlit process (best-effort)
STREAMLIT_PROCESS = None

def is_port_open(host: str, port: int, timeout_seconds: float = 0.5) -> bool:
    """Return True if TCP port is accepting connections."""
    try:
        with socket.create_connection((host, port), timeout=timeout_seconds):
            return True
    except Exception:
        return False

def classify_query_type(question: str) -> str:
    """
    Classify if the query is conversational (general) or data-related (needs SQL)
    Returns: 'conversational' or 'data_query'
    """
    question_lower = question.lower().strip()
    
    # Conversational patterns (only general greetings and capability questions)
    conversational_patterns = [
        'hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening',
        'how are you', 'what can you do', 'help', 'thanks', 'thank you',
        'bye', 'goodbye', 'see you', 'who are you', 'tell me about yourself',
        'what does this app do', 'how does this work', 'what are your capabilities'
    ]
    
    # Data-related patterns
    data_patterns = [
        'show me', 'find', 'get', 'list', 'count', 'sum', 'average', 'total',
        'maximum', 'minimum', 'max', 'min', 'group by', 'filter', 'where',
        'chart', 'graph', 'plot', 'visualize', 'analysis', 'analyze',
        'consumption', 'vendor', 'coal', 'stock', 'data', 'table', 'rows',
        'columns', 'values', 'records', 'dataset', 'excel', 'csv',
        'cost', 'price', 'value', 'amount', 'metric ton', 'ton', 'tonne',
        'per', 'rate', 'unit', 'gcv', 'calorific', 'grade', 'quality',
        'receipt', 'purchase', 'transaction', 'invoice', 'freight'
    ]
    
    # Check for data-related patterns first (higher priority)
    for pattern in data_patterns:
        if pattern in question_lower:
            return 'data_query'
    
    # Check for conversational patterns (lower priority)
    for pattern in conversational_patterns:
        if pattern in question_lower:
            return 'conversational'
    
    # If no clear pattern, use LLM to classify
    try:
        prompt = f"""Classify this user query as either 'conversational' or 'data_query'.

Query: "{question}"

Rules:
- 'conversational': General greetings, questions about capabilities, explanations, help requests, "what is", "who are you", "how are you"
- 'data_query': Questions asking for specific data, analysis, charts, calculations, statistics, costs, prices, quantities, trends, or information from the dataset

Examples of data_query:
- "what is the average coal cost per metric ton"
- "show me vendor details"
- "total consumption by month"
- "average GCV value"
- "coal stock levels"

Respond with only: conversational OR data_query"""
        
        resp = gg_api.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={"system_instruction": "You are a query classifier. Respond with only 'conversational' or 'data_query'."}
        )
        
        classification = resp.text.strip().lower()
        if 'conversational' in classification:
            return 'conversational'
        elif 'data_query' in classification:
            return 'data_query'
        else:
            return 'conversational'  # Default to conversational for safety
    except:
        return 'conversational'  # Default to conversational if LLM fails

def generate_conversational_response(question: str, file_id: Optional[str] = None) -> str:
    """
    Generate conversational response for general queries
    """
    question_lower = question.lower().strip()
    
    # Handle specific conversational patterns
    if any(greeting in question_lower for greeting in ['hello', 'hi', 'hey']):
        return "Hello! I'm your NTPC AI Assistant. I can help you analyze power plant data, generate insights, and create visualizations. Upload a file or ask me anything about your data!"
    
    elif any(phrase in question_lower for phrase in ['how are you', 'what can you do', 'help']):
        return "I'm doing great! I'm specialized in analyzing power plant data. I can help you with:\n\n• Upload and analyze Excel/CSV files\n• Generate SQL queries from natural language\n• Create visualizations and charts\n• Provide data insights and analysis\n• Answer questions about your datasets\n\nUpload a file to get started!"
    
    elif any(phrase in question_lower for phrase in ['thanks', 'thank you']):
        return "You're welcome! I'm here to help with all your data analysis needs. Feel free to ask me anything about your data!"
    
    elif any(phrase in question_lower for phrase in ['bye', 'goodbye', 'see you']):
        return "Goodbye! Feel free to come back anytime you need help with data analysis. Have a great day!"
    
    elif file_id and file_id in FILE_STORE:
        # If file is uploaded, provide context-aware response
        sheets_data = FILE_STORE[file_id]
        sheet_names = list(sheets_data.keys())
        return f"I can help you analyze your uploaded data! You have {len(sheet_names)} sheet(s): {', '.join(sheet_names)}. Ask me specific questions about your data like 'Show me the top vendors' or 'What's the average consumption?'"
    
    elif os.path.exists("dadri_data.db"):
        # If persistent database is available, mention it
        return f"✅ **Preloaded NTPC Dadri data available!** I have access to comprehensive coal data including vendor details, consumption patterns, and stock information. You can ask me questions like 'Show me coal vendors details' or 'What are the top vendors?'"
    
    elif PRELOADED_DATASETS:
        # If preloaded data is available, mention it
        first_dataset = list(PRELOADED_DATASETS.values())[0]
        sheet_names = first_dataset["sheet_names"]
        file_name = os.path.basename(first_dataset["file_path"])
        return f"I have access to preloaded NTPC data from '{file_name}' with {len(sheet_names)} sheet(s): {', '.join(sheet_names)}. You can ask me questions about this data like 'Show me coal consumption trends' or 'What are the top vendors?'"
    
    else:
        # Use LLM for other conversational queries
        try:
            prompt = f"""You are a helpful NTPC AI Assistant. Respond to this user query in a conversational, friendly manner.

User query: "{question}"

Guidelines:
- Be helpful and informative
- Mention that you can analyze power plant data
- Encourage users to upload files for data analysis
- Keep responses concise and friendly
- Don't try to generate SQL or analyze data for general questions"""
            
            resp = gg_api.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"system_instruction": "You are a friendly AI assistant for NTPC power plant data analysis."}
            )
            return resp.text.strip()
        except:
            return "I'm here to help you with power plant data analysis! Upload a file and ask me specific questions about your data."


@app.get("/health")
async def health():
    return {"ok": True}

@app.get("/datasets")
async def get_available_datasets():
    """Get information about available datasets (preloaded and uploaded)"""
    datasets_info = []
    
    # Add preloaded datasets
    for dataset_id, dataset_info in PRELOADED_DATASETS.items():
        datasets_info.append({
            "id": dataset_id,
            "type": "preloaded",
            "file_path": dataset_info["file_path"],
            "sheets": dataset_info["sheet_names"],
            "sheet_count": len(dataset_info["sheet_names"])
        })
    
    # Add uploaded datasets
    for file_id, sheets_data in FILE_STORE.items():
        datasets_info.append({
            "id": file_id,
            "type": "uploaded",
            "sheets": list(sheets_data.keys()),
            "sheet_count": len(sheets_data)
        })
    
    return {
        "success": True,
        "datasets": datasets_info,
        "total_datasets": len(datasets_info),
        "has_preloaded": len(PRELOADED_DATASETS) > 0
    }


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    global COUNTER
    try:
        content = await file.read()
        buffer = io.BytesIO(content)
        filename_lower = (file.filename or "").lower()
        if filename_lower.endswith('.xlsx') or filename_lower.endswith('.xls'):
            xls = pd.ExcelFile(buffer)
            sheets_data = {}
            for sheet_name in xls.sheet_names:
                # Read using the ExcelFile handle (do not reuse exhausted buffer)
                sheets_data[sheet_name] = pd.read_excel(xls, sheet_name=sheet_name)
        else:
            buffer.seek(0)
            df = pd.read_csv(buffer)
            sheets_data = {file.filename: df}
        COUNTER += 1
        file_id = f"file_{COUNTER}"
        FILE_STORE[file_id] = sheets_data
        return JSONResponse({
            "success": True,
            "message": "File uploaded",
            "data": {"file_id": file_id, "sheets": list(sheets_data.keys())}
        })
    except Exception as e:
        # Return explicit error to help diagnose client issues
        return JSONResponse({"success": False, "message": f"Upload failed: {str(e)}"}, status_code=400)


@app.post("/query")
async def query(question: str = Form(...), file_id: Optional[str] = Form(None)):
    try:
        # First classify the query type
        query_type = classify_query_type(question)
        
        if query_type == 'conversational':
            # Handle conversational queries
            response_text = generate_conversational_response(question, file_id)
            return JSONResponse({
                "success": True,
                "query_type": "conversational",
                "response": response_text,
                "explanation": response_text,
                "sql_query": None,
                "results": None,
                "visualization": None,
            })
        
        # Handle data queries - check for file_id or use preloaded data
        sheets_data = None
        data_source = None
        
        if file_id and file_id in FILE_STORE:
            # Use uploaded file
            sheets_data = FILE_STORE[file_id]
            data_source = f"uploaded file {file_id}"
        elif PRELOADED_DATASETS:
            # Use first available preloaded dataset
            first_dataset = list(PRELOADED_DATASETS.values())[0]
            sheets_data = first_dataset["sheets_data"]
            data_source = f"preloaded dataset: {first_dataset['file_path']}"
        else:
            return JSONResponse({
                "success": False, 
                "error": "Please upload a data file first to analyze data. For general questions, I can help without a file!",
                "query_type": "data_query"
            }, status_code=400)

        # Process data query with DuckDB - try persistent database first
        con = None
        sql_query = None
        clean_sql = None
        result_df = None
        explanation = None
        error = None
        
        # Try persistent database first
        if os.path.exists("dadri_data.db"):
            try:
                con = setup_duckdb_from_database("dadri_data.db")
                if con is not None:
                    # Try LLM-based SQL generation first
                    try:
                        sql_query = generate_sql_from_question(question, con)
                        clean_sql = clean_sql_query(sql_query)
                        result_df, explanation, error = execute_sql_and_explain(con, clean_sql, question)
                    except Exception as llm_error:
                        print(f"LLM SQL generation failed: {llm_error}")
                        # Fallback to rule-based SQL generation
                        from app import generate_fallback_sql
                        sql_query = generate_fallback_sql(question, con)
                        clean_sql = clean_sql_query(sql_query)
                        result_df, explanation, error = execute_sql_and_explain(con, clean_sql, question)
            except Exception as e:
                print(f"Persistent database query failed: {e}")
                if con:
                    con.close()
                con = None
        
        # Fallback to uploaded/preloaded data if persistent database fails
        if con is None or error:
            try:
                con = setup_duckdb(sheets_data)
                sql_query = generate_sql_from_question(question, con, sheets_data)
                clean_sql = clean_sql_query(sql_query)
                result_df, explanation, error = execute_sql_and_explain(con, clean_sql, question)
            except Exception as e:
                error = f"Database query failed: {str(e)}"
        
        if con:
            con.close()
        
        if error:
            return JSONResponse({
                "success": False, 
                "error": error, 
                "sql_query": clean_sql,
                "query_type": "data_query"
            })
        
        # Build optional visualization using Plotly (serialized to JSON)
        visualization_json = None
        try:
            import plotly.io as pio
            from plotly.utils import PlotlyJSONEncoder
            fig = create_visualization_from_sql_result(result_df, question)
            # Robust serialization to handle pandas/numpy/datetime types
            visualization_json = json.dumps(fig, cls=PlotlyJSONEncoder)
        except Exception:
            visualization_json = None
        
        # Ensure query results are JSON-serializable using our robust cleaning functions
        try:
            # Use our robust data cleaning function
            cleaned_df = validate_and_clean_sql_result(result_df)
            results_payload = cleaned_df.to_dict(orient="records")
        except Exception as e:
            print(f"JSON serialization error: {e}")
            # Ultimate fallback - create simple error response
            results_payload = [{"error": "Data processing failed", "message": str(e)}]
        
        return JSONResponse({
            "success": True,
            "query_type": "data_query",
            "sql_query": clean_sql,
            "results": results_payload,
            "explanation": explanation,
            "visualization": visualization_json,
        })
    except Exception as e:
        # Avoid 500s; return structured error for the client to display
        return JSONResponse({"success": False, "error": f"Server error: {str(e)}"})


@app.post("/chat")
async def chat(message: str = Form(...), file_id: Optional[str] = Form(None)):
    # Use the same logic as /query endpoint
    return await query(question=message, file_id=file_id)

@app.post("/launch-dashboard")
async def launch_dashboard():
    """Launch the try.py Streamlit app and return the embedded URL.

    This version is non-blocking and returns immediately to avoid client timeouts.
    """
    try:
        import subprocess
        import sys
        import os
        import threading
        import time
        import requests
        
        # Check if dashboard file exists
        dashboard_file = "try.py"
        if not os.path.exists(dashboard_file):
            return JSONResponse({
                "success": False,
                "error": "try.py file not found"
            })
        
        # Check if dadri.xlsx exists (required by try.py)
        if not os.path.exists("dadri.xlsx"):
            return JSONResponse({
                "success": False,
                "error": "dadri.xlsx file not found (required by try.py)"
            })
        
        # If already running, return immediately
        if is_port_open("127.0.0.1", 8501) or is_port_open("localhost", 8501):
            return JSONResponse({
                "success": True,
                "message": "Dashboard already running",
                "url": "http://localhost:8501",
                "embedded_url": "http://localhost:8501"
            })
        
        # Launch Streamlit in background (non-blocking)
        creationflags = 0
        try:
            # On Windows, detach process so it does not block or die with parent
            if os.name == "nt":
                creationflags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            cmd = [
                sys.executable, "-m", "streamlit", "run",
                dashboard_file,
                "--server.port", "8501",
                "--server.headless", "true",
                "--browser.gatherUsageStats", "false",
                "--server.enableCORS", "false",
                "--server.enableXsrfProtection", "false"
            ]
            global STREAMLIT_PROCESS
            STREAMLIT_PROCESS = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creationflags,
            )
        except Exception as e:
            return JSONResponse({
                "success": False,
                "error": f"Failed to spawn Streamlit: {str(e)}"
            })

        # Wait up to 15 seconds for the port to become ready to reduce frontend refusals
        for _ in range(15):
            if is_port_open("127.0.0.1", 8501) or is_port_open("localhost", 8501):
                return JSONResponse({
                    "success": True,
                    "message": "Dashboard launched successfully",
                    "url": "http://localhost:8501",
                    "embedded_url": "http://localhost:8501"
                })
            time.sleep(1)

        return JSONResponse({
            "success": False,
            "error": "Streamlit failed to start within 15 seconds"
        })
        
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": f"Failed to launch dashboard: {str(e)}"
        })

@app.get("/dashboard")
async def serve_dashboard():
    """Serve the dashboard launcher HTML page"""
    try:
        with open("dashboard_launcher.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        return JSONResponse({
            "error": "Dashboard launcher not found"
        }, status_code=404)

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)


