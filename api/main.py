import os
import sys
import json
import psycopg2
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from retrieval.retriever import retrieve
from governance.rules import is_evidence_sufficient
from generation.generator import generate_answer as llm_generate_answer
from pgvector.psycopg2 import register_vector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(
    title="Pharma DMS RAG Assistant",
    description="L2 simulated Pharma Document Q&A system with governance rules.",
    version="1.0.0"
)

@app.get("/", response_class=HTMLResponse)
def read_root():
    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
    with open(index_path, "r") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

# Request schema
class QueryRequest(BaseModel):
    query: str
    module: Optional[str] = None
    submodule: Optional[str] = None
    allow_historical: bool = False

# Response schema
class Citation(BaseModel):
    chunk_id: str
    doc_id: str
    snippet: str

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    filters_applied: Dict[str, Any]
    refused: bool

# Dependency to get db connection
def get_db():
    if not DATABASE_URL:
        raise HTTPException(status_code=500, detail="DATABASE_URL not configured in server .env")
    conn = psycopg2.connect(DATABASE_URL)
    try:
        register_vector(conn)
        yield conn
    finally:
        conn.close()

def find_closest_docs(conn, query_vector: List[float], limit: int = 3) -> List[Dict[str, str]]:
    """
    Finds the top N closest documents in the database based on query embedding,
    ignoring status and version filters (used for refusal suggestions).
    """
    cur = conn.cursor()
    # Find minimum distance to any chunk of a document
    sql = """
        SELECT doc_id, title, MIN(distance) AS min_dist
        FROM (
            SELECT c.doc_id, d.title, c.embedding <=> %s::vector AS distance
            FROM dms_chunk c
            JOIN dms_document d ON c.doc_id = d.doc_id
        ) sub
        GROUP BY doc_id, title
        ORDER BY min_dist ASC
        LIMIT %s;
    """
    cur.execute(sql, (query_vector, limit))
    rows = cur.fetchall()
    cur.close()
    
    return [{"doc_id": r[0], "title": r[1]} for r in rows]

@app.post("/query", response_model=QueryResponse)
def query_endpoint(request: QueryRequest, conn=Depends(get_db)):
    query = request.query
    module = request.module
    submodule = request.submodule
    allow_historical = request.allow_historical
    
    # 1. Run retrieval with governance constraints
    retrieved_chunks = retrieve(
        conn=conn,
        query=query,
        module=module,
        submodule=submodule,
        top_k=5,
        allow_historical=allow_historical
    )
    
    filters_applied = {
        "status": "Approved",
        "latest": not allow_historical,
        "module": module,
        "submodule": submodule
    }
    
    # We embed the query once to find suggestions if needed
    from ingestion.embedder import embed_query
    query_vector = embed_query(query)
    
    # Check if evidence is sufficient
    sufficient = is_evidence_sufficient(retrieved_chunks)
    
    if not sufficient:
        # Refusal Flow due to database retrieval mismatch/insufficient distance
        refusal_reason = "No approved/latest documents found matching the filter."
        if retrieved_chunks:
            refusal_reason = f"Top chunk distance ({retrieved_chunks[0]['distance']:.4f}) exceeded the threshold of 0.45."
            
        print(f"[API LOG] Refusal triggered. Reason: {refusal_reason}")
        
        closest_docs = find_closest_docs(conn, query_vector, limit=3)
        suggestions_str = ", ".join([f"{d['title']} ({d['doc_id']})" for d in closest_docs])
        
        answer = "Insufficient evidence in approved documents."
        if suggestions_str:
            answer += f" You might want to refer to: {suggestions_str}."
            
        # Log to query_log table
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO query_log (query, filters, retrieved_doc_ids, answer, citations, refusal)
            VALUES (%s, %s, %s, %s, %s, %s);
        """, (
            query,
            json.dumps(filters_applied),
            [c["doc_id"] for c in retrieved_chunks],
            answer,
            json.dumps([]),
            True
        ))
        conn.commit()
        cur.close()
        
        return QueryResponse(
            answer=answer,
            citations=[],
            filters_applied=filters_applied,
            refused=True
        )
        
    # 2. Call Gemini API generator
    gen_result = llm_generate_answer(query, retrieved_chunks)
    
    # Check if the generator decided it was insufficient
    if gen_result["refused"]:
        print(f"[API LOG] Refusal triggered. Reason: LLM determined the context did not contain enough evidence to answer the query.")
        
        closest_docs = find_closest_docs(conn, query_vector, limit=3)
        suggestions_str = ", ".join([f"{d['title']} ({d['doc_id']})" for d in closest_docs])
        
        answer = "Insufficient evidence in approved documents."
        if suggestions_str:
            answer += f" You might want to refer to: {suggestions_str}."
            
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO query_log (query, filters, retrieved_doc_ids, answer, citations, refusal)
            VALUES (%s, %s, %s, %s, %s, %s);
        """, (
            query,
            json.dumps(filters_applied),
            [c["doc_id"] for c in retrieved_chunks],
            answer,
            json.dumps([]),
            True
        ))
        conn.commit()
        cur.close()
        
        return QueryResponse(
            answer=answer,
            citations=[],
            filters_applied=filters_applied,
            refused=True
        )
        
    # 3. Format citations from cited chunk IDs
    citations = []
    retrieved_doc_ids = []
    
    for c in retrieved_chunks:
        if c["doc_id"] not in retrieved_doc_ids:
            retrieved_doc_ids.append(c["doc_id"])
            
    for chunk_id in gen_result["cited_chunk_ids"]:
        # Find this chunk in the retrieved chunks
        matched_chunk = next((rc for rc in retrieved_chunks if rc["chunk_id"] == chunk_id), None)
        if matched_chunk:
            citations.append(
                Citation(
                    chunk_id=chunk_id,
                    doc_id=matched_chunk["doc_id"],
                    snippet=matched_chunk["text"]
                )
            )
            
    # 4. Log the query and answer to query_log
    citations_json = [c.model_dump() for c in citations]
    
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO query_log (query, filters, retrieved_doc_ids, answer, citations, refusal)
        VALUES (%s, %s, %s, %s, %s, %s);
    """, (
        query,
        json.dumps(filters_applied),
        retrieved_doc_ids,
        gen_result["answer"],
        json.dumps(citations_json),
        False
    ))
    conn.commit()
    cur.close()
    
    print(f"[API LOG] Query processed successfully. Generated grounded answer with {len(citations)} citations.")
    
    return QueryResponse(
        answer=gen_result["answer"],
        citations=citations,
        filters_applied=filters_applied,
        refused=False
    )
