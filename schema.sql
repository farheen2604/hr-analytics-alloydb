-- HR Employee Analytics — AlloyDB AI Project
-- Track 3 Project Submission

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;

-- Grant embedding function access
GRANT EXECUTE ON FUNCTION embedding TO postgres;

-- Create employees table
CREATE TABLE IF NOT EXISTS employees (
  employee_id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  department TEXT NOT NULL,
  role TEXT NOT NULL,
  salary NUMERIC NOT NULL,
  performance_score NUMERIC CHECK (performance_score BETWEEN 1.0 AND 5.0),
  years_experience INT,
  location TEXT,
  joining_date DATE,
  emp_vector VECTOR(768)
);
