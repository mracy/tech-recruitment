#!/bin/bash
# PostgreSQL initialization script for Odoo
# This script runs when the PostgreSQL container starts for the first time

set -e

# Create additional databases if needed
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Create extensions
    CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
    CREATE EXTENSION IF NOT EXISTS "pg_trgm";
    CREATE EXTENSION IF NOT EXISTS "unaccent";
    CREATE EXTENSION IF NOT EXISTS "btree_gin";
    CREATE EXTENSION IF NOT EXISTS "btree_gist";

    -- Create read-only user for reporting
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'odoo_readonly') THEN
            CREATE ROLE odoo_readonly WITH LOGIN PASSWORD 'readonly123';
        END IF;
    END
    \$\$;

    -- Grant read-only access
    GRANT CONNECT ON DATABASE odoo TO odoo_readonly;
    GRANT USAGE ON SCHEMA public TO odoo_readonly;
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO odoo_readonly;
    ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO odoo_readonly;

    -- Performance settings
    ALTER SYSTEM SET shared_buffers = '256MB';
    ALTER SYSTEM SET effective_cache_size = '1GB';
    ALTER SYSTEM SET maintenance_work_mem = '64MB';
    ALTER SYSTEM SET checkpoint_completion_target = 0.9;
    ALTER SYSTEM SET wal_buffers = '16MB';
    ALTER SYSTEM SET default_statistics_target = 100;
    ALTER SYSTEM SET random_page_cost = 1.1;
    ALTER SYSTEM SET effective_io_concurrency = 200;
    ALTER SYSTEM SET work_mem = '4MB';
    ALTER SYSTEM SET min_wal_size = '1GB';
    ALTER SYSTEM SET max_wal_size = '4GB';

    -- Logging
    ALTER SYSTEM SET log_destination = 'stderr';
    ALTER SYSTEM SET log_statement = 'none';
    ALTER SYSTEM SET log_min_duration_statement = 1000;
    ALTER SYSTEM SET log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d,app=%a,client=%h ';

    SELECT pg_reload_conf();
EOSQL

echo "PostgreSQL initialization completed successfully"