-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Enable uuid-ossp for UUID generation if needed, though Postgres 13+ has gen_random_uuid() built-in
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table for document metadata and raw content
CREATE TABLE IF NOT EXISTS dms_document (
    doc_id TEXT PRIMARY KEY,
    org_id UUID DEFAULT '00000000-0000-0000-0000-000000000000'::uuid,
    site_id UUID DEFAULT '00000000-0000-0000-0000-000000000000'::uuid,
    title TEXT NOT NULL,
    module TEXT NOT NULL,         -- Production / Quality / Inventory
    submodule TEXT NOT NULL,      -- MBR / BMR / SOP / Deviation / CAPA / GRN / StockMove
    doc_type TEXT,
    version TEXT NOT NULL,        -- v1, v2, v3
    status TEXT NOT NULL,         -- Draft / Approved / Obsolete
    effective_date DATE,
    content TEXT,                 -- full raw text of the document
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Table for document chunks
CREATE TABLE IF NOT EXISTS dms_chunk (
    chunk_id TEXT PRIMARY KEY,    -- format: {doc_id}#c{n}
    doc_id TEXT REFERENCES dms_document(doc_id) ON DELETE CASCADE,
    org_id UUID DEFAULT '00000000-0000-0000-0000-000000000000'::uuid,
    page_no INT,
    section TEXT,
    text TEXT NOT NULL,
    embedding vector(768),        -- MedEmbed-base output dim is 768
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create HNSW index for cosine distance similarity searches
CREATE INDEX IF NOT EXISTS dms_chunk_embedding_hnsw_idx ON dms_chunk USING hnsw (embedding vector_cosine_ops);

-- Table for Q&A audit logs
CREATE TABLE IF NOT EXISTS query_log (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query TEXT NOT NULL,
    filters JSONB,
    retrieved_doc_ids TEXT[],
    answer TEXT,
    citations JSONB,
    refusal BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
