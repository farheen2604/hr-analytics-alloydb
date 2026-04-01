# HR Employee Analytics — AlloyDB AI Project

A database-centric AI project built with **AlloyDB for PostgreSQL** that enables
natural language querying of HR employee data using AlloyDB AI capabilities.

**Track 3 Project Submission** — Build AI-powered applications using AI-ready databases like AlloyDB.

---

## Use Case

> "Querying employee performance and salary data using natural language to identify
> top performers, senior roles, and high-value talent across departments."

---

## What It Does

- Stores HR employee data in AlloyDB for PostgreSQL
- Generates vector embeddings using `text-embedding-005` directly in SQL
- Performs semantic similarity search using `pgvector`
- Uses `ai.if()` with Gemini 2.5 Flash for intelligent role classification
- Answers natural language questions about employees without writing complex SQL

---

## Dataset

Custom HR Employee dataset with 20 employees across departments:

| Column | Type | Description |
|---|---|---|
| employee_id | SERIAL | Primary key |
| name | TEXT | Employee name |
| department | TEXT | Engineering, Data Science, Product, HR, Finance |
| role | TEXT | Job title |
| salary | NUMERIC | Annual salary |
| performance_score | NUMERIC | Score between 1.0 and 5.0 |
| years_experience | INT | Years of experience |
| location | TEXT | City |
| joining_date | DATE | Date of joining |
| emp_vector | VECTOR(768) | AI embedding for semantic search |

---

## Natural Language Queries

### Query 1 — Top 5 Highest Paid Employees
```sql
SELECT name, department, role, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;
```

### Query 2 — Semantic Search
```sql
SELECT name, department, role, salary, performance_score,
  ROUND(CAST(1 - (emp_vector <=> embedding(
    'text-embedding-005',
    'senior engineer with high performance in Bangalore'
  )::vector) AS NUMERIC), 4) AS similarity_score
FROM employees
WHERE emp_vector IS NOT NULL
ORDER BY similarity_score DESC
LIMIT 5;
```

### Query 3 — AI Natural Language Filter
```sql
SELECT name, department, role, salary, performance_score
FROM employees
WHERE ai.if(
  prompt => 'Is this role "' || role || '" a leadership or senior position?',
  model_id => 'gemini-25-flash'
)
ORDER BY salary DESC;
```

---

## Setup Instructions

### Step 1 — Create AlloyDB Cluster
Follow: https://codelabs.developers.google.com/quick-alloydb-setup

### Step 2 — Enable Extensions
```sql
CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;
GRANT EXECUTE ON FUNCTION embedding TO postgres;
```

### Step 3 — Run Schema
Run `schema.sql` in AlloyDB Studio

### Step 4 — Load Data
Run `data.sql` in AlloyDB Studio

### Step 5 — Grant Vertex AI Role
```bash
PROJECT_ID=your-project-id
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:service-$(gcloud projects describe $PROJECT_ID \
  --format='value(projectNumber)')@gcp-sa-alloydb.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"
```

### Step 6 — Register Gemini Model
Run `queries.sql` in AlloyDB Studio

---

## Tech Stack

| Component | Technology |
|---|---|
| Database | AlloyDB for PostgreSQL 17 |
| Vector Search | pgvector extension |
| AI Integration | google_ml_integration extension |
| Embedding Model | text-embedding-005 |
| LLM | Gemini 2.5 Flash via Vertex AI |
| Natural Language Filter | ai.if() function |
| Cloud | Google Cloud (us-central1) |

---

## References

- [AlloyDB Documentation](https://cloud.google.com/alloydb/docs)
- [AlloyDB AI](https://cloud.google.com/alloydb/docs/ai/work-with-embeddings)
- [pgvector](https://github.com/pgvector/pgvector)
- [google_ml_integration](https://cloud.google.com/alloydb/docs/vertex-ai/invoke-predictions)
- [Codelab: AlloyDB Quick Setup](https://codelabs.developers.google.com/quick-alloydb-setup)
- [Codelab: Surplus Engine with AlloyDB](https://codelabs.developers.google.com/gemini-3-flash-on-alloydb-sustainability-app)
