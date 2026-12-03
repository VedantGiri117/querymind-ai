
# QueryMind AI — Enhanced Text-to-SQL Architecture

## Overview

QueryMind AI implements a FLINT-inspired Text-to-SQL
architecture designed for multilingual analytical
questions over a synthetic Indian retail dataset.

The enhanced architecture extends conventional RAG
with deterministic entity resolution, graph-based
schema linking, focused context construction and
execution-guided SQL correction.

## Architecture Components

### 1. Database Entity Lookup

The entity catalogue contains 248 records across:

- States: 12
- Cities: 20
- Categories: 10
- Products: 200
- Payment methods: 6

Entity identifiers are retrieved directly from
PostgreSQL instead of being hardcoded.

### 2. Multilingual Entity Linking

The entity linker uses:

- Unicode normalization.
- Case folding.
- Word-level tokenization.
- Curated Indian entity aliases.
- Hash-map indexing.
- Greedy longest-phrase matching.
- Context-based state abbreviation heuristics.
- Duplicate removal.
- Ambiguity detection.

The component requires no additional LLM requests.

### 3. Database Relationship Graph

PostgreSQL tables are represented as graph nodes,
while foreign-key relationships form graph edges.

Current graph:

- Nodes: 9
- Foreign-key edges: 8
- Degree sum: 16
- Connected graph: Yes
- Tree structure: Yes

The graph is dynamically constructed using
SQLAlchemy database introspection.

### 4. BFS Join-Path Discovery

Breadth-First Search discovers minimum-hop paths
between required tables.

The implementation uses:

- Adjacency lists.
- Deque-based queues.
- Parent tracking.
- Visited-node tracking.
- Shortest-path reconstruction.
- Intermediate table discovery.
- Duplicate join-edge elimination.

BFS traversal complexity is O(V + E).

### 5. Analytical Intent Detection

A deterministic classifier identifies analytical
operations such as customer count, order count,
revenue, product revenue, sales volume, catalogue
analysis and average order value.

Detected uncertainty triggers full-schema fallback.

### 6. Selective Schema Linking

Required tables are identified using analytical
intent and resolved entities.

BFS discovers intermediate tables required to
connect the selected schema.

All columns within selected tables are retained
to avoid aggressive and potentially incorrect
column pruning.

### 7. Context Optimisation

The enhanced prompt includes:

- Mandatory security and business instructions.
- Focused database schema.
- Resolved entity identifiers.
- Valid foreign-key join conditions.
- Compatible retrieved domain knowledge.
- Compatible verified SQL examples.

Retrieved documents referencing excluded tables
are removed from the augmented context.

### 8. Execution-Guided SQL Correction

Eligible PostgreSQL errors are classified using
SQLSTATE codes.

The correction model receives:

- Original user question.
- Original system prompt.
- Failed SQL.
- Sanitised error description.
- SQLSTATE error code.

Only one logical correction attempt is allowed.

Security violations, permission errors, timeouts
and connection failures do not trigger correction.

Corrected SQL must pass the original SQLGlot
validator and read-only execution controls.

## API Architecture

POST /query supports three modes:

- baseline
- rag
- enhanced

Baseline remains the default for backward
compatibility.

## Measured Schema Optimisation

Customer count in Uttar Pradesh:

| Metric | Full | Selected |
|---|---:|---:|
| Tables | 9 | 3 |
| Columns | 34 | 10 |
| Foreign keys | 8 | 2 |
| Schema characters | 2783 | 706 |

Measured schema character reduction: 74.63%.

## Measured Generation Performance

Development question:

UP mein 2025 mein total sales kitni hui?

Reference answer: INR 5,227,994.35.

| Metric | Baseline | RAG | Enhanced |
|---|---:|---:|---:|
| Correct result | Yes | Yes | Yes |
| Input tokens | 1567 | 3016 | 2157 |
| Output tokens | 232 | 236 | 205 |
| Total generation tokens | 1799 | 3252 | 2362 |
| End-to-end seconds | 10.8255 | 2.2081 | 2.6403 |
| Schema tables | 9 | 9 | 5 |

Enhanced mode reduced generation token
consumption by 27.37% compared with RAG
in this development experiment.

These measurements are not a comprehensive
accuracy or latency benchmark.

## SQL Correction Experiment

Initial SQL:

SELECT COUNT(customer_ids) FROM retail.customers;

PostgreSQL SQLSTATE: 42703.

Corrected SQL:

SELECT COUNT(*) AS value FROM retail.customers;

Reference result: 2000 customers.
Corrected result: 2000 customers.
Correction attempts: 1.
Correction generation latency: 2.145 seconds.
Correction generation tokens: 1439.

## Security

- AST-based SQL validation.
- Restricted database roles.
- Read-only transactions.
- Statement and lock timeouts.
- Maximum returned result rows.
- Separate knowledge retrieval permissions.
- Bounded correction attempts.
- Sanitised database error feedback.

## Limitations

- Rule-based intent detection has limited coverage.
- Curated aliases cannot resolve every spelling.
- Schema selection can omit necessary tables.
- Retrieval similarity does not guarantee relevance.
- Successful SQL execution does not guarantee
  semantic correctness.
- The dataset is synthetic.
- Overall accuracy improvements require independent
  held-out evaluation.
- Public authentication, rate limiting and tenant
  isolation are not implemented.

## Research Attribution

The architecture is inspired by FLINT:
From Benchmarks to Production: A Text-to-SQL
System for Complex Financial Data.

QueryMind AI is an independent implementation
adapted to an Indian retail domain, rather than
an exact reproduction of the research system.
