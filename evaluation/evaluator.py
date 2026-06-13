import os
import sys
import json
import psycopg2
from dotenv import load_dotenv

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from retrieval.retriever import retrieve
from governance.rules import is_evidence_sufficient
from generation.generator import generate_answer
from api.main import find_closest_docs
from ingestion.embedder import embed_query

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def evaluate():
    if not DATABASE_URL:
        print("DATABASE_URL not set in .env")
        sys.exit(1)
        
    conn = psycopg2.connect(DATABASE_URL)
    
    questions_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "questions.json"
    )
    
    with open(questions_path, "r") as f:
        questions = json.load(f)
        
    print(f"Loaded {len(questions)} evaluation questions.")
    
    results = []
    
    # Accumulators for metrics
    total_aa = 0.0
    total_hr = 0.0
    total_r5 = 0.0
    total_cp = 0.0
    
    print("\nStarting evaluation of Q&A pairs...\n")
    print(f"{'ID':<6} | {'Module/Sub':<18} | {'Refused':<7} | {'AA Score':<8} | {'Recall@5':<8} | {'CP Score':<8} | {'HR Score':<8}")
    print("-" * 80)
    
    for q in questions:
        q_id = q["id"]
        query = q["question"]
        module = q["module"]
        submodule = q["submodule"]
        gold_doc_id = q["gold_doc_id"]
        expected_keywords = q["expected_answer_keywords"]
        should_refuse = q["should_refuse"]
        allow_historical = q.get("allow_historical", False)
        
        # 1. Retrieve
        chunks = retrieve(
            conn=conn,
            query=query,
            module=module,
            submodule=submodule,
            top_k=5,
            allow_historical=allow_historical
        )
        
        # Check if database retrieved anything and if similarity is sufficient
        sufficient = is_evidence_sufficient(chunks)
        
        actual_refused = False
        answer = ""
        cited_chunk_ids = []
        
        if not sufficient:
            actual_refused = True
            query_vector = embed_query(query)
            closest_docs = find_closest_docs(conn, query_vector, limit=3)
            suggestions = [d["doc_id"] for d in closest_docs]
            answer = "Insufficient evidence in approved documents."
        else:
            # 2. Generate
            gen_res = generate_answer(query, chunks)
            answer = gen_res["answer"]
            cited_chunk_ids = gen_res["cited_chunk_ids"]
            actual_refused = gen_res["refused"]
            
        # --- Metrics Calculation ---
        
        # A. Answer Accuracy (AA)
        # Rubric: 1.0 if correct behavior, 0.5 if partially correct, 0.0 if wrong.
        aa = 0.0
        if should_refuse:
            # Correct behavior is to refuse
            if actual_refused:
                aa = 1.0
            else:
                aa = 0.0
        else:
            # Correct behavior is to answer using key facts
            if actual_refused:
                aa = 0.0
            else:
                # Count how many expected keywords are in the answer
                matched = 0
                for kw in expected_keywords:
                    if kw.lower() in answer.lower():
                        matched += 1
                if matched == len(expected_keywords):
                    aa = 1.0
                elif matched > 0:
                    aa = 0.5
                else:
                    aa = 0.0
                    
        # B. Recall@5 (R@5)
        # Did the gold document appear in the top-5 retrieved chunks?
        r5 = 0.0
        retrieved_doc_ids = [c["doc_id"] for c in chunks]
        if gold_doc_id in retrieved_doc_ids:
            r5 = 1.0
        elif should_refuse and not sufficient:
            # If we correctly refused because retrieval yielded no approved/latest docs,
            # let's see if the suggestion fallback search retrieved the gold document.
            query_vector = embed_query(query)
            closest_docs = find_closest_docs(conn, query_vector, limit=5)
            suggested_ids = [d["doc_id"] for d in closest_docs]
            if gold_doc_id in suggested_ids:
                r5 = 1.0
                
        # C. Citation Precision (CP)
        # Check if the cited chunks actually support the answer and contain keywords.
        cp = 0.0
        if should_refuse:
            if actual_refused:
                cp = 1.0
            else:
                cp = 0.0
        else:
            if actual_refused:
                cp = 0.0
            elif not cited_chunk_ids:
                cp = 0.0
            else:
                # Verify if any cited chunk text contains expected keywords
                cited_chunks = [c for c in chunks if c["chunk_id"] in cited_chunk_ids]
                keyword_matches = 0
                for kw in expected_keywords:
                    for cc in cited_chunks:
                        if kw.lower() in cc["text"].lower():
                            keyword_matches += 1
                            break
                if len(expected_keywords) > 0:
                    cp = keyword_matches / len(expected_keywords)
                else:
                    cp = 1.0
                    
        # D. Hallucination Rate (HR)
        # Rubric: 1.0 if there is a claim not supported by cited chunks, 0.0 otherwise.
        hr = 0.0
        if not should_refuse and not actual_refused:
            # If the model didn't cite any chunks but gave an answer, it is a hallucination
            if not cited_chunk_ids:
                hr = 1.0
            else:
                # Check if numbers/keywords mentioned in the answer exist in the cited chunks
                # Extract all sequences of digits (years, percentages, limits) from answer
                numbers_in_answer = re.findall(r"\b\d+(?:\.\d+)?\b", answer)
                cited_texts = " ".join([c["text"] for c in chunks if c["chunk_id"] in cited_chunk_ids]).lower()
                for num in numbers_in_answer:
                    # Ignore standard formatting numbers like chunk ids or common short digits
                    if num not in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]:
                        if num not in cited_texts:
                            hr = 1.0
                            break
                            
        # Accumulate
        total_aa += aa
        total_hr += hr
        total_r5 += r5
        total_cp += cp
        
        # Log result
        print(f"{q_id:<6} | {module[:10]+'/'+submodule[:7]:<18} | {str(actual_refused):<7} | {aa:<8.2f} | {r5:<8.2f} | {cp:<8.2f} | {hr:<8.2f}")
        
        results.append({
            "id": q_id,
            "question": query,
            "gold_doc_id": gold_doc_id,
            "answer": answer,
            "refused": actual_refused,
            "metrics": {
                "answer_accuracy": aa,
                "recall_at_5": r5,
                "citation_precision": cp,
                "hallucination_rate": hr
            }
        })
        
    num_qs = len(questions)
    final_aa = (total_aa / num_qs) * 100
    final_hr = (total_hr / num_qs) * 100
    final_r5 = (total_r5 / num_qs) * 100
    final_cp = (total_cp / num_qs) * 100
    
    print("-" * 80)
    print("\n--- FINAL EVALUATION METRICS ---")
    print(f"1. Answer Accuracy (AA):       {final_aa:.2f}%")
    print(f"2. Hallucination Rate (HR):     {final_hr:.2f}%")
    print(f"3. Retrieval Recall@5 (R@5):    {final_r5:.2f}%")
    print(f"4. Citation Precision (CP):     {final_cp:.2f}%")
    print("--------------------------------\n")
    
    # Save evaluation results to file
    out_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "evaluation_results.json"
    )
    with open(out_path, "w") as f:
        json.dump({
            "metrics": {
                "answer_accuracy": final_aa,
                "hallucination_rate": final_hr,
                "recall_at_5": final_r5,
                "citation_precision": final_cp
            },
            "detailed_results": results
        }, f, indent=2)
        
    conn.close()

if __name__ == "__main__":
    import re
    evaluate()
