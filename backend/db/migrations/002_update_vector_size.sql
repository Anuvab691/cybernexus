-- Drop the existing index
DROP INDEX IF EXISTS idx_complaint_analysis_embedding;

-- Alter the column type to 768 dimensions for Gemini text-embedding-004
ALTER TABLE complaint_analysis 
ALTER COLUMN embedding TYPE vector(768);

-- Recreate the index
CREATE INDEX idx_complaint_analysis_embedding ON complaint_analysis USING hnsw (embedding vector_cosine_ops);
