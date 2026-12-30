-- What the metrics API needs in the warehouse (chapter 19). Safe to re-run.
-- Run from the repo root: psql -d freshcart_wh -f sql/wh/api.sql
CREATE SCHEMA IF NOT EXISTS api;

-- The only table the API writes to: problems that people report.
CREATE TABLE IF NOT EXISTS api.issues (
    issue_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id    bigint NOT NULL,
    problem     text NOT NULL,
    reported_by text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- The API's own user: it can read the marts and add issues. Nothing else.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'fc_api') THEN
        CREATE ROLE fc_api LOGIN;  -- on a real server, also: \password fc_api
    END IF;
END $$;
GRANT USAGE ON SCHEMA analytics, api TO fc_api;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO fc_api;
-- dbt drops and rebuilds its tables, so new ones need the permission too.
ALTER DEFAULT PRIVILEGES IN SCHEMA analytics GRANT SELECT ON TABLES TO fc_api;
GRANT SELECT, INSERT ON api.issues TO fc_api;
