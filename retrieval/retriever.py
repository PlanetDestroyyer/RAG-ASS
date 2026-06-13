import os
import sys
import psycopg2
from pgvector.psycopg2 import register_vector

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.embedder import embed_query
from governance.rules import get_approved_latest_doc_ids

def retrieve(conn, query: str, module: str = None, submodule: str = None, top_k: int = 5, allow_historical: bool = False) -> list[dict]:
    """
    1. Embed the query.
    2. Get governed doc_ids.
    3. Run similarity search over the governed doc_ids using pgvector cosine distance.
    4. Return the top_k retrieved chunks.
    """
    # 1. Embed query
    query_vector = embed_query(query)
    
    # 2. Get governed doc_ids
    doc_ids = get_approved_latest_doc_ids(conn, module, submodule, allow_historical)
    
    if not doc_ids:
        print(f"[GOVERNANCE LOG] No approved/latest documents found matching filter (module={module}, submodule={submodule})")
        return []
        
    # Query database to print log of chosen document versions
    cur = conn.cursor()
    cur.execute("SELECT doc_id, version, title, status FROM dms_document WHERE doc_id = ANY(%s)", (doc_ids,))
    doc_details = cur.fetchall()
    cur.close()
    
    print(f"[GOVERNANCE LOG] Allowed Document Versions:")
    for d in doc_details:
        print(f"  - {d[0]} (Version: {d[1]} | Title: {d[2]} | Status: {d[3]})")
        
    # 3. Query pgvector
    cur = conn.cursor()
    
    # Make sure vector type is registered on this connection just in case
    try:
        register_vector(conn)
    except Exception:
        # If already registered or not supported, ignore
        pass
        
    sql = """
        SELECT c.chunk_id, c.doc_id, c.text, c.page_no, c.section,
               c.embedding <=> %s::vector AS distance
        FROM dms_chunk c
        WHERE c.doc_id = ANY(%s)
        ORDER BY distance
        LIMIT %s;
    """
    
    cur.execute(sql, (query_vector, doc_ids, top_k))
    rows = cur.fetchall()
    cur.close()
    
    # 4. Format results
    results = []
    for row in rows:
        results.append({
            "chunk_id": row[0],
            "doc_id": row[1],
            "text": row[2],
            "page_no": row[3],
            "section": row[4],
            "distance": float(row[5])
        })
        
    print(f"[RETRIEVAL LOG] Query: '{query}'")
    print(f"[RETRIEVAL LOG] Top-{top_k} Chunks retrieved:")
    for r in results:
        print(f"  - Chunk: {r['chunk_id']} | Cosine Distance: {r['distance']:.4f} | Section: {r['section']}")
        
    return results
