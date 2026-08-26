# CyberNexus Database Documentation

This folder contains the PostgreSQL database schema and migrations for the CyberNexus platform.

## Prerequisites

1. **PostgreSQL Database:** You can use a local PostgreSQL instance or a managed provider like Supabase.
2. **pgvector Extension:** The database must have the `pgvector` extension enabled. Supabase has this installed by default, but it must be enabled per project.

## How to Apply Migrations

### Using Supabase (Recommended for Hackathons)

If you are using Supabase, you have two primary ways to apply this schema:

**Option A: Supabase Dashboard (SQL Editor)**
1. Log in to your Supabase project dashboard.
2. Navigate to the **SQL Editor** on the left-hand sidebar.
3. Create a new query.
4. Copy the entire contents of `migrations/001_initial_schema.sql`.
5. Paste it into the SQL Editor and click **Run**.

**Option B: Supabase CLI**
If you have the Supabase CLI installed locally:
1. Link your local project to Supabase: `supabase link --project-ref <your-project-ref>`
2. Push the migrations: `supabase db push`

### Using local psql (or any other Postgres tool)

If you have a standard local PostgreSQL database:

1. Connect to your database:
   ```bash
   psql -U your_username -d cybernexus_db
   ```
2. Execute the schema file:
   ```bash
   \i migrations/001_initial_schema.sql
   ```

## Schema Highlights

- **Vectors:** The `complaint_analysis` table contains an `embedding` column defined as `vector(1536)`. We use 1536 dimensions, which is standard for models like `text-embedding-3-small`.
- **HNSW Index:** We've included an HNSW (Hierarchical Navigable Small World) index on the embeddings column using `vector_cosine_ops` to enable rapid semantic similarity search.
- **Many-to-Many Relationships:** Robust relationship tables (`complaint_indicators`, `campaign_complaints`, `investigation_complaints`) map complex associations effectively.
