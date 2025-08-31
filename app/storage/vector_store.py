import chromadb
from chromadb.config import Settings
from app.config.settings import VECTOR_DB_PATH

def get_vector_store():
    """
    Returns a persistent Chroma vector store.
    """
    return chromadb.PersistentClient(path=VECTOR_DB_PATH)
