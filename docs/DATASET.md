
# Indian Retail Intelligence Dataset

## Overview

A reproducible synthetic Indian retail dataset developed
for QueryMind AI's research-inspired Text-to-SQL system.

The dataset does not contain real customer information
or actual Indian retail transaction records.

## Dataset Statistics

| Table | Records |
|---|---:|
| States and UTs | 12 |
| Cities | 20 |
| Customers | 2,000 |
| Categories | 10 |
| Products | 200 |
| Orders | 10,000 |
| Order Items | 25,123 |
| Payments | 10,000 |
| Payment Methods | 6 |
| Total | 47,371 |

## Database Architecture

- PostgreSQL 16
- Nine relational tables
- Eight foreign-key relationships
- Normalised database schema
- Primary keys, foreign keys and CHECK constraints

## Generation Method

- Python 3.11
- Faker with Indian locale
- Fixed random seed: 42
- SQLAlchemy batch insertions
- Atomic database transactions
- Decimal-based financial calculations

## Business Rules

- All monetary amounts are denominated in INR.
- Revenue includes completed and paid orders.
- Discounts are applied to individual order items.
- Each order has one payment record.
- Refunded payments are excluded from recognised revenue.
- Customer location represents the geographical region.
- The generation window is December 2023 to November 2026.

## Limitations

- All records are synthetic.
- Payment processing is simplified.
- GST and partial payments are not currently modelled.
- Customer geography does not represent delivery addresses.
- Data distributions do not represent real market behaviour.

## Reproduction

On a fresh PostgreSQL database, initialise the retail
schema using data/seed/001_schema.sql.

From the project root, execute:

    PYTHONPATH=backend python -m app.ingestion.seed_retail

The script rejects non-empty retail tables to prevent
duplicate ingestion.
