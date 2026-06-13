def get_approved_latest_doc_ids(conn, module: str = None, submodule: str = None, allow_historical: bool = False) -> list[str]:
    """
    For each unique (title, submodule) group, returns the doc_id with status='Approved'
    and the latest effective_date. If allow_historical is True, returns all approved doc_ids.
    Optionally filters by module and/or submodule.
    """
    cur = conn.cursor()
    
    if allow_historical:
        # Get all approved documents, historical versions allowed
        query = """
            SELECT doc_id
            FROM dms_document
            WHERE status = 'Approved'
              AND (%s IS NULL OR module = %s)
              AND (%s IS NULL OR submodule = %s)
        """
        cur.execute(query, (module, module, submodule, submodule))
    else:
        # DISTINCT ON (title, submodule) to get the latest version only
        query = """
            SELECT DISTINCT ON (title, submodule) doc_id
            FROM dms_document
            WHERE status = 'Approved'
              AND (%s IS NULL OR module = %s)
              AND (%s IS NULL OR submodule = %s)
            ORDER BY title, submodule, effective_date DESC;
        """
        cur.execute(query, (module, module, submodule, submodule))
        
    rows = cur.fetchall()
    cur.close()
    return [row[0] for row in rows]

def is_evidence_sufficient(chunks: list[dict], threshold: float = 0.45) -> bool:
    """
    Returns False if top chunk cosine distance > threshold (meaning similarity is low).
    Assumes chunks are sorted by distance ascending (best match first).
    """
    if not chunks:
        return False
    
    # Check if the closest chunk is within the similarity threshold
    return chunks[0]["distance"] <= threshold
