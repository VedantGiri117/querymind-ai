
BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'querymind_knowledge_reader'
    ) THEN
        CREATE ROLE querymind_knowledge_reader WITH LOGIN;
    END IF;
END
$$;

ALTER ROLE querymind_knowledge_reader WITH
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS;

GRANT CONNECT ON DATABASE querymind
TO querymind_knowledge_reader;

GRANT USAGE ON SCHEMA knowledge
TO querymind_knowledge_reader;

GRANT USAGE ON SCHEMA public
TO querymind_knowledge_reader;

GRANT SELECT ON knowledge.documents
TO querymind_knowledge_reader;

ALTER ROLE querymind_knowledge_reader
SET default_transaction_read_only = on;

ALTER ROLE querymind_knowledge_reader
SET statement_timeout = '5s';

ALTER ROLE querymind_knowledge_reader
SET lock_timeout = '2s';

ALTER ROLE querymind_knowledge_reader
SET idle_in_transaction_session_timeout = '10s';

ALTER ROLE querymind_knowledge_reader
SET search_path = pg_catalog, knowledge, public;

COMMIT;
