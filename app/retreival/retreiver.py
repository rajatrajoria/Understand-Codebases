from typing import List, Dict, Any
from app.storage.vector_store import get_vector_store
from app.ingestion.embedder import get_batch_embeddings

COLLECTION_NAME = "codebase" 

def _get_collection():
    """
    Return the Chroma collection. If it does not exist, create one.
    Tip: for best results with SentenceTransformers, cosine space works well.
    If you already created the collection without 'cosine', keep using it for now.
    """
    client = get_vector_store()  # PersistentClient
    try:
        return client.get_collection(COLLECTION_NAME)
    except Exception:
        # Fallback. Creates with cosine space if missing.
        return client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )

def embed_query(question: str) -> List[float]:
    return get_batch_embeddings([question])[0]

def search(question: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Returns a list of search hits. Each hit has:
      - id
      - score (similarity if cosine, else negative distance)
      - document (the chunk text)
      - metadata (e.g., source file)
    """
    collection = _get_collection()
    q_vec = embed_query(question)

    res = collection.query(
        query_embeddings=[q_vec],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    hits = []
    ids = res.get("ids", [[]])[0]
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0]

    for i in range(len(ids)):
        dist = dists[i] if i < len(dists) else None
        # If the collection uses cosine space, distance ≈ 1 - cosine_similarity.
        # Convert to a friendlier score: higher is better.
        # If not cosine, just invert so smaller distance → higher score.
        if dist is None:
            score = None
        else:
            score = 1 - dist if "hnsw:space" in str(collection.metadata) and "cosine" in str(collection.metadata) else -dist

        hits.append({
            "id": ids[i],
            "score": score,
            "document": docs[i],
            "metadata": metas[i],
        })
    return hits

def build_augmented_query(question: str, top_k: int = 5) -> Dict[str, Any]:
    """
    Builds an augmented query by retrieving top-k chunks
    and combining them with the original question.

    Returns:
        {
            "augmented_query": str,
            "context_chunks": List[Dict[str, Any]]
        }
    """
    # Step 1: Retrieve relevant chunks
    hits = search(question, top_k=top_k)
    # print(f"Retrieved {len(hits)} context chunks.")

    # Step 2: Extract the documents
    context_texts = [
    f"From file {hit['metadata'].get('source', 'unknown')}:\n{hit['document']}"
    for hit in hits if hit.get("document")
]
    # Step 3: Join them into a context block
    context_block = "\n\n".join(context_texts)
    # print("Context Block:\n", context_block)

    # Step 4: Build final augmented query
    prompt_text = (
        "You are an AI assistant that answers questions based on the provided code context.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n\n"
        "Answer as accurately as possible using only the context above. "
        "If the answer cannot be found, say 'I don’t know based on the provided context'."
    )
    # print("Augmented Query Prompt:\n", prompt_text)

    return {
        "augmented_query": prompt_text,
        "context_chunks": hits
    }
