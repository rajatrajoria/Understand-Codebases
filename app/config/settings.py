import os
from dotenv import load_dotenv

load_dotenv()

# Store CODEBASE_PATH internally
_current_codebase_path = "C://Users/Rajat Rajoria/Desktop/My Projects/Codebase Understanding Agent"

def get_codebase_path():
    return _current_codebase_path

def set_codebase_path(path: str):
    global _current_codebase_path
    _current_codebase_path = path

# Vector DB storage path
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "data/vector_store")

# OpenAI API Key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Chunk size for embeddings (in tokens)
MAX_TOKENS = 500
