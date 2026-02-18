# Setup Guide

**Note:** This project is specifically configured for Ercan Cicek's freelancer profile. The system extracts and queries information tailored to his professional background. If you want to adapt this for yourself, see the customization section in [README.md](./README.md).

## Prerequisites

- Node.js 20.19+ or 22.12+
- Python 3.9+
- Neo4j AuraDB account (free tier available)
- Anthropic API key

## Backend Setup

### 1. Create Environment File

Copy `.env-dist` to `.env` and fill in your credentials:

```bash
cd backend
cp .env-dist .env
```

Edit `backend/.env`:

```env
ANTHROPIC_API_KEY=sk-ant-...
NEO4J_URI=neo4j+s://...databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
```

### 2. Install Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt  # Installs FastAPI, neo4j, langchain, Claude, etc.
```

### 3. Start Backend

```bash
uvicorn main:app --reload --port 3001
```

Backend will be available at `http://localhost:3001`

## Frontend Setup

### 1. Create Environment File

Copy `.env.example` to `.env.local`:

```bash
cd frontend
cp .env.example .env.local
```

(Optional: Customize `VITE_API_URL` if backend is on a different URL)

### 2. Install Dependencies

```bash
cd frontend
npm install
```

### 3. Start Frontend

```bash
npm run dev
```

Frontend will be available at `http://localhost:5173`

## Development

- Backend API: `http://localhost:3001`
- Frontend App: `http://localhost:5173`
- Neo4j Browser: (your AuraDB dashboard)

## API Endpoints

- `GET /health` – Health check
- `POST /extract` – Extract entities from text
- `POST /upload` – Extract entities from file (PDF, DOCX, TXT)
- `POST /query` – Query the knowledge graph

## Building for Production

### Frontend

```bash
cd frontend
npm run build
```

Output: `frontend/dist/`

### Backend

For production, update your `.env` file with:

```env
# Production CORS origins (comma-separated)
CORS_ORIGINS=https://yourdomain.com

# Disable verbose logging in production
LANGCHAIN_VERBOSE=false

# Keep dangerous requests enabled for functionality, but monitor logs
ALLOW_DANGEROUS_CYPHER=true
```

Then deploy using:

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 3001
```

For high-traffic production, use Gunicorn:

```bash
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

## Environment Variables

### Backend (`.env`)

| Variable | Required | Default | Example |
|----------|----------|---------|---------|
| `ANTHROPIC_API_KEY` | Yes | – | `sk-ant-...` |
| `NEO4J_URI` | Yes | – | `neo4j+s://xxx.databases.neo4j.io` |
| `NEO4J_USER` | Yes | – | `neo4j` |
| `NEO4J_PASSWORD` | Yes | – | Your password |
| `CORS_ORIGINS` | No | `http://localhost:5173` | `https://yourdomain.com` |
| `LANGCHAIN_VERBOSE` | No | `false` | `true` (for debugging) |
| `ALLOW_DANGEROUS_CYPHER` | No | `true` | Keep as `true` for functionality |

### Frontend (`.env.local`)

| Variable | Required | Default | Example |
|----------|----------|---------|---------|
| `VITE_API_URL` | No | `http://localhost:3001` | `https://api.example.com` |

## Troubleshooting

**Backend won't start:**
- Ensure all `.env` variables are set
- Check Neo4j database is online
- Verify API key is valid

**Frontend can't reach backend:**
- Check if backend is running on port 3001
- Update `VITE_API_URL` in `frontend/.env.local` if needed
- Verify CORS settings in `backend/main.py`

**No entities extracted:**
- Try writing more detailed text about yourself
- Check Anthropic API key has sufficient credits
