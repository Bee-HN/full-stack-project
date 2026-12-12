# Backend Development with RESTful API

## Overview
This project fetches soccer match data from [football-data.org](https://www.football-data.org/) and provides a RESTful API to manage matches with CRUD operations.  
It is implemented in **Python**, using **Flask** and **MySQL**.

---

# Table of Contents
- [Prerequisites](#prerequisites)  
- [Setup](#setup)  
- [Configuration](#configuration)  
- [Database](#database)  
- [Running Locally](#running-locally)
- [Test With Postman](#test-with-postman)
- [SSL Setup](#ssl-setup)
- [Start the project with HTTPS](#start-the-project-with-https)
- [Disable SSL Verification in Postman](#disable-ssl-verification-in-postman)
- [Troubleshooting](#Troubleshooting)
- [Project Structure](#project-structure)
  
---

## Prerequisites
Make sure you have the following installed on your local environment   
- Git (for version control)  
- Python 3.x (Programming language)  
- MySQL (Database)  


## Setup
1. Clone the repo  
```bash
git clone https://github.com/hoangnguyen5147/sweng861-projects.git
cd sweng861-project/backend-development
```

2. Install dependencies  
```bash
pip install -r requirements.txt
```

## Configuration
Create .env file in your project directory and copy environment values to .env file (Sample environment values with be provided upon submimission) 
```bash
cp .env.example .env
```

## Database Setup (MySQL) 
This project uses **MySQL** as its database. The schema and user setup are provided in the SQL script: `db_setup.sql`  
### 1. Make sure you have MySQL install on your machine
### 2. Run the `db_setup.sql` script
```bash
mysql -u root -p < backend-development/db_setup.sql 
```
- You will be prompted for your mysql password    
- This script will:
    - Create a user `sweng861_user` with password `sweng861_password`    
    - Create a database `sweng861_db`     
    - Grant user privileges on `sweng861_db`     
    - Create two tables `soccer_matches` and `users`    
### 3. Verify database creation   
Login into your MySQL to make sure that tables `soccer_matches` and `users` are created  
```bash
mysql -u sweng861_user -p sweng861_db
```
. Enter your password `sweng861_password`  
. Inside MySQL shell enter  
```bash
SHOW TABLES
```
- You should see table `soccer_matches` and `users` got printed
- Use `EXIT` command to exit MySQL shell 

## Running Locally
### 1. Start the back by using following command: 
```bash
python rest-api.py
```

## Test with Postman
You can use Postman to test the REST API  
### 1. Start the backend server   
```bash
python rest-api.py
```
- the backend will available at `http://localhost:8080` 
### 2. Create a new request   
Open Postman App   
Choose the HTTP method (GET, POST, PUT etc.)  
Enter the API URL (example):   
```bash
http://localhost:8080/api/matches
```
### 3. Authorization and Authentication  
Since the API use JWT (JSON Web Token) authentication. User is required to register and login to accquire `access_token` before add, update, delete data    
#### - User Registration   
Method: `POST`   
URL: `http://localhost:8080/api/register`    
Body: raw -> JSON   
```json
{
"username": "your-username"
"password": "your-password"
"role": "user or admin"
}
```
#### - User login   
Method: `POST`  
URL: `http://localhost:8080/api/login`  
Body: raw -> JSON   
```json
"username": "your-username"
"password": "your-password"
```
- Response will include JWT access token
- Copy this token to make update, add, delete data request to the API   
### 4. Example adding a new match  
Method: `POST`  
URL: `http://localhost:8080/api/matches`  
Headers: Add `Authorization: Bearer <access_token`  
Body: raw -> JSON   
```json
{
  "id": 123456,
  "matchDate": "2025-09-14 19:30:00",
  "homeTeam": "Team A",
  "awayTeam": "Team B",
  "winner": "Team A",
  "homeScore": 2,
  "awayScore": 1,
  "competitionCode": "UEFA"
}
```

## SSL Setup (Self-Signing Certificates) (Optional)
This project supports **HTTPS** using SSL/TLS. For local development and testing, you can generate a **self-signed certificate** and private key. This allows the backend to be accessed securely (e.g., `https://localhost:8080`).

### 1. Generate a Self-Signed Certificate and Key  
Run the following command in your terminal (requires [OpenSSL]), which is preinstalled on macOS/Linux and available on Windows):

```bash
   openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/C=US/ST=PA/L=City/O=School/CN=localhost"
```

### 2. Make sure new generated file `cert.pem` and `key.pem` are placed in project root folder

```bash
/backend-development/cert.pem
/backend-development/key.pem
```

## Start the project with HTTPS
### 1. Start the backend as usual 

```bash
python rest-api.py
```

### 2. Now the project backend will run on HTTPS 
```bash
https://localhost:8080
```

## Disable SSL Verification in Postman
You may need to disable SSL Verification in Postman when testing with HTTPS: Go to Settings -> General -> make sure SSL certificate verification is `OFF`

## Troubleshooting
Below are some common issues you may encounter while setting up or running the project:
1. Access denies for user `sweng861_user`@`localhost`
   - Cause: user or password incorrect
   - Fix: Double check .env file and make sure the values for `DB_USER`, `DB_PASSWORD` and `DB_NAME` are set correct  
3. MySQL tables are missing
   - Cause: the database schema is not loaded
   - Fix: Re-run `db_setup.sql` and verify database and tables existed  
5. Address already in use
   - Cause: port `8080` already in used
   - Fix: Kill the process using port `8080` or update `rest-api.py` to use different port  
7. Missing modules or dependencies
   - Cause: Required dependencies are not installed
   -  Fix: Install requirements: `pip install -r requirements.txt`

## Project Structure 
```bash
backend-development/
|-- rest-api.py # REST API implementation
|-- DatabaseManager.py # Database operations 
|-- SoccerDataManager.py # Fetching/Filetering soccer data from web API 
|-- db_setup.sql # MySQL database setup
|-- requirements.txt # Python package dependencies
|-- api.apib # The API blueprint file
|-- .env # Environment values 
|-- cert.pem # SSL certification file
|-- key.pem # SSL private key file 
|-- soccer_data.json # Sample soccer data for testing purpose 
|__ README.md 
```
