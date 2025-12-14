-- Create test database for pytest
-- This script runs automatically when MySQL container starts for the first time
CREATE DATABASE IF NOT EXISTS csv_transformer_test;
GRANT ALL PRIVILEGES ON csv_transformer_test.* TO 'csv_user'@'%';
FLUSH PRIVILEGES;

