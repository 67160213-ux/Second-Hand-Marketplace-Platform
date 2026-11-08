-- PostgreSQL Initialization Script for 2HandToYou
-- Enables required extensions for UUID generation and full-text trigram indexing

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE handtoyou TO postgres;

