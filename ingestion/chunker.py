def chunk_text(content: str, doc_id: str, chunk_size: int = 300, overlap: int = 50) -> list[dict]:
    """
    Splits text content into chunks of chunk_size words with a given overlap.
    Returns a list of chunk dictionaries.
    """
    words = content.split()
    if not words:
        return []

    chunks = []
    i = 0
    chunk_idx = 1

    while i < len(words):
        # Slice the words array
        chunk_words = words[i:i + chunk_size]
        text = " ".join(chunk_words)
        
        # Determine the section title (first 5 words of the chunk, or fewer if short)
        section = " ".join(chunk_words[:5])
        if len(chunk_words) > 5:
            section += "..."

        chunk_id = f"{doc_id}#c{chunk_idx}"
        
        chunks.append({
            "chunk_id": chunk_id,
            "doc_id": doc_id,
            "page_no": chunk_idx,
            "section": section,
            "text": text
        })
        
        # Increment index by step size (chunk_size - overlap)
        i += (chunk_size - overlap)
        chunk_idx += 1
        
        # If we have reached the end of the text, stop
        if i >= len(words) - overlap and len(chunk_words) < chunk_size:
            break

    return chunks
