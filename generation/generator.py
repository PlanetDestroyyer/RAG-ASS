import os
import re
import urllib.request
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://192.168.1.13:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

def generate_answer(query: str, chunks: list[dict]) -> dict:
    """
    Formulates a prompt with chunks as context and queries Ollama.
    Extracts the answer, citations, and checks for refusal.
    """
    # Format chunks context
    context_parts = []
    for c in chunks:
        context_parts.append(
            f"--- START CHUNK [{c['chunk_id']}] FROM DOCUMENT [{c['doc_id']}] ---\n"
            f"Section: {c.get('section', 'N/A')}\n"
            f"Content: {c['text']}\n"
            f"--- END CHUNK ---"
        )
    context = "\n\n".join(context_parts)
    
    system_prompt = """You are a strict Pharma DMS assistant. You answer queries using ONLY the text chunks provided in the user message.

INSTRUCTIONS:
1. Base your answer strictly on the provided Chunks. Do not use outside knowledge or extrapolate.
2. For every claim or detail in your answer, you MUST cite the chunk_id from which it was extracted (format: [CHUNK_ID]). You must use the EXACT chunk_id from the START CHUNK [chunk_id] header. Do not format it as anything else, and do not make up chunk suffixes (e.g., do not write #c2 if the header says #c1). Example: "The impeller speed should be 150 RPM [MBR-PRD-001#c1]".
3. If the provided chunks do not contain the answer, or if the information is insufficient to answer the query fully, you MUST reply with exactly: "Insufficient evidence in approved documents." and nothing else. Do not attempt to guess.
4. Keep the response factual, concise, and professional."""

    user_content = f"Chunks:\n{context}\n\nQuestion: {query}"

    try:
        url = f"{OLLAMA_HOST.rstrip('/')}/api/chat"
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            "stream": False,
            "options": {
                "temperature": 0.0
            }
        }
        
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        
        with urllib.request.urlopen(req, timeout=45) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            answer_text = res_data["message"]["content"].strip()
        
        # Check for refusal keywords
        refused = "insufficient evidence" in answer_text.lower() or answer_text == "Insufficient evidence in approved documents."
        
        # Extract cited chunk ids using regex
        # Format: e.g., MBR-PRD-001#c1
        # Match word characters or hyphens, hash, followed by 'c' and digits
        citations_found = re.findall(r"([A-Za-z0-9\-]+\#c\d+)", answer_text)
        
        # Keep unique citations and preserve order
        seen = set()
        cited_chunk_ids = []
        citation_mapping = {}
        seen_final_ids = set()
        
        for c in citations_found:
            if c not in seen:
                seen.add(c)
                # Verify that the extracted chunk ID is actually in our retrieved chunks
                if any(rc["chunk_id"] == c for rc in chunks):
                    if c not in seen_final_ids:
                        seen_final_ids.add(c)
                        cited_chunk_ids.append(c)
                    citation_mapping[c] = c
                else:
                    # Fallback mapping: if doc_id matches but chunk suffix differs,
                    # map to the retrieved chunk of that document
                    doc_id_match = re.match(r"^([A-Za-z0-9\-]+)\#c\d+$", c)
                    if doc_id_match:
                        doc_id = doc_id_match.group(1)
                        matched_rc = next((rc for rc in chunks if rc["doc_id"] == doc_id), None)
                        if matched_rc:
                            correct_id = matched_rc["chunk_id"]
                            if correct_id not in seen_final_ids:
                                seen_final_ids.add(correct_id)
                                cited_chunk_ids.append(correct_id)
                            citation_mapping[c] = correct_id
                            
        # Correct and format all citations in the generated answer text.
        # This replaces both bracketed and unbracketed citations with bracketed, corrected chunk IDs.
        def replace_citation(match):
            citation_id = match.group(1)
            corrected = citation_mapping.get(citation_id, citation_id)
            return f"[{corrected}]"
            
        answer_text = re.sub(r"\[?([A-Za-z0-9\-]+\#c\d+)\]?", replace_citation, answer_text)
                    
        return {
            "answer": answer_text,
            "cited_chunk_ids": cited_chunk_ids,
            "refused": refused
        }
        
    except Exception as e:
        return {
            "answer": f"Error calling Ollama API: {str(e)}",
            "cited_chunk_ids": [],
            "refused": True
        }

