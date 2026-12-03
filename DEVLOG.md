
### Day 1 — Implementation Results

- Implemented FastAPI backend and Swagger documentation.
- Configured PostgreSQL and pgvector using Docker Compose.
- Established SQLAlchemy and Psycopg database connectivity.
- Implemented database-aware health checks.
- Verified HTTP 200 and HTTP 503 failure handling.
- Resolved Ruff import sorting warnings.
- Designed nine relational tables with eight foreign keys.
- Generated 47,371 synthetic Indian retail records.
- Implemented reproducible Python data ingestion.
- Used atomic transactions and parameterised SQL.
- Executed the first multi-table business intelligence query.

### Day 2 Objectives

- Create a restricted read-only PostgreSQL role.
- Integrate and test the Google Gemini API.
- Implement dynamic database schema extraction.
- Generate PostgreSQL queries from natural language.
- Implement SQLGlot validation.
- Execute validated SQL using restricted credentials.
- Build the first functional POST /query endpoint.


## Day 2 - Gemini and Text-to-SQL

### Completed Implementation

- Restricted PostgreSQL execution role.
- Separate SQLAlchemy read-only engine.
- Gemini API integration and token tracking.
- Configurable primary and fallback models.
- Dynamic database schema introspection.
- Zero-shot domain-aware prompt engineering.
- Pydantic structured SQL generation.
- SQLGlot AST-based validation.
- Automated SQL security tests.
- Restricted SQL execution and serialization.
- End-to-end Text-to-SQL query pipeline.
- FastAPI POST /query endpoint.
- Deterministic database-grounded answer formatting.

### Verified Results

- 18 SQL validator tests passed.
- English and Hinglish SQL generation demonstrated.
- Customer count verified: 2,000.
- UP 2025 revenue verified: INR 5,227,994.35.
- Generated result matched independent reference SQL.
- Observed end-to-end latency: 2.0255 seconds.

### Day 3 Objectives

- Understand embeddings and vector similarity.
- Integrate an embedding model.
- Create the pgvector knowledge schema.
- Build a domain-specific knowledge base.
- Store verified SQL examples.
- Implement semantic retrieval.
- Introduce RAG-enhanced SQL generation.


## Day 3 — Retrieval-Augmented Generation

### Completed Implementation

- Gemini embedding model integration.
- 768-dimensional normalized embeddings.
- Cosine similarity and multilingual experiments.
- PostgreSQL vector knowledge schema.
- Dedicated read-only knowledge retrieval account.
- Thirty curated domain knowledge documents.
- Eight independently verified SQL examples.
- SHA-256 content hashing.
- Incremental and resumable knowledge ingestion.
- PostgreSQL UPSERT-based document management.
- Persistent vector storage.
- Category-aware semantic retrieval.
- Dynamic few-shot prompting.
- RAG-enhanced structured SQL generation.
- End-to-end RAG execution pipeline.
- Baseline and RAG API mode selection.

### Verified Results

- 38 successfully stored knowledge documents.
- 768 dimensions per embedding.
- Approximately 114 kB of stored vectors.
- 8/8 verified SQL examples.
- First ingestion completed in 28.737 seconds.
- Unchanged ingestion completed in 0.016 seconds.
- Zero repeated embedding requests.
- English-Hinglish cosine similarity: 0.9467.
- Financial-year revenue and UPI queries matched
  their reference results.
- Both query architectures accessible through Swagger.

### Research Observations

The RAG architecture currently uses more context
than the baseline because retrieved knowledge is
added to the complete database schema.

Semantic retrieval sometimes misses important
geographical information in complex questions.

This motivates the implementation of explicit
entity linking and selective schema linking.

### Day 4 Objectives

- Database entity lookup.
- Indian entity aliases.
- Entity linking.
- Foreign-key relationship graphs.
- Relevant table selection.
- Join-path discovery.
- Selective schema context.
- Controlled SQL error correction.
- FLINT-inspired enhanced query pipeline.
