-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Table for geographical entities
CREATE TABLE geo_entity (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    parent_id INTEGER REFERENCES geo_entity(id),
    boundary GEOMETRY(Geometry, 4326),
    centroid GEOMETRY(Point, 4326),
    source_json JSONB,
    confidence REAL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index for parent_id for faster lookups
CREATE INDEX idx_geo_entity_parent_id ON geo_entity(parent_id);
-- Spatial index for boundary for faster spatial queries
CREATE INDEX idx_geo_entity_boundary ON geo_entity USING GIST (boundary);
-- Spatial index for centroid for faster spatial queries
CREATE INDEX idx_geo_entity_centroid ON geo_entity USING GIST (centroid);


-- Table for vector documents
CREATE TABLE doc (
    id SERIAL PRIMARY KEY,
    text TEXT,
    embedding VECTOR(768), -- Assuming nomic-embed-text dim, will be configured
    provenance_json JSONB,
    geo_id INTEGER REFERENCES geo_entity(id),
    tags TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index for geo_id for faster lookups
CREATE INDEX idx_doc_geo_id ON doc(geo_id);
-- Index for tags
CREATE INDEX idx_doc_tags ON doc USING GIN (tags);
-- Index for vector embeddings for faster similarity search
CREATE INDEX ON doc USING ivfflat (embedding vector_l2_ops) WITH (lists = 100);

-- Trigger to automatically update the updated_at timestamp
CREATE OR REPLACE FUNCTION trigger_set_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_timestamp
BEFORE UPDATE ON geo_entity
FOR EACH ROW
EXECUTE PROCEDURE trigger_set_timestamp();
