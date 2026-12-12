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
        
    #Save soccer data to database
    @staticmethod
    def write(matches):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}

        merge_query = """
        MERGE soccer_matches AS target
        USING (VALUES (?, ?, ?, ?, ?, ?, ?, ?)) 
            AS source (id, matchDate, homeTeam, awayTeam, winner, homeScore, awayScore, competitionCode)
        ON target.id = source.id
        WHEN MATCHED THEN 
            UPDATE SET 
                matchDate = source.matchDate,
                homeTeam = source.homeTeam,
                awayTeam = source.awayTeam,
                winner = source.winner,
                homeScore = source.homeScore,
                awayScore = source.awayScore,
                competitionCode = source.competitionCode
        WHEN NOT MATCHED THEN
            INSERT (id, matchDate, homeTeam, awayTeam, winner, homeScore, awayScore, competitionCode)
            VALUES (source.id, source.matchDate, source.homeTeam, source.awayTeam, source.winner, source.homeScore, source.awayScore, source.competitionCode);
        """

        try:
            cursor = connection.cursor()
            for match in matches:
                cursor.execute(merge_query, (
                    match['id'],
                    match['matchDate'],
                    match['homeTeam'],
                    match['awayTeam'],
                    match['winner'],
                    match['homeScore'],
                    match['awayScore'],
                    match['competitionCode']
                ))
            connection.commit()
            return {'message': f'{cursor.rowcount} records inserted/updated successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to insert/update data: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")


    #Fetch all score data from database
    @staticmethod
    def fetch_all():
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}

        select_query = "SELECT * FROM soccer_matches"
        try:
            cursor = connection.cursor()
            cursor.execute(select_query)
            records = cursor.fetchall()
            return {'matches': records}
        except pyodbc.Error as e:
            return {'error': f'Failed to fetch data: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

        

    #Fetch a specific match by ID
    @staticmethod
    def fetch_by_id(match_id):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}

        select_query = "SELECT * FROM soccer_matches WHERE id = ?"
        try:
            cursor = connection.cursor()
            cursor.execute(select_query, (match_id,))
            record = cursor.fetchone()
            if record:
                return record
            else:
                return {'error': 'Match not found'}
        except pyodbc.Error as e:
            return {'error': f'Failed to fetch data: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

    #Update a specific match by ID
    @staticmethod
    def update(match_id, data):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}

        update_query = """
        UPDATE soccer_matches
        SET matchDate=?, homeTeam=?, awayTeam=?, winner=?, homeScore=?, awayScore=?, competitionCode=?
        WHERE id=?
        """
        try:
            cursor = connection.cursor()
            cursor.execute(update_query, (
                data.get('matchDate'),
                data.get('homeTeam'),
                data.get('awayTeam'),
                data.get('winner'),
                data.get('homeScore'),
                data.get('awayScore'),
                data.get('competitionCode'),
                match_id
            ))
            connection.commit()
            if cursor.rowcount == 0:
                return {'message': 'No match found with the given ID'}
            return {'message': 'Match updated successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to update data: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

    #Delete a specific match by ID
    @staticmethod
    def delete(match_id):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}

        delete_query = "DELETE FROM soccer_matches WHERE id = ?"
        try:
            cursor = connection.cursor()
            cursor.execute(delete_query, (match_id,))
            connection.commit()
            if cursor.rowcount == 0:
                return {'message': 'No match found with the given ID'}
            return {'message': 'Match deleted successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to delete data: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

    #Add new user to users database
    @staticmethod
    def add_user(user):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        insert_query = "INSERT INTO soccer_users (username, password, role) VALUES (?, ?, ?)"
        try:
            cursor = connection.cursor()
            cursor.execute(insert_query, (
                user['username'],
                user['password'],
                user['role']
            ))
            connection.commit()
            return {'message': 'user insert/update successfully'}
        except pyodbc.Error as e:
            return {'error': f'Failed to insert/update user: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")

    @staticmethod
    def fetch_user(username):
        connection = DatabaseManager.connect()
        if connection is None:
            return {'error': 'Database connection failed'}
        fetch_query = 'SELECT * FROM soccer_users WHERE username = ?'
        try:
            cursor = connection.cursor()
            cursor.execute(fetch_query, (username,))
            user_info = cursor.fetchone()
            if user_info:
                return user_info
            else: 
                return {'error': f'user record not found'}
        except pyodbc.Error as e:
            return {'error': f'Failed to fetch user record: {e}'}
        finally:
            cursor.close()
            connection.close()
            print("Azure SQL connection closed")
