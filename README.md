# MyGraph – Personal Knowledge Graph Showcase

A personal knowledge graph system for **Ercan Cicek's** freelancer profile. Demonstrates expertise in knowledge graphs, LLMs, and graph databases by extracting and querying professional information (skills, projects, experience) using Claude and Neo4j.

**Note:** This project is specifically configured for Ercan's profile. The prompts, entity types, and relationships are tailored to this use case.

## Features

- 📝 **Text Extraction** – Extract entities and relationships from freeform text using Claude
- 📄 **File Upload** – Support for PDF, DOCX, and TXT files
- 🔗 **Knowledge Graph** – Build a rich, networked graph of professional information in Neo4j
- 💬 **Q&A System** – Query the graph in natural language using Claude + LangChain
- 🎨 **Interactive Visualization** – Explore the graph with Cytoscape.js

## Tech Stack

**Frontend:**
- React + Vite + TypeScript
- Tailwind CSS + DaisyUI
- Cytoscape.js for graph visualization

**Backend:**
- Python + FastAPI
- Anthropic Claude API (Haiku for general extraction, Sonnet for file analysis)
- LangChain for graph querying
- Neo4j AuraDB for knowledge graph storage

## Getting Started

See [SETUP.md](./SETUP.md) for detailed setup instructions.

Quick start:

```bash
# Backend
cd backend
cp .env-dist .env  # Fill in your API keys
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 3001

# Frontend (in another terminal)
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## How It Works

### 1. Extraction Phase

Write about yourself or upload a file. The system:
- Chunks the text into manageable pieces
- Uses Claude Haiku to extract entities (Person, Skill, Project, etc.)
- Identifies relationships (BEHERRSCHT, HAT_REALISIERT, etc.)
- Stores everything in Neo4j

### 2. Query Phase

Ask questions about the extracted knowledge:
- "Welche Technologien beherrschst du?"
- "Für welche Kunden hast du Projekte gemacht?"
- "Was sind deine Stärken?"

The system:
- Generates a Cypher query from your question using Claude
- Queries the graph
- Synthesizes a conversational answer using Claude

## Entity Types

- **Person** – People mentioned
- **Technologie** – Languages, frameworks, tools
- **Skill** – Professional capabilities
- **Projekt** – Freelance projects completed
- **Kunde** – Clients you've worked for
- **Arbeitgeber** – Previous employers
- **Branche** – Industry sectors
- **Methode** – Working processes and methodologies
- **Bildung** – Degrees and certifications
- **Ort** – Locations
- **Datum** – Dates and time periods
- **Eigenschaft** – Personal/professional traits
- **Sprache** – Languages spoken

## Relationships

The graph tracks relationships like:
- `BEHERRSCHT` – Person masters a technology/skill
- `HAT_REALISIERT` – Freelancer completed a project
- `FUER_KUNDE` – Project was done for a client
- `WAR_ANGESTELLT_BEI` – Employment history
- And many more...

## Architecture

```
mygraph/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Central configuration
│   ├── extract/             # Entity extraction service
│   ├── query/               # Q&A service
│   ├── upload/              # File upload handling
│   ├── db/                  # Neo4j connection
│   └── prompts/             # LLM prompts
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main application
│   │   └── components/      # React components
│   └── vite.config.ts
└── SETUP.md                 # Setup instructions
```

## Development

- Backend runs on `http://localhost:3001`
- Frontend runs on `http://localhost:5173`
- Hot reload enabled for both

## Production Deployment

Before deploying:

1. Update CORS in `backend/main.py` with your production domain
2. Set environment variables on your server (`.env` file)
3. Use a production ASGI server (e.g., Gunicorn, Uvicorn with multiple workers)
4. Enable HTTPS
5. Consider using a reverse proxy (nginx) for the frontend

## Customization

This project is configured for Ercan Cicek. To adapt it for another person:

1. **Update prompts:**
   - `backend/prompts/extract.md` – Change "Ercan Cicek" and context
   - `backend/prompts/qa.md` – Change name, contact, and personality
   - Adjust entity types and relationships for the new domain

2. **Adjust schema:**
   - Modify entity types and relationships in prompts based on your use case

## Notes

- This is a **personal showcase project** demonstrating knowledge graph and LLM integration
- Not a general-purpose framework – customization required for other use cases
- API costs depend on Claude API usage – monitor your Anthropic account
- Neo4j AuraDB has a generous free tier suitable for development
- For production use, consider dedicated hosting and monitoring

## License

Personal project - reference/learning purposes only. Not for commercial reuse without modification.
