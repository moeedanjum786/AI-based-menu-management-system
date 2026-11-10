"""
Database connection manager
"""

import sys
import io
# Ensure UTF-8 output on Windows (fixes emoji printing in PowerShell)
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

try:
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

import psycopg2
from psycopg2 import pool
import os
from dotenv import load_dotenv

load_dotenv()

# Streamlit Cloud support: populate os.environ from st.secrets if available
try:
    import streamlit as st
    if hasattr(st, "secrets"):
        for key, val in st.secrets.items():
            if isinstance(val, (str, int, float, bool)):
                os.environ.setdefault(key, str(val))
except Exception:
    pass

class DatabaseConnection:
    """Manages PostgreSQL connections using connection pooling"""
    
    def __init__(self):
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 20,
                user=os.getenv('DB_USER', 'postgres'),
                password=os.getenv('DB_PASSWORD'),
                host=os.getenv('DB_HOST', 'localhost'),
                port=os.getenv('DB_PORT', '5432'),
                database=os.getenv('DB_NAME', 'smart_menu_db')
            )
            
            if self.connection_pool:
                print("✅ Database connection pool created")
                
        except Exception as error:
            print(f"❌ Error: {error}")
            self.connection_pool = None
    
    def get_connection(self):
        try:
            return self.connection_pool.getconn()
        except Exception as error:
            print(f"❌ Error: {error}")
            return None
    
    def return_connection(self, connection):
        if self.connection_pool and connection:
            self.connection_pool.putconn(connection)
    
    def close_all_connections(self):
        if self.connection_pool:
            self.connection_pool.closeall()
            print("✅ All connections closed")

db = DatabaseConnection()

def execute_query(query, params=None, fetch=False):
    """Execute SQL query"""
    connection = db.get_connection()
    
    if not connection:
        return None
    
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        
        if fetch:
            results = cursor.fetchall()
            connection.commit()
            cursor.close()
            db.return_connection(connection)
            return results
        else:
            connection.commit()
            cursor.close()
            db.return_connection(connection)
            return True
            
    except Exception as error:
        print(f"❌ Database error: {error}")
        connection.rollback()
        db.return_connection(connection)
        return None

def execute_query_dict(query, params=None):
    """Execute query and return as list of dictionaries"""
    connection = db.get_connection()
    
    if not connection:
        return []
    
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        
        columns = [desc[0] for desc in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        
        cursor.close()
        db.return_connection(connection)
        return results
        
    except Exception as error:
        print(f"❌ Error: {error}")
        db.return_connection(connection)
        return []

if __name__ == "__main__":
    print("Testing connection...")
    if db.connection_pool:
        print("✅ Success!")
    else:
        print("❌ Failed!")