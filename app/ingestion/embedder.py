# from openai import OpenAI
# from app.config.settings import OPENAI_API_KEY

# client = OpenAI(api_key=OPENAI_API_KEY)

# def embed_texts(texts):
#     """
#     Embeds a list of texts into vector representations.
#     """
#     resp = client.embeddings.create(
#         model="text-embedding-3-small",
#         input=texts
#     )
#     return [d.embedding for d in resp.data]


from sentence_transformers import SentenceTransformer
import numpy as np

# Load HuggingFace model (downloads automatically on first run)
_model = SentenceTransformer("all-MiniLM-L6-v2")  
# Later switch to "all-mpnet-base-v2" for higher accuracy

def get_embedding(text: str) -> list[float]:
    """
    Generates embeddings for a given text using HuggingFace model.
    """
    embedding = _model.encode(text, convert_to_numpy=True)
    return embedding.tolist()

def get_batch_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generates embeddings for a batch of texts.
    """
    embeddings = _model.encode(texts, convert_to_numpy=True)
    return embeddings.tolist()

