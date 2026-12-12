# Frontend development using REACT

A simple web app that lets users register and log in using either a username/password or OAuth 2.0 via Google and Facebook.

## Setting Up and Running the React App

### 1. Install Node.js and npm

`Node.js` comes with `npm` (Node Package Manager), which is required to create and run a React app.
Install `Node.js` if you don't already have it.

macOS (using Homebrew)
```bash
brew install node
```

Verify installation
```bash
node -v   # Check Node.js version
npm -v    # Check npm version
```
| Make sure both commands return a version number.

### 2. Install Additional Tools or Packages:
   
Enter the following command to install packages dependencies

```bash
npm install
```

### 3. Setup HTTPS:
   
Install `mkcert` to genereate local self-sign certificate and private key files.  

```bash
brew install mkcert
mkcert -install
mkcert localhost
```
Copy `localhost.pem` and `localhost-key.pem` into your project root.  

Add .env file in the project root:  

```plaintext
HTTPS=true
SSL_CRT_FILE=localhost.pem
SSL_KEY_FILE=localhost-key.pem
```

### 4. Start the React Development Server:
   
To run and test this application, you will need two separate terminal windows: one for the backend server and one for the frontend app.  

Terminal 1: Start the Backend (`login-service`)  

Follow the instructions in the `login-service` app to set up and run the backend server.  

Terminal 2: Start the Frontend  

Navigate to the root directory of this project.  
Run the following command:  

```bash
npm start
```

The app will automatically open in your default browser at:
https://localhost:3000

### 5. Run test cases:
All test files are located in ./src/tests directory. Run the following command to run unit tests for the frontend project 

```bash
npm test
```
