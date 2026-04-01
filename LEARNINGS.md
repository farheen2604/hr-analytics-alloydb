# Learnings & Troubleshooting — HR Analytics AlloyDB AI Project

Track 3 Project — Build AI-powered applications using AI-ready databases like AlloyDB.

---

## Key Learnings

### 1. What is AlloyDB AI?
AlloyDB AI is a set of built-in AI capabilities inside AlloyDB for PostgreSQL.
It allows you to:
- Generate vector embeddings directly inside SQL using embedding()
- Call Gemini models from inside SQL queries using google_ml.predict()
- Filter results using natural language logic with ai.if()
- Perform semantic similarity search using pgvector

The key insight: AI logic moves INTO the database — eliminating the need
to pull data out to an application layer for processing.

### 2. Two extensions power everything
- pgvector — stores and searches vector embeddings
- google_ml_integration — connects AlloyDB to Vertex AI models
```sql
CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;
```

### 3. In-database embeddings
Instead of generating embeddings in Python and sending them to the DB,
AlloyDB does it all in one SQL statement:
```sql
UPDATE employees
SET emp_vector = embedding(
  'text-embedding-005',
  name || ' ' || department || ' ' || role || ' ' || location
)::vector;
```

This is faster, cleaner and keeps AI logic in the data layer.

### 4. Vector similarity search
pgvector uses the <=> operator for cosine distance:
- 0 = identical vectors
- 1 = completely different vectors
- Lower score = more similar
```sql
1 - (emp_vector <=> query_vector) AS similarity_score
```
Subtracting from 1 converts distance to similarity (higher = more similar).

### 5. ai.if() — semantic filtering inside SQL
ai.if() lets you use natural language as a WHERE clause condition.
Instead of writing complex rules, you just ask Gemini:
```sql
WHERE ai.if(
  prompt => 'Is this role "' || role || '" a leadership position?',
  model_id => 'gemini-25-flash'
)
```

This is the most powerful AlloyDB AI feature — combining SQL filtering
with LLM reasoning in a single query.

### 6. Model registration is required for ai.if()
Google Available models (shown in model_info_view) cannot be used
directly with ai.if() — they need to be USER_REGISTERED with a
full project-specific URL:
```sql
CALL google_ml.create_model(
  model_id => 'gemini-25-flash',
  model_request_url => 'https://aiplatform.googleapis.com/v1/projects/YOUR_PROJECT/locations/global/publishers/google/models/gemini-2.5-flash:generateContent',
  model_provider => 'google',
  model_type => 'llm',
  model_auth_type => 'alloydb_service_agent_iam'
);
```

### 7. AlloyDB vs BigQuery for AI workloads

| | AlloyDB | BigQuery |
|---|---|---|
| Type | Transactional database | Data warehouse |
| AI | In-database via google_ml_integration | External via BigQuery ML |
| Vectors | pgvector (native) | Limited |
| ai.if() | Yes | No |
| Best for | Real-time AI + transactional | Batch analytics |

### 8. Cluster vs Instance
- Cluster = the container holding everything (network, region, config)
- Instance = the actual database server you connect to
- A cluster can have one primary + multiple read pool instances

---

## Issues Faced and Fixes

### Issue 1 — Password authentication failed

**Error:**
```
pg8000.dbapi.ProgrammingError: password authentication failed for user "postgres"
```

**Why it occurred:**
The default password assumed was 'alloydb' but the actual password
set during cluster creation was different.

**Fix:**
```bash
gcloud alloydb users set-password postgres \
  --cluster=far-lab2-alloydb-cluster \
  --region=us-central1 \
  --project=adk-mcp-491318 \
  --password=alloydb123
```

**How to avoid next time:**
Note down the password immediately when creating the AlloyDB cluster.
The setup script prompts for it — write it down before proceeding.

---

### Issue 2 — Resource not found for prediction request

**Error:**
```
postgresql error: Resource not found for the prediction request.
```

**Why it occurred:**
Using a GOOGLE_AVAILABLE model directly with ai.if() without
registering it with the full project-specific URL.
Google Available models use shorthand URLs that don't include
the project ID — these work for embedding() but not for ai.if().

**Fix:**
Register the model with the full Vertex AI URL including project ID:
```sql
CALL google_ml.create_model(
  model_id => 'gemini-25-flash',
  model_request_url => 'https://aiplatform.googleapis.com/v1/projects/adk-mcp-491318/locations/global/publishers/google/models/gemini-2.5-flash:generateContent',
  model_provider => 'google',
  model_type => 'llm',
  model_auth_type => 'alloydb_service_agent_iam'
);
```

**How to avoid next time:**
For ai.if() always use USER_REGISTERED models with full project URL.
Check model status with:
```sql
SELECT model_id, model_availability
FROM google_ml.model_info_view
WHERE model_type = 'llm';
```

---

### Issue 3 — gemini-2.0-flash ai.if() fails with us-central1 location

**Error:**
```
Resource not found for the prediction request.
```

**Why it occurred:**
gemini-2.0-flash was registered with us-central1 location URL but
ai.if() requires the global endpoint for LLM calls.

**Fix:**
Register a new model entry using the global location:
```sql
CALL google_ml.create_model(
  model_id => 'gemini-flash',
  model_request_url => 'https://aiplatform.googleapis.com/v1/projects/adk-mcp-491318/locations/global/publishers/google/models/gemini-2.0-flash:generateContent',
  ...
);
```

**How to avoid next time:**
Always use locations/global in the model_request_url for LLM models
used with ai.if(). Use locations/us-central1 only for embedding models.

---

### Issue 4 — GCS bucket public access blocked

**Error:**
```
Upload failed.
```

**Why it occurred:**
Google Cloud enables Public Access Prevention by default on new buckets.
This blocks allUsers from being granted objectViewer/objectCreator roles.

**Fix:**
```bash
# Disable public access prevention first
gcloud storage buckets update gs://neighborloop-images-adk-mcp \
  --no-public-access-prevention

# Then grant public access
gcloud storage buckets add-iam-policy-binding gs://neighborloop-images-adk-mcp \
  --member=allUsers \
  --role=roles/storage.objectViewer

gcloud storage buckets add-iam-policy-binding gs://neighborloop-images-adk-mcp \
  --member=allUsers \
  --role=roles/storage.objectCreator
```

**How to avoid next time:**
Always disable public access prevention before granting allUsers
permissions on a GCS bucket used for demo/lab purposes.

---

### Issue 5 — Cloud Shell session timeout loses gcloud auth

**Error:**
```
You do not currently have an active account selected.
Please run: gcloud auth login
```

**Why it occurred:**
Cloud Shell sessions time out after periods of inactivity.
Authentication credentials are lost when the session restarts.

**Fix:**
```bash
gcloud auth login
gcloud auth application-default login
gcloud config set account farheen.learning264@gmail.com
gcloud config set project adk-mcp-491318
```

**How to avoid next time:**
At the start of every Cloud Shell session always run:
```bash
gcloud auth list
gcloud config get-value project
```
If not authenticated, re-authenticate immediately.

---

## Pre-Lab Checklist for AlloyDB Labs
```bash
# 1. Set correct project
gcloud config set project YOUR_PROJECT_ID

# 2. Enable AlloyDB APIs
gcloud services enable \
  alloydb.googleapis.com \
  servicenetworking.googleapis.com \
  aiplatform.googleapis.com

# 3. Grant Vertex AI role to AlloyDB service account
PROJECT_ID=$(gcloud config get-value project)
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:service-$(gcloud projects describe $PROJECT_ID \
  --format='value(projectNumber)')@gcp-sa-alloydb.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"

# 4. Enable extensions in AlloyDB Studio
# CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
# CREATE EXTENSION IF NOT EXISTS vector;
# GRANT EXECUTE ON FUNCTION embedding TO postgres;

# 5. Always use global location for LLM model registration
# Always use USER_REGISTERED models for ai.if()
# Always note down AlloyDB password at cluster creation time
```

---

## AlloyDB AI Quick Reference
```sql
-- Generate embedding
SELECT embedding('text-embedding-005', 'your text here');

-- Semantic search
SELECT *, 1 - (vector_col <=> embedding('text-embedding-005', 'query')::vector)
AS score FROM table ORDER BY score DESC LIMIT 5;

-- AI filtering
SELECT * FROM table
WHERE ai.if(
  prompt => 'Your natural language condition about "' || column || '"',
  model_id => 'your-registered-model-id'
);

-- List all models
SELECT model_id, model_availability, model_type
FROM google_ml.model_info_view;

-- Register a model
CALL google_ml.create_model(
  model_id => 'my-model',
  model_request_url => 'https://aiplatform.googleapis.com/v1/projects/PROJECT_ID/locations/global/publishers/google/models/gemini-2.5-flash:generateContent',
  model_provider => 'google',
  model_type => 'llm',
  model_auth_type => 'alloydb_service_agent_iam'
);
```
