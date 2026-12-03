
# QueryMind AI — RAG Architecture

## Overview

QueryMind AI implements retrieval-augmented Text-to-SQL
for analytical questions over an Indian retail dataset.

Unlike conventional document-based RAG applications,
the system retrieves database knowledge and verified
SQL examples to generate analytical queries.

PostgreSQL remains the source of numerical answers.

## Technology Stack

- Python 3.11
- FastAPI
- Pydantic
- PostgreSQL 16
- pgvector 0.8.7
- SQLAlchemy
- Psycopg
- Google GenAI SDK
- SQLGlot
- Docker Compose

## AI Models

- Primary: Gemini 3.5 Flash-Lite
- Fallback: Gemini 3.1 Flash-Lite
- Embeddings: gemini-embedding-001
- Embedding dimensions: 768
- Similarity metric: Cosine similarity

## Knowledge Corpus

| Document Type | Count |
|---|---:|
| Table descriptions | 9 |
| Relationships | 8 |
| Business rules | 8 |
| Domain vocabulary | 5 |
| Verified SQL examples | 8 |
| Total | 38 |

## Ingestion Pipeline

1. Load JSON knowledge documents.
2. Validate documents using Pydantic.
3. Verify unique document identifiers.
4. Calculate SHA-256 content hashes.
5. Detect new or modified documents.
6. Generate and normalize embeddings.
7. Store documents using PostgreSQL UPSERT.

The pipeline supports incremental ingestion and
resumption following interrupted API requests.

## Retrieval Pipeline

1. Validate the incoming question.
2. Generate a 768-dimensional query embedding.
3. Search compatible stored embeddings.
4. Retrieve five domain knowledge documents.
5. Retrieve three verified SQL examples.
6. Return ranked context and retrieval metadata.

Both retrieval categories reuse the same query vector.

Exact nearest-neighbour search is used because the
initial corpus is small.

## Generation Pipeline

1. Extract the live database schema.
2. Retrieve relevant knowledge.
3. Construct an augmented system prompt.
4. Generate structured SQL using Gemini.
5. Validate the response using Pydantic.
6. Validate SQL using SQLGlot.
7. Execute SQL through a restricted database account.
8. Return database-grounded results.

## Database Security

The application uses three database roles:

- querymind_user: Administrative and ingestion operations.
- querymind_reader: Restricted analytical SQL execution.
- querymind_knowledge_reader: Restricted vector retrieval.

Additional controls include:

- Read-only transactions.
- AST-based SQL validation.
- Table and SQL construct allowlists.
- Statement timeouts.
- Maximum 200 returned rows.
- Verified-example filtering.
- Environment-based credential management.

## Measured Ingestion Performance

Initial ingestion:

- Documents inserted: 38
- Embedding requests: 38
- Elapsed time: 28.737 seconds

Repeated unchanged ingestion:

- Documents skipped: 38
- Embedding requests: 0
- Elapsed time: 0.016 seconds

The observed runtime improvement was approximately
1,796 times for unchanged-corpus re-ingestion.

## Multilingual Embedding Experiment

English versus Hinglish similarity: 0.9467

English versus unrelated cooking question: 0.6380

These are individual development experiments,
not comprehensive multilingual accuracy metrics.

## Verified RAG Results

Financial year 2025-26 recognised revenue:

- Reference: INR 38,135,004.65
- RAG result: INR 38,135,004.65
- End-to-end latency: 3.013 seconds

Completed and paid UPI orders:

- Reference: 1,371
- RAG result: 1,371
- End-to-end latency: 2.7768 seconds

## Baseline Versus RAG

Question:
UP mein 2025 mein total sales kitni hui?

| Metric | Baseline | RAG |
|---|---:|---:|
| Result (INR) | 5,227,994.35 | 5,227,994.35 |
| Input tokens | 1567 | 3016 |
| Output tokens | 224 | 228 |
| Total generation tokens | 1791 | 3244 |
| Latency (seconds) | 7.0453 | 11.1684 |

Both architectures produced the correct answer.

RAG increased generation token consumption and
latency in this experiment. An overall accuracy
improvement has not yet been established.

## Current Limitations

- Full database schema remains in the RAG prompt.
- Fixed Top-K retrieval configuration.
- No hybrid retrieval or reranking.
- No explicit entity resolution pipeline.
- No selective schema linking.
- No automatic SQL correction.
- No comprehensive held-out evaluation.
- No public authentication or rate limiting.
- Synthetic dataset only.

## Future Work

Day 4 will introduce entity lookup, schema linking,
foreign-key graph traversal and controlled SQL correction.

The final architecture will be compared against the
original baseline using independent reference queries.
