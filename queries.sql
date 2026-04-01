-- HR Employee Analytics — Natural Language Queries
-- Project 3 Submission — Track 3

-- Register Gemini model for ai.if() queries
CALL google_ml.create_model(
  model_id => 'gemini-25-flash',
  model_request_url => 'https://aiplatform.googleapis.com/v1/projects/YOUR_PROJECT_ID/locations/global/publishers/google/models/gemini-2.5-flash:generateContent',
  model_qualified_name => 'gemini-25-flash',
  model_provider => 'google',
  model_type => 'llm',
  model_auth_type => 'alloydb_service_agent_iam'
);

-- Query 1: Top 5 highest paid employees
-- Natural language: "Who are the top 5 highest paid employees?"
SELECT name, department, role, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;

-- Query 2: Semantic vector search
-- Natural language: "Find senior engineers with high performance in Bangalore"
SELECT name, department, role, salary, performance_score,
  ROUND(CAST(1 - (emp_vector <=> embedding(
    'text-embedding-005',
    'senior engineer with high performance in Bangalore'
  )::vector) AS NUMERIC), 4) AS similarity_score
FROM employees
WHERE emp_vector IS NOT NULL
ORDER BY similarity_score DESC
LIMIT 5;

-- Query 3: AI natural language filter using ai.if()
-- Natural language: "Show me all employees in leadership or senior positions"
SELECT name, department, role, salary, performance_score
FROM employees
WHERE ai.if(
  prompt => 'Is this role "' || role || '" a leadership or senior position?',
  model_id => 'gemini-25-flash'
)
ORDER BY salary DESC;
