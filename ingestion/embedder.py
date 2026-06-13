from sentence_transformers import SentenceTransformer

# Lazy loading of model to avoid overhead if only importing
_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("abhinand/MedEmbed-base-v0.1")
    return _model

def embed_chunks(chunks: list[dict]) -> list[dict]:
    """
    Computes embeddings for a list of chunks in place.
    """
    if not chunks:
        return []
    
    texts = [c["text"] for c in chunks]
    model = get_model()
    embeddings = model.encode(texts, batch_size=16, show_progress_bar=False)
    
    for i, chunk in enumerate(chunks):
        chunk["embedding"] = embeddings[i].tolist()
        
    return chunks

def embed_query(query: str) -> list[float]:
    """
    Computes embedding for a single query string.
    """
    model = get_model()
    embedding = model.encode(query, show_progress_bar=False)
    return embedding.tolist()
