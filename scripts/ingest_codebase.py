from app.config.settings import MAX_TOKENS
from app.ingestion.file_reader import read_code_files
from app.ingestion.embedder import get_batch_embeddings
from app.utils.token_utils import chunk_text
from app.storage.vector_store import get_vector_store
from app.ingestion.file_reader import list_code_files
from app.config import settings


COLLECTION_NAME = "codebase"
CODEBASE_PATH = settings.get_codebase_path()

def get_existing_files_in_db() -> set:
    """
    Returns a set of all file paths already ingested in the 'codebase' collection.
    """
    db = get_vector_store()
    try:
        collection = db.get_collection("codebase")
    except Exception:
        return set()  # collection doesn't exist yet

    # Get all documents' metadata
    all_metas = collection.get(include=["metadatas"])["metadatas"]
    file_set = set()
    for doc_metas in all_metas:
        file_set.add(doc_metas.get("source"))
    
    return file_set



def reset_collection():
    """
    Deletes the existing collection to start fresh.
    """
    db = get_vector_store()
    try:
        db.delete_collection(COLLECTION_NAME)
        print("Existing collection deleted.")
    except Exception:
        pass


def should_ingest_codebase() -> bool:
    """
    Checks if there are any new files that need ingestion.
    If the codebase has changed, resets the collection.
    """
    existing_files = get_existing_files_in_db()
    # print("Existing Files: ", existing_files)
    local_files = set(list_code_files(CODEBASE_PATH))
    # print("Local Files: ", local_files)

    if existing_files != local_files:
        print("Codebase has changed. Resetting collection and re-ingesting.")
        reset_collection()
        return True
    else:
        print("All files are already ingested and up-to-date. Skipping ingestion.")
        return False

def ingest_codebase():
    if should_ingest_codebase() == False:
        return
    
    db = get_vector_store()
    collection = db.get_or_create_collection("codebase")

    for file_path, content in read_code_files(CODEBASE_PATH):
        for idx, chunk in enumerate(chunk_text(content, MAX_TOKENS)):
            embedding = get_batch_embeddings([chunk])[0]
            collection.add(
                ids=[f"{file_path}_{idx}"],
                documents=[chunk],
                metadatas=[{"source": file_path}],
                embeddings=[embedding]
            )
            print(f"Embedded: {file_path} (chunk {idx})")

    print("Ingestion complete.")

