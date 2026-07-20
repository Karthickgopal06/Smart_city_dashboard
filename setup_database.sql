-- ============================================
-- Smart City Dashboard — MySQL Setup Script
-- Run this in MySQL Workbench or terminal
-- ============================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS smart_city_db;
USE smart_city_db;

-- Step 2: Create the users table
CREATE TABLE IF NOT EXISTS users (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(100) NOT NULL UNIQUE,
    password   VARCHAR(255) NOT NULL,
    email      VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Step 3: Insert a default admin user
INSERT IGNORE INTO users (username, password, email)
VALUES ('admin', 'admin123', 'admin@smartcity.in');

-- Step 4: Verify
SELECT * FROM users;
