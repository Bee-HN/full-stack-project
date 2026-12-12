import os  
import requests 
import uuid
from urllib.parse import urlencode
import google.oauth2.credentials
from google_auth_oauthlib.flow import Flow
from flask import Flask, redirect, session, request, jsonify
from dotenv import load_dotenv
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token
from passlib.hash import bcrypt
from DatabaseManager import DatabaseManager
from flask_bcrypt import Bcrypt
import ssl
import json
import pyodbc
from werkzeug.middleware.proxy_fix import ProxyFix



app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['JWT_SECRET_KEY'] = os.urandom(24)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)
frontend_url = os.getenv("FRONTEND_URL", "*")
CORS(app, origins=frontend_url, supports_credentials=True)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)


load_dotenv()

@app.errorhandler(422)
def handle_unprocessable_entity(err):
    app.logger.error(f"422 Error: {err.exc}")
    return jsonify({"error": str(err.exc)}), 422

@app.route('/test-db')
def test_db():
    try:
        conn = DatabaseManager.connect()
        if conn:
            return "DB connection successful"
        else:
            return "DB connection failed"
    except pyodbc.Error as e:
        return f"ODBC error: {e}"



@app.route('/user')
@jwt_required()
def get_user():
    identity = json.loads(get_jwt_identity())
    print("Get User With Identity: ", identity)
    if not identity:
        return jsonify({'msg': 'Missing or invalid token'}), 401
    return jsonify({
        'id': identity.get('id'),
        'username': identity.get('username'),
        'oauth_provider': identity.get('oauth_provider')
    }), 200

@app.route('/')
def root():
   return jsonify({'message': 'Backend Is Running'}), 200

@app.route('/google_authorize')
def authorize():
   flow = Flow.from_client_config(
        {
            'web': {
                'client_id': os.getenv('GOOGLE_CLIENT_ID'),
                'project_id': os.getenv('GOOGLE_PROJECT_ID'),
                'auth_uri': os.getenv('GOOGLE_AUTH_URI'),
                'token_uri': os.getenv('GOOGLE_TOKEN_URI'),
                'auth_provider_x509_cert_url': os.getenv('GOOGLE_AUTH_PROVIDER_X509_CERT_URI'),
                'client_secret': os.getenv('GOOGLE_CLIENT_SECRET'),
                'redirect_uris': [os.getenv('GOOGLE_REDIRECT_URI')]
                }
        },
        scopes=os.getenv('GOOGLE_SCOPES').split(',')
   )
   flow.redirect_uri = os.getenv('GOOGLE_REDIRECT_URI')
   authorization_url, state = flow.authorization_url(access_type='offline', include_granted_scopes='true',prompt='consent')
   session['state'] = state
   return redirect(authorization_url)

@app.route('/facebook_authorize')
def facebook_authorize():
   fb_auth_uri = os.getenv('FB_AUTH_URI')
   fb_app_id = os.getenv('FB_APP_ID')
   fb_redirect_uri = os.getenv('FB_REDIRECT_URI')
   fb_scopes = os.getenv('FB_SCOPES')
   fb_state = str(uuid.uuid4())
   fb_query_params = {
      'client_id': fb_app_id,
      'redirect_uri': fb_redirect_uri,
      'state': fb_state,
      'scopes': fb_scopes
   }
   facebook_auth_url = f"{os.getenv('FB_AUTH_URI')}?client_id={os.getenv('FB_APP_ID')}&redirect_uri={os.getenv('FB_REDIRECT_URI')}&state={{st=state123abc,ds=123456789}}&scope={os.getenv('FB_SCOPES')}"
   fb_auth_url = f"{fb_auth_uri}?{urlencode(fb_query_params)}"
   return redirect(fb_auth_url)

@app.route('/facebook_callback')
def facebook_callback():
   if 'error' in request.args:
      return redirect(f"{os.getenv('FRONTEND_URL')}/?error=facebook_canceled")
   code = request.args.get('code')
   token_params = {
        'client_id': os.getenv('FB_APP_ID'),
        'redirect_uri': os.getenv('FB_REDIRECT_URI'),
        'client_secret': os.getenv('FB_APP_SECRET'),
        'code': code
   }
   try:
      response = requests.get(os.getenv('FB_TOKEN_URI'), params=token_params)
      response.raise_for_status()
   except requests.exceptions.RequestException as e:
      return redirect(f"{os.getenv('FRONTEND_URL')}/?error=missing_token")
   
   access_token = response.json().get('access_token')
   userinfo_params = {
        'fields': 'name,email,picture',
        'access_token': access_token
   }
   
   try:
      user_info_response = requests.get(os.getenv('FB_USER_INFO_URI'), params=userinfo_params)
      user_info_response.raise_for_status()
   except requests.exceptions.RequestException as e:
      return redirect(f"{os.getenv('FRONTEND_URL')}/?error=missing_user_info")
   user_info = user_info_response.json()
   token = create_access_token(identity=json.dumps({'id': user_info.get('id'), 'username': user_info.get('email'), 'oauth_provider': 'facebook'}))
   session['user'] = user_info
   return redirect(f"{os.getenv('FRONTEND_URL')}/welcome?token={token}")
   
@app.route('/google_callback')
def google_callback():
   state = session.get('state')
   if not state:
        return redirect(f"{os.getenv('FRONTEND_URL')}/?error=no_session_state")
   flow = Flow.from_client_config(
        {
            'web': {
                'client_id': os.getenv('GOOGLE_CLIENT_ID'),
                'project_id': os.getenv('GOOGLE_PROJECT_ID'),
                'auth_uri': os.getenv('GOOGLE_AUTH_URI'),
                'token_uri': os.getenv('GOOGLE_TOKEN_URI'),
                'auth_provider_x509_cert_url': os.getenv('GOOGLE_AUTH_PROVIDER_X509_CERT_URI'),
                'client_secret': os.getenv('GOOGLE_CLIENT_SECRET'),
                'redirect_uris': [os.getenv('GOOGLE_REDIRECT_URI')]
                }
        },
        scopes=os.getenv('GOOGLE_SCOPES').split(','),
        state=state,
        redirect_uri=os.getenv('GOOGLE_REDIRECT_URI')
   )
   try:
      print("Gogole fetch token url: ", request.url)
      flow.fetch_token(authorization_response=request.url)
   except Exception as e:
      print("Google fetch token failed: ", e)
      return redirect(f"{os.getenv('FRONTEND_URL')}/?error=missing_token")
   
   credentials = flow.credentials
   print("Access Token: ", flow.credentials.token)
   
   try:
      response = requests.get(os.getenv('GOOGLE_USER_INFO'), params={'alt': 'json'}, headers={'Authorization': 'Bearer ' + credentials.token})
      response.raise_for_status()
   except requests.exceptions.RequestException as e:
      return redirect(f"{os.getenv('FRONTEND_URL')}/?error=missing_user_info")
   
   user_info = response.json()
   session['user'] = user_info
   token = create_access_token(identity=json.dumps({'id': user_info.get('id'), 'username': user_info.get('email'), 'oauth_provider': 'google'}))
   return redirect(f"{os.getenv('FRONTEND_URL')}/welcome?token={token}")

'''
@app.route('/logout')
def logout():
   session.clear()
   return redirect(os.getenv('FRONTEND_URL'))
   '''

# -------------------- User REST API Endpoints --------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400
    hash_password = bcrypt.generate_password_hash(data['password']).decode("utf-8")
    new_user = {
        'username': data['username'],
        'password': hash_password
    }
    try:
       result = DatabaseManager.add_user(new_user)
    except Exception as e:
       return jsonify({'error': str(e)}), 400
      
    return jsonify(result), 200

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid input'}), 400

    result = DatabaseManager.fetch_user(data['username'])
    if 'error' in result:
        return jsonify(result), 500

    if not bcrypt.check_password_hash(result['password'], data['password']):
        return jsonify({'error': 'Incorrect username or password'}), 401

    access_token = create_access_token(
        identity=json.dumps({'id': result['id'], 'username': result['username']})
    )
    session['user'] = {'username': result['username']}
    return jsonify({'access_token': access_token}), 200
 
@app.route('/reset-password', methods=['PUT'])
@jwt_required()
def update_password():
   username = json.loads(get_jwt_identity())['username']
   if not username:
      return jsonify({'msg': 'Missing Authorization Header'}), 401
   data = request.get_json()
   if not data or "password" not in data or not data["password"].strip(): 
      return jsonify({'error': 'Password is required'}), 400
   hash_password = bcrypt.generate_password_hash(data['password']).decode("utf-8")
   result = DatabaseManager.update_password(username, hash_password)
   if 'error' in result:
      return jsonify(result), 500
   return jsonify(result), 200

@app.route('/user', methods=['DELETE'])
@jwt_required()
def delete_user():
   username = json.loads(get_jwt_identity())['username']
   if not username:
      return jsonify({'error': 'Invalid username'}), 400
   result = DatabaseManager.delete_user(username)
   if 'error' in result:
      return jsonify(result), 500
   return jsonify(result), 200
    

if __name__ == '__main__':
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

'''
    cert_file = os.getenv('CERT_FILE')
    key_file = os.getenv('KEY_FILE')

    if cert_file and key_file and os.path.exists(cert_file) and os.path.exists(key_file):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert_file, key_file)
        app.run(host="0.0.0.0", port=port, ssl_context=context)
    else:
        print("SSL certs not found, running HTTP instead")
        app.run(host="0.0.0.0", port=port)
'''