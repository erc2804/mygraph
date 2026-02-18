"""Central configuration for mygraph backend."""

import os

# Model IDs
EXTRACT_MODEL = "claude-haiku-4-5-20251001"
EXTRACT_MODEL_LARGE = "claude-sonnet-4-20250514"
QUERY_MODEL = "claude-haiku-4-5-20251001"

# Token limits
MAX_TOKENS_EXTRACT = 8192
MAX_TOKENS_LARGE = 16000

# Text chunking
CHUNK_SIZE = 2000

# CORS configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

# LangChain settings
LANGCHAIN_VERBOSE = os.getenv("LANGCHAIN_VERBOSE", "false").lower() == "true"
ALLOW_DANGEROUS_CYPHER = os.getenv("ALLOW_DANGEROUS_CYPHER", "true").lower() == "true"
