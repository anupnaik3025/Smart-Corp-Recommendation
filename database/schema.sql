CREATE DATABASE IF NOT EXISTS smart_crop_advisor
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE smart_crop_advisor;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('farmer', 'admin') NOT NULL DEFAULT 'farmer',
  location VARCHAR(120) NULL,
  preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  n DECIMAL(8, 2) NOT NULL,
  p DECIMAL(8, 2) NOT NULL,
  k DECIMAL(8, 2) NOT NULL,
  temperature DECIMAL(6, 2) NOT NULL,
  humidity DECIMAL(6, 2) NOT NULL,
  ph DECIMAL(5, 2) NOT NULL,
  rainfall DECIMAL(8, 2) NOT NULL,
  predicted_crop VARCHAR(80) NOT NULL,
  confidence DECIMAL(6, 4) NOT NULL,
  top_predictions_json JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_recommendations_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  INDEX idx_recommendations_user_created (user_id, created_at),
  INDEX idx_recommendations_crop (predicted_crop)
);

CREATE TABLE IF NOT EXISTS contact_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(160) NOT NULL,
  subject VARCHAR(200) NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
