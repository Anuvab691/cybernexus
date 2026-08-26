-- Enable the pgvector extension to work with vector embeddings
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- USERS TABLE
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(50) DEFAULT 'INVESTIGATOR',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- COMPLAINTS TABLE
CREATE TABLE complaints (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_number VARCHAR(50) UNIQUE NOT NULL,
    reporter_id UUID REFERENCES users(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(50) DEFAULT 'NEW',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- COMPLAINT ANALYSIS TABLE (1-to-1 with complaints)
CREATE TABLE complaint_analysis (
    complaint_id UUID PRIMARY KEY REFERENCES complaints(id) ON DELETE CASCADE,
    category VARCHAR(100),
    confidence DECIMAL(5, 2),
    risk_score INTEGER,
    severity VARCHAR(50),
    summary TEXT,
    reasoning TEXT,
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    -- 1536 dimensions is the standard for OpenAI text-embedding-3-small embeddings
    embedding vector(1536)
);

-- INDICATORS TABLE (Extracted Entities like Phone, IP, URL)
CREATE TABLE indicators (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type VARCHAR(50) NOT NULL, -- e.g., PHONE, URL, IP
    value VARCHAR(255) NOT NULL,
    normalized_value VARCHAR(255),
    first_seen TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_seen TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- COMPLAINT INDICATORS TABLE (Many-to-Many mapping)
CREATE TABLE complaint_indicators (
    complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    indicator_id UUID REFERENCES indicators(id) ON DELETE CASCADE,
    PRIMARY KEY (complaint_id, indicator_id)
);

-- COMPLAINT RELATIONSHIPS TABLE (Linking complaints based on similarity/correlations)
CREATE TABLE complaint_relationships (
    source_complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    target_complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50), -- e.g., 'SEMANTIC_SIMILARITY', 'SHARED_INDICATOR'
    similarity_score DECIMAL(5, 4),
    confidence DECIMAL(5, 2),
    PRIMARY KEY (source_complaint_id, target_complaint_id, relationship_type)
);

-- INVESTIGATIONS TABLE
CREATE TABLE investigations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'OPEN',
    assigned_to UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- INVESTIGATION COMPLAINTS TABLE
CREATE TABLE investigation_complaints (
    investigation_id UUID REFERENCES investigations(id) ON DELETE CASCADE,
    complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    PRIMARY KEY (investigation_id, complaint_id)
);

-- CAMPAIGNS TABLE (Larger threat clusters)
CREATE TABLE campaigns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    risk_score INTEGER,
    complaint_count INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'ACTIVE',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- CAMPAIGN COMPLAINTS TABLE
CREATE TABLE campaign_complaints (
    campaign_id UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    complaint_id UUID REFERENCES complaints(id) ON DELETE CASCADE,
    PRIMARY KEY (campaign_id, complaint_id)
);

-----------------------------------------
-- INDEXES
-----------------------------------------

-- Complaints indexes
CREATE INDEX idx_complaints_case_number ON complaints(case_number);
CREATE INDEX idx_complaints_status ON complaints(status);
CREATE INDEX idx_complaints_created_at ON complaints(created_at);

-- Indicators indexes for fast lookups
CREATE INDEX idx_indicators_type_value ON indicators(type, value);
CREATE INDEX idx_indicators_normalized_value ON indicators(normalized_value);

-- Similarity Search Index (pgvector ivfflat or hnsw)
-- Using hnsw (Hierarchical Navigable Small World) which is faster for search in pgvector 0.5.0+
CREATE INDEX idx_complaint_analysis_embedding ON complaint_analysis USING hnsw (embedding vector_cosine_ops);

-- Foreign Key Indexes
CREATE INDEX idx_complaint_indicators_indicator_id ON complaint_indicators(indicator_id);
CREATE INDEX idx_investigation_complaints_complaint_id ON investigation_complaints(complaint_id);
CREATE INDEX idx_campaign_complaints_complaint_id ON campaign_complaints(complaint_id);
