
BEGIN;

CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS knowledge;

CREATE TABLE IF NOT EXISTS knowledge.documents (
    document_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    document_key VARCHAR(150) NOT NULL UNIQUE,

    document_type VARCHAR(30) NOT NULL CHECK (
        document_type IN (
            'table_description',
            'business_rule',
            'domain_vocabulary',
            'relationship',
            'sql_example'
        )
    ),

    title VARCHAR(250) NOT NULL,

    content TEXT NOT NULL CHECK (
        LENGTH(TRIM(content)) > 0
    ),

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    embedding public.vector(768) NOT NULL,

    embedding_model VARCHAR(100) NOT NULL,

    content_hash VARCHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_documents_type
ON knowledge.documents(document_type);

CREATE INDEX IF NOT EXISTS idx_documents_model
ON knowledge.documents(embedding_model);

REVOKE ALL ON SCHEMA knowledge FROM PUBLIC;

COMMIT;
