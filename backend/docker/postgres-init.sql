-- Automatically run once when the PostgreSQL container initializes a fresh volume
CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
