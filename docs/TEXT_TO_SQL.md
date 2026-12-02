
# Baseline Text-to-SQL Architecture

## Overview

QueryMind AI converts natural-language analytical
questions into PostgreSQL queries and executes them
against a synthetic Indian retail dataset.

## AI Configuration

- Primary model: Gemini 3.5 Flash-Lite
- Fallback model: Gemini 3.1 Flash-Lite
- SDK: Google GenAI
- Prompting strategy: Zero-shot, full-schema prompting
- Structured output: Pydantic and JSON Schema

## Processing Pipeline

1. Validate the user question.
2. Extract database metadata dynamically.
3. Construct system instructions and business rules.
4. Generate structured SQL using Gemini.
5. Validate SQL using SQLGlot.
6. Execute using a restricted PostgreSQL account.
7. Serialize the results.
8. Construct an answer from database results.

## Security Controls

- Restricted database role
- Read-only transactions
- AST-based SQL validation
- Table and SQL construct allowlists
- Single-statement enforcement
- Five-second statement timeout
- Two-second lock timeout
- Maximum 200 returned rows
- Input length restrictions
- Controlled API error responses
- Environment-based credential management

## Verified Results

Dataset:
- 47,371 synthetic records
- 9 relational tables
- 34 columns
- 8 foreign-key relationships

Question:
UP mein 2025 mein total sales kitni hui?

Generated query result: INR 5,227,994.35
Independent reference result: INR 5,227,994.35

Observed performance for this request:
- LLM latency: 1.867 seconds
- Database execution: 0.022 seconds
- Total latency: 2.0255 seconds
- Input tokens: 1,567
- Output tokens: 239
- Total tokens: 1,806

The generated result matched the reference result exactly.

## Current Limitations

- Only synthetic retail data is supported.
- SQL support is deliberately restricted.
- CTEs and subqueries are not supported yet.
- No retrieval-augmented generation yet.
- No entity lookup or automated schema linking yet.
- No comprehensive accuracy benchmark yet.
- No public API authentication or rate limiting yet.
- SQL validation is not a complete security sandbox.

## Research Evaluation

The baseline will be compared with a retrieval-augmented
Text-to-SQL system using the same primary model and
independently established reference SQL queries.

Fallback will be disabled during controlled evaluation.
