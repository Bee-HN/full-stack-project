-- Create user
CREATE USER IF NOT EXISTS 'sweng861_user'@'localhost' IDENTIFIED BY 'sweng861_password';

-- Grant privileges
GRANT CREATE, SELECT, INSERT, UPDATE, DELETE ON sweng861_db.* TO 'sweng861_user'@'localhost';
FLUSH PRIVILEGES;

-- Create database
DROP DATABASE IF EXISTS sweng861_db;
CREATE DATABASE IF NOT EXISTS sweng861_db;
USE sweng861_db;

-- Create table for user 
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);