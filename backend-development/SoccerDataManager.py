import requests 
import json 
import os
from datetime import datetime
from DatabaseManager import DatabaseManager
from dotenv import load_dotenv

class SoccerDataManager:
    load_dotenv()

    #Fetch soccer data from fotball-data.org API
    @staticmethod
    def fetch_soccer_data():
        headers = {
            'X-Auth-Token': os.getenv('SOCCER_API_X_AUTH_TOKEN')
        }
        response = requests.get(os.getenv('SOCCER_API_URI'), headers=headers)
        if response.status_code == 200:
            #Validate response to ensure it's in valid JSON format
            try:
                soccer_data = json.loads(response.text)
                print("Raw soccer data: ", soccer_data)
            except json.JSONDecodeError as e:
                return {'error': 'Failed to parse JSON response', 'details': str(e)}
            return soccer_data
        else:
            return {'error': 'Failed to fetch data', 'status_code': response.status_code}

    # Convert UTC date string to datetime object
    @staticmethod
    def convert_utc_to_datetime(utc_date_str):
        try:
            dt = datetime.strptime(utc_date_str, '%Y-%m-%dT%H:%M:%SZ')
            return dt.strftime('%Y-%m-%d %H:%M:%S')
        except ValueError as e:
            return None

    # Filter soccer data to include only relevant fields. Our application does not need all the data provided by the API. List of fields to keep:
    # Match ID, Date, Home Team, Away Team, Competition Code, Winner, Home Score, Away Score
    @staticmethod
    def filter_soccer_data(data):
        if 'error' in data:
            return data
        filtered_data = []

        for match in data.get('matches', []):
            filtered_match = {
                'id': match.get('id'),
                'matchDate': SoccerDataManager.convert_utc_to_datetime(match.get('utcDate')),
                'homeTeam': match.get('homeTeam', {}).get('name'),
                'awayTeam': match.get('awayTeam', {}).get('name'),
                'winner': match.get('score', {}).get('winner'),
                'homeScore': match.get('score', {}).get('fullTime', {}).get('home'),
                'awayScore': match.get('score', {}).get('fullTime', {}).get('away'),
                'competitionCode': match.get('competition', {}).get('code')
            }
            filtered_data.append(filtered_match)
        return {'matches': filtered_data}

    # Save filtered soccer data to MySQL database 
    @staticmethod
    def save_soccer_data_to_db(data): 
        if 'error' in data:
            return data
        matches = data.get('matches', [])
        if not matches:
            return {'message': 'No matches to save'}
        result = DatabaseManager.write(matches)
        return result
    
    # Save filtered soccer data to a JSON file
    # The method for debugging purpose only
    @staticmethod
    def save_soccer_data_to_file(data, filename='soccer_data.json'):
        if 'error' in data:
            return data
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=4)
            return {'message': f'Data successfully saved to {filename}'}
        except IOError as e:
            return {'error': 'Failed to write data to file', 'details': str(e)} 
    