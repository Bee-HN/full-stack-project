import os
from dotenv import load_dotenv
import pyodbc

class DatabaseManager:

    load_dotenv()
    
    @staticmethod
    def connect():
        """Connect to Azure SQL Database using SQL authentication."""
        try:
            conn_str = (
                f"DRIVER={{{os.getenv('DB_DRIVER', 'ODBC Driver 18 for SQL Server')}}};"
                f"SERVER={os.getenv('DB_SERVER')};"
                f"DATABASE={os.getenv('DB_NAME')};"
                f"UID={os.getenv('DB_USER')};"
                f"PWD={os.getenv('DB_PASSWORD')};"
                "Encrypt=yes;"
                "TrustServerCertificate=no;"
                "Connection Timeout=30;"
            )
            connection = pyodbc.connect(conn_str)
            connection.autocommit = True
            print("Successfully connected to Azure SQL Database")
            return connection
        except pyodbc.Error as e:
            print(f"Error connecting to Azure SQL: {e}")
            return None

    #Add new user to users database
    @staticmethod
    def add_user(user):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        query = "INSERT INTO users (username, password) VALUES (?, ?)"
        try:
            cursor = connection.cursor()
            cursor.execute(query, (user['username'], user['password']))
            connection.commit()
            return {'message': 'User added successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to insert user: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

    @staticmethod
    def fetch_user(username):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        query = "SELECT * FROM users WHERE username = ?"
        try:
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            if row:
                columns = [column[0] for column in cursor.description]
                user_info = dict(zip(columns, row))
                return user_info
            else:
                return {'error': 'User not found'}
        except pyodbc.Error as e:
            return {'error': f'Failed to fetch user: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")
                
    @staticmethod
    def update_password(username, new_password):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        query = "UPDATE users SET password = ? WHERE username = ?"
        try:
            cursor = connection.cursor()
            cursor.execute(query, (new_password, username))
            connection.commit()
            if cursor.rowcount == 0:
                return {'error': 'No user found'}
            return {'message': 'Password updated successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to update password: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")
    
    @staticmethod
    def delete_user(username):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        query = "DELETE FROM users WHERE username = ?"
        try:
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            connection.commit()
            if cursor.rowcount == 0:
                return {'error': 'No user found'}
            return {'message': 'User deleted successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to delete user: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")
        
