-- Read-only access for analysts. Safe to re-run.
-- Run as the database owner: psql -d freshcart -f sql/roles.sql

-- start clean
DROP ROLE IF EXISTS priya;
DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'readonly') THEN
        DROP OWNED BY readonly;  -- removes its grants
    END IF;
END $$;
DROP ROLE IF EXISTS readonly;

-- 1. A group role that holds the permissions. It can't log in.
CREATE ROLE readonly NOLOGIN;
GRANT CONNECT ON DATABASE freshcart TO readonly;
GRANT USAGE ON SCHEMA analytics TO readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO readonly;  -- includes views
ALTER DEFAULT PRIVILEGES IN SCHEMA analytics GRANT SELECT ON TABLES TO readonly;

-- 2. A person who logs in and inherits the group's permissions.
--    On a real server, also set a password: \password priya
CREATE ROLE priya LOGIN IN ROLE readonly;
