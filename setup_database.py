#!/usr/bin/env python3
"""
Database Setup Script
Creates a persistent DuckDB database with pre-loaded Excel data.
This eliminates the need to process Excel files on every query.
"""

import os
import pandas as pd
import duckdb
import json
import numpy as np
from pathlib import Path

def clean_dataframe_for_database(df):
    """
    Clean dataframe for database storage - handles problematic values.
    """
    df_clean = df.copy()
    
    for col in df_clean.columns:
        if df_clean[col].dtype in ['float64', 'float32']:
            # Replace inf, -inf with None
            df_clean[col] = df_clean[col].replace([np.inf, -np.inf], None)
            # Replace NaN with None
            df_clean[col] = df_clean[col].where(pd.notnull(df_clean[col]), None)
        elif df_clean[col].dtype == 'object':
            # Handle object columns
            df_clean[col] = df_clean[col].astype(str)
            # Replace string representations of inf/nan
            df_clean[col] = df_clean[col].replace(['inf', '-inf', 'nan', 'NaN', 'None'], None)
        elif df_clean[col].dtype in ['int64', 'int32']:
            # Handle large integers
            max_int = 2**53 - 1  # JavaScript safe integer limit
            min_int = -(2**53 - 1)
            df_clean[col] = df_clean[col].where(
                (df_clean[col] <= max_int) & (df_clean[col] >= min_int),
                df_clean[col].astype(str)
            )
    
    return df_clean

def load_excel_to_database(excel_path, db_path="dadri_data.db"):
    """
    Load Excel file into persistent DuckDB database.
    """
    print(f"🔄 Loading Excel data from: {excel_path}")
    print(f"📊 Creating database at: {db_path}")
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print("🗑️ Removed existing database")
    
    # Connect to DuckDB
    con = duckdb.connect(db_path)
    
    try:
        # Read Excel file
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Excel file not found: {excel_path}")
        
        excel_file = pd.ExcelFile(excel_path)
        print(f"📋 Found {len(excel_file.sheet_names)} sheets: {excel_file.sheet_names}")
        
        # Process each sheet
        for sheet_name in excel_file.sheet_names:
            print(f"📄 Processing sheet: {sheet_name}")
            
            # Read sheet data
            df = pd.read_excel(excel_path, sheet_name=sheet_name)
            print(f"   - Rows: {len(df)}, Columns: {len(df.columns)}")
            
            # Clean the data
            df_clean = clean_dataframe_for_database(df)
            
            # Create clean table name
            clean_table_name = sheet_name.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('&', 'and').replace('@', 'at').replace('#', 'hash').replace('%', 'pct').replace('+', 'plus').replace('=', 'eq').replace('!', 'excl').replace('?', 'q').replace('*', 'star').replace('^', 'caret').replace('~', 'tilde').replace('`', 'backtick').replace('|', 'pipe').replace('\\', 'backslash').replace('/', 'slash').replace(':', 'colon').replace(';', 'semicolon').replace('"', 'quote').replace("'", 'apostrophe').replace('<', 'lt').replace('>', 'gt').replace(',', 'comma').replace('.', 'dot')
            
            # Create table in database
            con.execute(f"CREATE TABLE {clean_table_name} AS SELECT * FROM df_clean")
            print(f"   ✅ Created table: {clean_table_name}")
            
            # Store metadata
            metadata = {
                'original_name': sheet_name,
                'table_name': clean_table_name,
                'rows': len(df_clean),
                'columns': list(df_clean.columns),
                'dtypes': {col: str(dtype) for col, dtype in df_clean.dtypes.items()}
            }
            
            # Store metadata in a separate table
            metadata_df = pd.DataFrame([metadata])
            con.execute(f"CREATE TABLE IF NOT EXISTS table_metadata (original_name VARCHAR, table_name VARCHAR, rows INTEGER, columns VARCHAR, dtypes VARCHAR)")
            con.execute(f"INSERT INTO table_metadata VALUES (?, ?, ?, ?, ?)", 
                       [metadata['original_name'], metadata['table_name'], metadata['rows'], 
                        json.dumps(metadata['columns']), json.dumps(metadata['dtypes'])])
        
        # Create indexes for better performance
        print("🔍 Creating indexes for better performance...")
        try:
            # Get all table names
            tables = con.execute("SELECT table_name FROM table_metadata").fetchall()
            
            for (table_name,) in tables:
                # Create index on common search columns
                try:
                    columns = con.execute(f"DESCRIBE {table_name}").fetchall()
                    for (col_name, col_type, _, _, _, _) in columns:
                        col_lower = col_name.lower()
                        if any(keyword in col_lower for keyword in ['vendor', 'coal', 'date', 'id']):
                            try:
                                con.execute(f"CREATE INDEX IF NOT EXISTS idx_{table_name}_{col_name} ON {table_name} ({col_name})")
                                print(f"   📊 Index created: {table_name}.{col_name}")
                            except:
                                pass  # Skip if index creation fails
                except:
                    pass  # Skip if table doesn't exist or has issues
        except:
            pass  # Skip index creation if metadata table doesn't exist
        
        # Commit and close
        con.commit()
        print("💾 Database created successfully!")
        
        # Show summary
        print("\n📊 Database Summary:")
        try:
            tables = con.execute("SELECT original_name, table_name, rows FROM table_metadata").fetchall()
            for original_name, table_name, rows in tables:
                print(f"   - {original_name} → {table_name} ({rows} rows)")
        except:
            print("   - Metadata not available")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False
    finally:
        con.close()

def test_database_queries(db_path="dadri_data.db"):
    """
    Test the database with sample queries.
    """
    print(f"\n🧪 Testing database queries...")
    
    if not os.path.exists(db_path):
        print("❌ Database not found!")
        return False
    
    con = duckdb.connect(db_path)
    
    try:
        # List all tables
        print("📋 Available tables:")
        tables = con.execute("SELECT table_name FROM table_metadata").fetchall()
        for (table_name,) in tables:
            print(f"   - {table_name}")
        
        # Test vendor query
        print("\n🔍 Testing vendor query...")
        try:
            # Find tables with vendor-related columns
            for (table_name,) in tables:
                columns = con.execute(f"DESCRIBE {table_name}").fetchall()
                vendor_cols = [col[0] for col in columns if 'vendor' in col[0].lower()]
                if vendor_cols:
                    print(f"   Found vendor columns in {table_name}: {vendor_cols}")
                    # Test query
                    result = con.execute(f"SELECT * FROM {table_name} LIMIT 5").fetchall()
                    print(f"   Sample data: {len(result)} rows")
                    break
        except Exception as e:
            print(f"   Query test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False
    finally:
        con.close()

def main():
    """
    Main function to set up the database.
    """
    print("🚀 Setting up persistent DuckDB database...")
    
    # Path to Excel file
    excel_path = "Dadri_Data_April.xlsx"
    db_path = "dadri_data.db"
    
    if not os.path.exists(excel_path):
        print(f"❌ Excel file not found: {excel_path}")
        print("Please make sure the Excel file is in the current directory.")
        return False
    
    # Load data into database
    success = load_excel_to_database(excel_path, db_path)
    
    if success:
        # Test the database
        test_database_queries(db_path)
        print(f"\n✅ Database setup complete!")
        print(f"📁 Database file: {os.path.abspath(db_path)}")
        print(f"📊 Ready for queries!")
    else:
        print("❌ Database setup failed!")
    
    return success

if __name__ == "__main__":
    main()
