import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from parent directory
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"

# ChromaDB Configuration
CHROMA_DB_PATH = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "knowledge_base"

# Document Processing
DATA_FOLDER = Path(__file__).parent / "data"
CHUNK_SIZE = 600
CHUNK_OVERLAP = 60

# Retrieval Settings
TOP_K = 5
RELEVANCE_THRESHOLD = 0.3

# Server Configuration
PORT = int(os.getenv("PORT", 8000))
