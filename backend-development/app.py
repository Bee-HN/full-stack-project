from flask import Flask, request, jsonify
from SoccerDataManager import SoccerDataManager
from DatabaseManager import DatabaseManager
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token
from passlib.hash import bcrypt
from dotenv import load_dotenv
import os 

load_dotenv()
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.urandom(24)
jwt = JWTManager(app)

# -------------------- Soccer Data Fetching and Storage --------------------
#Fetch, filter, and store soccer data from the API to the database
def fetch_and_store_soccer_data():
    print("Fetching Soccer Data From Football-Data.org API...")
    raw_data = SoccerDataManager.fetch_soccer_data()
    if 'error' in raw_data: 
        return raw_data
    print("Filtering Raw Soccer Data...")
    filtered_data = SoccerDataManager.filter_soccer_data(raw_data)
    print("Saving Filtered Soccer Data to Database...", filtered_data)
    save_result = SoccerDataManager.save_soccer_data_to_db(filtered_data)
    return save_result


# -------------------- Soccer REST API Endpoints --------------------
#Check API Status
@app.route('/api/status', methods=['GET'])
def api_status():
    return jsonify({'status': 'OK'}), 200

@app.route('/', methods=['GET'])
def root():
    return jsonify({'message': 'Fetching soccer data API is running'}), 200

@app.route('/api/fetch_data', methods=['GET'])
def fetch_soccer_data():
    result = fetch_and_store_soccer_data()
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result), 200


#Fetch all soccer data from database
@app.route('/api/matches', methods=['GET'])
def get_all_matches():
    result = DatabaseManager.fetch_all()
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result), 200 

#Fetch a specific match by ID
@app.route('/api/matches/<int:match_id>', methods=['GET'])
def get_match_by_id(match_id):
    result = DatabaseManager.fetch_by_id(match_id)
    if 'error' in result:
        return jsonify(result), 404
    return jsonify(result), 200

#Create a new match entry
@app.route('/api/matches', methods=['POST'])
@jwt_required()
def create_match():
    user = get_jwt_identity()
    if user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized user'}), 403
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400
    result = DatabaseManager.write([data])
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result), 201

#Update a specific match by ID
@app.route('/api/matches/<int:match_id>', methods=['PUT'])
@jwt_required()
def update_match(match_id):
    user = get_jwt_identity()
    if user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized user'}), 403
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400
    result = DatabaseManager.update(match_id, data)
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result), 200

#Delete a specific match by ID
@app.route('/api/matches/<int:match_id>', methods=['DELETE'])
@jwt_required()
def delete_match(match_id):
    user = get_jwt_identity()
    if user['role'] != 'admin':
        return jsonify({'error': 'Unauthorized user'}), 403
    result = DatabaseManager.delete(match_id)
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result), 200

# -------------------- User REST API Endpoints --------------------
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400
    hash_password = bcrypt.hash(data['password'])
    new_user = {
        'username': data['username'],
        'password': hash_password,
        'role': data['role']
    }
    return jsonify(DatabaseManager.add_user(new_user)), 200

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400
    result = DatabaseManager.fetch_user(data['username'])
    if 'error' in result:
        return jsonify(result), 500
    elif not bcrypt.verify(data['password'], result['password']):
            return jsonify({'error': 'Incorrect username or password'}), 500
    access_tokken = create_access_token(identity={'id':result['id'], 'role': result['role']})
    return jsonify({'access_token': access_tokken}), 200


if __name__ == '__main__':
    #Fetch and store soccer data when the application starts
    fetch_and_store_soccer_data()
    
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
    
    '''
    #Run the Flask application 
    cert_file = os.getenv('CERT_FILE')
    key_file = os.getenv('KEY_FILE') 
    if os.path.exists(cert_file) and os.path.exists(key_file):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert_file, key_file)
        app.run(host="localhost", port=8080, ssl_context=context)
    else:
        print("SSL certs not found, running HTTP instead")
        app.run(host="localhost", port=8080)
    '''