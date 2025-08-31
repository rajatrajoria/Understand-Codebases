import os
from scripts.ingest_codebase import ingest_codebase
from app.llm.generation import generate_answer
from app.storage.vector_store import get_vector_store
from app.ingestion.file_reader import list_code_files
from app.config import settings

COLLECTION_NAME = "codebase"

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
    CODEBASE_PATH = settings.get_codebase_path()
    print(f"Using CODEBASE_PATH: {CODEBASE_PATH}")
    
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


def run_pipeline():
    """
    Main pipeline: ingest if needed, then run interactive CLI for Q&A.
    """
    if should_ingest_codebase():
        ingest_codebase()

    print("\nCodebase Assistant Ready! Type your questions below. Type 'exit' to quit.\n")
    while True:
        question = input("Your question: ").strip()
        if question.lower() in {"exit", "quit"}:
            print("Exiting. Goodbye!")
            break
        if not question:
            continue
        try:
            answer = generate_answer(question, top_k=5)
            print(f"\nAnswer:\n{answer}\n")
        except Exception as e:
            print(f"Error during generation: {e}\n")


if __name__ == "__main__":
    run_pipeline()
