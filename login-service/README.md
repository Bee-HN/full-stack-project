## Author 
**Hoang Nguyen**

This is a symbol web application to demonstrate the implementation and use of OAuth2.0 authorization

## Application Features:
    . Route handler for registration
    . Route handler for deletion 
    . Route handler for login 
    . Route handler for reset-password 
    . Route handler for fetching user
    . Google OAuth2.0
    . Facebook OAuth2.0

## Step 1: Clone Project Repo: 
Make sure you have Python 3.7+ and pip installed.
Clone the project from github

```bash
git clone https://github.com/hoangnguyen5147/sweng861-projects.git
cd project-repositor/login-service
```

## Step 2: Setup Virture Environment (Optional): 
Run the following command to create and activate a Python virture environment to run the project. Virture environment make sure the project can run in an isolated and independent from local setup

```bash
python -m venv venv
source ./venv/bin/activate
```
## Step 3: Install Dependencies: 
Run the following command to install required packages for the project

```bash
pip install -r requirements.txt
```

## Step 4: Download and Add .env file: 
Download `env` file from Azure container via shared link (The link to the download env will be provided separately).  
Rename `env` to `.env` file after download.  
Add the downloaded `.env` file in the root directory of the project repository.  
Note: you can create your own `.env` file following the same format from the provided `.env` file to use your own client ids and client secrets   

## Hidden File: 
`.` file is hidden by default so following the following instruction if you can't see the file in your directory.  
macOS (Finder): Open folder where `.env` is -> Press `Command + Shift + .`   
Windows (File Explorer): Open folder where `.env` is -> Select the `View` tab at the top -> Check the box `Hidden Items`.  

## Step 5: Database Setup: 
This app requires a MySQL database to store user information. Follow the steps below to set it up:

Install MySQL (if you don’t have it already):
```bash
brew install mysql
```

Start MySQL and run the db_setup.sql file to create the necessary tables:
```bash
brew services start mysql
mysql -u root < db_setup.sql
```

Login with the new user and verify that the users table has been created:
```bash
mysql -u sweng861_user -p
```

When prompted, enter the password:
```bash
sweng861_password
```
Note: The username and password are defined in the db_setup.sql file. You can change them if needed.

Verify the users table:
```bash
USE sweng861_db;
SHOW TABLES;
```

You should see the `users` table listed in the output.

## Step 6: Setup local ssl certificate for HTTPS:
This app is served over HTTPS, so a self-signed certificate and private key are required.

Install mkcert (if you don’t already have it):
```bash
brew install mkcert
```

Generate a certificate and key for localhost:
```bash
mkcert -install
mkcert localhost
```

This will create two files:

`localhost.pem` → certificate

`localhost-key.pem` → private key

Copy the files to the root directory of your project.

| Your app will now be able to run over HTTPS using these local certificates.

## Step 7: Usage: 
Enter the following comamnd to run the app in terminal: 
```bash
python app.py
```
Successfully running app.py will output the following lines.
```bash
 * Serving Flask app `app`
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://localhost:8080
Press CTRL+C to quit
 * Restarting with watchdog (fsevents)
 * Debugger is active!
 * Debugger PIN: 306-095-811
```
## Step 8: Run Unit Test: 
All test cases for login-service project are located in ./tests/test_app.py. Run the following command to run all tests. 
Note: make sure you have `Pytest` installed

```bash
pytest
```

 ## Project Structure:
 ```plaintext
login-service/
|
|-- app.py  
|-- requirements.txt
|-- DatabaseManager.py
|-- db_setup.sql
|-- README.md
|-- tests
    |-- test_app.py
|__ docs/
    |__ OAuth2.pdf
```

## Flow Charts:
[View Flow Diagram](docs/OAuth2.pdf)

