
BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'querymind_reader'
    ) THEN
        CREATE ROLE querymind_reader WITH LOGIN;
    END IF;
END
$$;

ALTER ROLE querymind_reader WITH
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS;

GRANT CONNECT ON DATABASE querymind
TO querymind_reader;

GRANT USAGE ON SCHEMA retail
TO querymind_reader;

GRANT SELECT ON ALL TABLES IN SCHEMA retail
TO querymind_reader;

ALTER ROLE querymind_reader
SET default_transaction_read_only = on;

ALTER ROLE querymind_reader
SET statement_timeout = '5s';

ALTER ROLE querymind_reader
SET lock_timeout = '2s';

ALTER ROLE querymind_reader
SET idle_in_transaction_session_timeout = '10s';

ALTER ROLE querymind_reader
SET search_path = pg_catalog, retail;

REVOKE TEMPORARY ON DATABASE querymind
FROM PUBLIC;

REVOKE CREATE ON SCHEMA public
FROM PUBLIC;

COMMIT;
