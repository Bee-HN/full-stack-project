import pytest
import os 
import sys
import requests
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app as flask_app
from unittest.mock import patch, MagicMock
from flask_cors import CORS

@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("FB_AUTH_URI", "https://example.com/auth")
    monkeypatch.setenv("FB_APP_ID", "test_fb_app_id")
    monkeypatch.setenv("FB_REDIRECT_URI", "https://example.com/redirect")
    monkeypatch.setenv("FB_TOKEN_URI", "https://example.com/token")
    monkeypatch.setenv("FB_USER_INFO_URI", "https://example.com/userinfo")
    monkeypatch.setenv('FRONTEND_URL', "https://example.com")
    
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test_google_client_id")
    monkeypatch.setenv("GOOGLE_PROJECT_ID", "test_google_project")
    monkeypatch.setenv("GOOGLE_AUTH_URI", "https://example-accounts.google.com/o/oauth2/auth")
    monkeypatch.setenv("GOOGLE_TOKEN_URI", "https://example-oauth2.googleapis.com/token")
    monkeypatch.setenv("GOOGLE_REDIRECT_URI", "https://example.com/google_callback")
    monkeypatch.setenv("GOOGLE_SCOPES", "openid,email,profile")
    monkeypatch.setenv("GOOGLE_AUTH_PROVIDER_X509_CERT_URI", "https://www.example-googleapis.com/oauth2/v1/certs")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "test_google_secret")
    
    flask_app.config["TESTING"] = True
    flask_app.secret_key = "test-secret-key"
    
    yield flask_app
    
@pytest.fixture
def client(app):
    return app.test_client()

#---Test Registration---
def test_register_success(client): 
    payload = {"username": "test_user1", "password": "test_password123"}

    with patch("app.DatabaseManager.add_user", return_value={"message": "user insert/update successfully"}) as mock_add:
        with patch("app.bcrypt.generate_password_hash", return_value=b"test_hash_password"):
            res = client.post("/register", json=payload, headers={"Origin": "http://localhost"})
            assert res.status_code == 200
            data = res.get_json()
            assert data["message"] == "user insert/update successfully"
            mock_add.assert_called_once()

def test_register_without_payload(client):
    res = client.post("/register", json={})
    assert res.status_code == 400 
    data = res.get_json()
    assert "error" in data 
    
#---Test Login---            
def test_login_success(client): 
    mock_user = {"id": 1, "username": "test_user1", "password": "test_hashed_password"}
    with patch("app.DatabaseManager.fetch_user", return_value=mock_user):
        with patch("app.bcrypt.check_password_hash", return_value=True):
            res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            assert res.status_code == 200
            token = res.get_json()["access_token"]
            assert token is not None
            
            
def test_login_incorrect_password(client):
    mock_user = {"id":1, "username": "test_user1", "password": "test_hashed_password"}

    with patch("app.DatabaseManager.fetch_user", return_value=mock_user):
        with patch("app.bcrypt.check_password_hash", return_value=False):
            res = client.post("/login", json={"username": "test_user1", "password": "wrong_password"})
            assert res.status_code == 401
            assert "error" in res.get_json()

def test_login_invalid_input(client):
    res = client.post("/login", json={})
    assert res.status_code == 400
    assert "error" in res.get_json()
    
def test_login_invalid_username(client):
    with patch("app.DatabaseManager.fetch_user", return_value={'error': f'user record not found'}):
        res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
        assert res.status_code == 500
        assert "error" in res.get_json()
        
#---TEST GET USER INFO FROM JWT---
def test_get_user(client):
    mock_user = {"id": 1, "username": "test_user1", "password": "test_hashed_password"}

    with patch("app.DatabaseManager.fetch_user", return_value=mock_user):
        with patch("app.bcrypt.check_password_hash", return_value=True):
            res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            assert res.status_code == 200
            token = res.get_json()["access_token"]
            assert token is not None

            protected = client.get("/user", headers={"Authorization": f"Bearer {token}"})
            assert protected.status_code == 200
            user_info = protected.get_json()
            assert user_info["username"] == "test_user1"

def test_get_user_unauthorized(client):
    res = client.get("/user", headers={})
    assert res.status_code == 401
    assert res.get_json()["msg"] == "Missing Authorization Header"            

#---TEST RESET PASSWORD---
def test_reset_password(client): 
    mock_user = {"id": 1, "username": "test_user1", "password": "hashed_password"}
    with patch('app.DatabaseManager.fetch_user', return_value=mock_user):
        with patch('app.bcrypt.check_password_hash', return_value=True):
            login_res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            token = login_res.get_json()["access_token"]

            with patch("app.DatabaseManager.update_password", return_value={"message": "Password updated successfully"}):
                res = client.put("/reset-password",
                                 headers={"Authorization": f"Bearer {token}"},
                                 json={"password": "test_new_password"})
                assert res.status_code == 200

def test_rest_password_unauthorized(client):
    res = client.put("/reset-password", 
                     headers={},
                     json={"password": "test_new_password"})
    assert res.status_code == 401
    data = res.get_json() 
    assert data["msg"] == "Missing Authorization Header"
    
def test_reset_password_invalid_password(client):
    mock_user = {"id": 1, "username": "test_user1", "password": "hashed_password"}
    with patch('app.DatabaseManager.fetch_user', return_value=mock_user):
        with patch('app.bcrypt.check_password_hash', return_value=True):
            login_res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            token = login_res.get_json()["access_token"]
            
            res = client.put("/reset-password",
                    headers={"Authorization": f"Bearer {token}"},
                             json={}
                    )
            assert res.status_code == 400
            data = res.get_json()
            assert data["error"] == "Password is required"

def test_reset_password_database_error(client):
    mock_user = {"id": 1, "username": "test_user1", "password": "hashed_password"}
    with patch('app.DatabaseManager.fetch_user', return_value=mock_user):
        with patch('app.bcrypt.check_password_hash', return_value=True):
            login_res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            token = login_res.get_json()["access_token"]
            with patch("app.DatabaseManager.update_password", return_value={"error": "Failed to update password"}):
                res = client.put("/reset-password",
                                 headers={"Authorization": f"Bearer {token}"},
                                 json={"password": "test_new_password"})
                assert res.status_code == 500
                assert "error" in res.get_json()
            
#---TEST DELETE USER---
def test_delete_user(client):
    mock_user = {"id": 1, "username": "test_user1", "password": "test_hashed_password"}
    with patch("app.DatabaseManager.fetch_user", return_value=mock_user):
        with patch("app.bcrypt.check_password_hash", return_value=True):
            token = client.post("/login", json={"username": "test_user1", "password": "test_password123"}).get_json()["access_token"]

            with patch("app.DatabaseManager.delete_user", return_value={"message": "Deleted user successfully"}):
                res = client.delete("/user", headers={"Authorization": f"Bearer {token}"})
                assert res.status_code == 200
                
def test_delete_user_error(client):
    mock_user = {"id": 1, "username": "test_user1", "password": "test_hashed_password"}
    with patch("app.DatabaseManager.fetch_user", return_value=mock_user):
        with patch("app.bcrypt.check_password_hash", return_value=True):
            login_res = client.post("/login", json={"username": "test_user1", "password": "test_password123"})
            token = login_res.get_json()["access_token"]
            
            with patch("app.DatabaseManager.delete_user", return_value={"error": "Failed to delete user"}) as mock_delete:
                res = client.delete("/user", headers={"Authorization": f"Bearer {token}"})
                assert res.status_code == 500
                assert "error" in res.get_json()
                mock_delete.assert_called_once()
                
                
#---TEST FACEBOOK CALL-BACK---
def test_facebook_callback_success(client):
    token_res = MagicMock()
    token_res.raise_for_status.return_value = None
    token_res.json.return_value = {"access_token": "fake_fb_token"}

    user_res = MagicMock()
    user_res.raise_for_status.return_value = None
    user_res.json.return_value = {"id": "1", "email": "test@testcase.com", "name": "test_user"}

    with patch("app.requests.get") as mock_request:
        mock_request.side_effect = [token_res, user_res]

        res = client.get("/facebook_callback?code=testcode")
        assert res.status_code == 302
        location = res.headers.get("Location", "")
        assert '/welcome?token=' in location
        
# Test Facebook cancel (error in request args)
def test_facebook_callback_cancel(client):
    res = client.get("/facebook_callback?error=access_denied")
    assert res.status_code == 302
    assert "error=facebook_canceled" in res.location
    
# Test token request failure
def test_facebook_callback_token_error(client):
    with patch("app.requests.get", side_effect=requests.exceptions.RequestException):
        res = client.get("/facebook_callback?code=fake_code")
        assert res.status_code == 302
        assert "error=missing_token" in res.location
        
# Test user info request failure
def test_facebook_callback_userinfo_error(client):
    mock_token_res = MagicMock()
    mock_token_res.json.return_value = {'access_token': 'fake_token'}
    mock_token_res.raise_for_status.return_value = None

    with patch('app.requests.get', side_effect=[mock_token_res, requests.exceptions.RequestException]):
        res = client.get("/facebook_callback?code=fake_code")
        assert res.status_code == 302
        assert "error=missing_user_info" in res.location
        
#---TEST GOOGLE AUTHORIZATION---
# Happy path: successful Google callback
def test_google_callback_success(client):
    mock_user_info = {
        "id": "1",
        "email": "test@testcases.com",
        "name": "test_user"
    }

    # Mock requests response
    mock_res = MagicMock()
    mock_res.json.return_value = mock_user_info
    mock_res.raise_for_status.return_value = None

    # Set session state
    with client.session_transaction() as session:
        session["state"] = "mock_state"

    # Mock Flow and requests
    with patch("app.Flow") as mock_flow, \
        patch("app.requests.get", return_value=mock_res), \
        patch("app.create_access_token", return_value="test_jwt_token"):
            
        mock_flow_instance = mock_flow.from_client_config.return_value
        mock_flow_instance.fetch_token.return_value = None
        mock_flow_instance.credentials = MagicMock(token="mock_access_token")
        
        # Call route
        res = client.get("/google_callback?code=testcode")

        # Assertions
        assert res.status_code == 302
        assert "welcome?token=test_jwt_token" in res.location
        with client.session_transaction() as session:
            assert session["user"] == mock_user_info

# Error: no session state
def test_google_callback_no_state(client):
    res = client.get("/google_callback?code=testcode")
    assert res.status_code == 302
    assert "error=no_session_state" in res.location

# Error: fetch_token raises Exception
def test_google_callback_missing_token(client):
    with client.session_transaction() as session:
        session["state"] = "test_state"

    with patch("app.Flow") as mock_flow:
        mock_flow_instance = mock_flow.from_client_config.return_value
        mock_flow_instance.fetch_token.side_effect = Exception("token error")

        res = client.get('/google_callback?code=testcode')
        assert res.status_code == 302
        assert 'error=missing_token' in res.location

# Error: requests.get raises RequestException when fetching user info
def test_google_callback_missing_user_info(client):
    with client.session_transaction() as session:
        session["state"] = "fake_state"

    with patch("app.Flow") as mock_flow, \
         patch("app.requests.get", side_effect=requests.exceptions.RequestException):

        mock_flow_instance = mock_flow.from_client_config.return_value
        mock_flow_instance.credentials = MagicMock(token='test_token')
        mock_flow_instance.fetch_token.return_value = None

        res = client.get('/google_callback?code=testcode')
        assert res.status_code == 302
        assert 'error=missing_user_info' in res.location