"""
Database connection manager for Smart Menu System
Handles PostgreSQL connections using connection pooling
"""

import psycopg2
from psycopg2 import pool
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class DatabaseConnection:
    """
    Manages PostgreSQL database connections using connection pooling.
    Connection pooling reuses database connections for better performance.
    """
    
    def __init__(self):
        """Initialize connection pool when class is instantiated"""
        try:
            # Create connection pool
            # Min connections: 1, Max connections: 20
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1,  # Minimum number of connections in pool
                20,  # Maximum number of connections in pool
                user=os.getenv('DB_USER', 'postgres'),
                password=os.getenv('DB_PASSWORD'),
                host=os.getenv('DB_HOST', 'localhost'),
                port=os.getenv('DB_PORT', '5432'),
                database=os.getenv('DB_NAME', 'smart_menu_db')
            )
            
            if self.connection_pool:
                print("✅ Database connection pool created successfully")
                
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"❌ Error creating connection pool: {error}")
            self.connection_pool = None
    
    def get_connection(self):
        """
        Get a connection from the pool
        
        Returns:
            connection: PostgreSQL connection object
        """
        try:
            return self.connection_pool.getconn()
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"❌ Error getting connection: {error}")
            return None
    
    def return_connection(self, connection):
        """
        Return connection back to the pool for reuse
        
        Args:
            connection: PostgreSQL connection to return
        """
        if self.connection_pool and connection:
            self.connection_pool.putconn(connection)
    
    def close_all_connections(self):
        """Close all connections in the pool"""
        if self.connection_pool:
            self.connection_pool.closeall()
            print("✅ All database connections closed")

# Create global database instance
db = DatabaseConnection()

def execute_query(query, params=None, fetch=False):
    """
    Execute a SQL query (INSERT, UPDATE, DELETE, or SELECT)
    
    Args:
        query (str): SQL query to execute
        params (tuple): Parameters for the query (prevents SQL injection)
        fetch (bool): If True, return results; if False, just execute
        
    Returns:
        Query results if fetch=True, else True/None
    """
    connection = db.get_connection()
    
    if not connection:
        print("❌ Could not get database connection")
        return None
    
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        
        if fetch:
            # Fetch and return results
            results = cursor.fetchall()
            cursor.close()
            db.return_connection(connection)
            return results
        else:
            # Commit changes for INSERT/UPDATE/DELETE
            connection.commit()
            cursor.close()
            db.return_connection(connection)
            return True
            
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"❌ Database error: {error}")
        connection.rollback()  # Undo changes if error occurs
        db.return_connection(connection)
        return None

def execute_query_dict(query, params=None):
    """
    Execute query and return results as list of dictionaries.
    Each row is a dictionary with column names as keys.
    
    Args:
        query (str): SQL SELECT query
        params (tuple): Query parameters
        
    Returns:
        List of dictionaries
    """
    connection = db.get_connection()
    
    if not connection:
        return []
    
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        
        # Get column names from cursor description
        columns = [desc[0] for desc in cursor.description]
        results = []
        
        # Convert each row to dictionary
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        
        cursor.close()
        db.return_connection(connection)
        return results
        
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"❌ Database error: {error}")
        db.return_connection(connection)
        return []

# Test connection when module is imported
if __name__ == "__main__":
    print("Testing database connection...")
    if db.connection_pool:
        print("✅ Connection test successful!")
    else:
        print("❌ Connection test failed!")