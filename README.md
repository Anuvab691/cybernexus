# CyberNexus: AI-Powered SOC & Threat Intelligence Platform

CyberNexus is an end-to-end hackathon project that uses **Google Gemini**, **Supabase pgvector**, and **React Flow** to instantly ingest, categorize, and correlate cybercrime complaints into massive threat campaigns.

## Architecture

1. **Frontend (Next.js 14, Tailwind, shadcn/ui)**
   - Dashboard telemetry.
   - Natural language complaint submission form.
   - Network graph visualization of cybercrime campaigns (`React Flow`).
2. **Backend (FastAPI, Python)**
   - Extracts structured Indicators of Compromise (IOCs) using **Gemini 3.6 Flash**.
   - Applies deterministic Risk Scoring based on financial loss, account takeover severity, and repeated indicators.
   - Runs a graph clustering algorithm to detect Campaigns.
3. **Database (Supabase PostgreSQL)**
   - Stores schema and metadata using SQLAlchemy.
   - Leverages `pgvector` for semantic similarity mapping.

## Deployment Guide

### Database (Supabase)
The database is already hosted on Supabase! 
To deploy from scratch, run the SQL migrations in `backend/db/migrations` inside your Supabase SQL editor.
*Note: Make sure to remove `?pgbouncer=true` from the Supabase connection string when using SQLAlchemy.*

### Backend (FastAPI)
The backend is Dockerized and ready to be deployed to **Google Cloud Run**, **Render**, or **Railway**.

**Environment Variables Required:**
- `DATABASE_URL`: PostgreSQL connection string (direct connection).
- `GEMINI_API_KEY`: Google Gemini API Key.

**Docker Build & Run:**
```bash
cd backend
docker build -t cybernexus-api .
docker run -p 8000:8000 --env-file .env cybernexus-api
```

### Frontend (Next.js)
The frontend is optimized for **Vercel** deployment.

**Environment Variables Required:**
- `NEXT_PUBLIC_API_URL`: The URL of your deployed backend (e.g., `https://cybernexus-api.onrender.com`).

**Deployment Steps:**
1. Push this repository to GitHub.
2. Import the `frontend/` folder as the Root Directory in Vercel.
3. Add the `NEXT_PUBLIC_API_URL` environment variable.
4. Click Deploy.
