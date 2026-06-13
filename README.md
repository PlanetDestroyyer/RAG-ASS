# Pharma DMS RAG Assistant — L2

A custom, robust Retrieval-Augmented Generation (RAG) assistant designed for a simulated pharmaceutical Document Management System (DMS). This system connects natural language questions to structured SOPs, Master Batch Records (MBRs), and Deviation logs while enforcing strict version governance rules and a "no-hallucination" standard.

---

## Architecture Overview

```
                         +-------------------+
                         |    User Query     |
                         +---------+---------+
                                   |
                                   v
                      +------------+------------+
                      |   Embed Query (MedEmbed) |
                      +------------+------------+
                                   |
                                   v
                      +------------+------------+
                      |  Retrieve Gov Doc IDs   | <--- [rules.py] (Approved + Latest)
                      +------------+------------+
                                   |
                                   v
                      +------------+------------+
                      | pgvector Cosine Search  | <--- [retriever.py] (Distance threshold: 0.45)
                      +------------+------------+
                                   |
                                   +------- (Sufficient Match?)
                                  / \
                                 /   \
                             (No)     (Yes)
                             /         \
                            v           v
             +--------------+------+  +---------------------+
             | Fallback: Suggest   |  |   Ollama Generator  | <--- [generator.py]
             | Top 2-3 Closest Docs|  +----------+----------+
             +--------------+------+             |
                            \                    v
                             \        +----------+----------+
                              \------> |    JSON Query Log   | <--- [api/main.py] (Audit-lite)
                                      +---------------------+
```

---

## Key Features

1. **Approved-First Rule**: The retrieval engine only pulls chunks from documents with a status of `Approved`. Draft and Obsolete documents are automatically filtered out.
2. **Latest-First Rule**: Unless the query overrides the behavior (via `allow_historical=true`), only the latest version of a document (based on `effective_date`) is retrieved.
3. **No Hallucination**: If retrieved context is not close enough to the query vector (cosine distance > 0.45), the assistant immediately halts generation, returns a graceful refusal ("Insufficient evidence in approved documents"), and suggests the top 2–3 closest documents (regardless of version/status) that might contain the answer.
4. **Citations & Logging**: All answers return exact chunk-level citations (`chunk_id`, `doc_id`, and `snippet`). Every query, response, citation, and status is logged to an audit-lite table in PostgreSQL.

---

## Project Structure

```
pharma-dms-rag/
├── data/
│   └── seed_documents.json        # 21 simulated Pharma documents (SOPs, MBRs, Deviations)
├── db/
│   └── schema.sql                 # PostgreSQL tables + pgvector HNSW index
├── ingestion/
│   ├── chunker.py                 # Custom word-count text chunker
│   ├── embedder.py                # Wrapper for abhinand/MedEmbed-base-v0.1 embeddings
│   └── ingest.py                  # Ingestion orchestrator: load -> chunk -> embed -> store
├── governance/
│   └── rules.py                   # Strict Approved/Latest filtering and evidence threshold
├── retrieval/
│   └── retriever.py               # pgvector similarity search
├── generation/
│   └── generator.py               # Grounded answer generation using local Ollama API
├── api/
│   └── main.py                    # FastAPI application
├── evaluation/
│   ├── questions.json             # 25 evaluation Q&A pairs (Production, Quality, Inventory)
│   └── evaluator.py               # Metrics compiler (AA, HR, R@5, CP)
├── tests/
│   └── test_governance.py         # Unit tests verifying governance logic
├── requirements.txt               # Project dependencies
└── README.md                      # Documentation
```

---

## Setup & Run Instructions

### 1. Database Configuration
Ensure you have PostgreSQL running with the `pgvector` extension installed. 

### 2. Environment Variables
Create a `.env` file in the root directory:
```env
# Change 'medical_db' to whatever name you want; the ingestion script creates it automatically!
DATABASE_URL=postgresql://postgres@localhost/medical_db

# Local Ollama configuration
OLLAMA_HOST=http://192.168.1.13:11434
OLLAMA_MODEL=llama3.1:8b
```

### 3. Data Ingestion & Auto-Setup
Run the ingestion script. The script connects to PostgreSQL, **automatically creates the database if it doesn't exist**, initializes the tables/index from `db/schema.sql`, chunks the documents, embeds them, and seeds the database:
```bash
uv run python ingestion/ingest.py
```

### 5. Running the API & Frontend
Start the FastAPI server:
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```
- **Web UI (Frontend)**: Open your browser and navigate to `http://localhost:8000/` to access the interactive Q&A interface.
- **API Documentation**: The interactive swagger docs are available at `http://localhost:8000/docs`
- **Query Endpoint**: `POST http://localhost:8000/query` accepts query strings, module/submodule filters, and historical overrides.

---

## Ingestion Pipeline Details
- **Chunking**: Text content is split using a sliding window word-count of **300 words** with an overlap of **50 words**. Each chunk is tagged with its relative page number and a section title derived from its first 5 words.
- **Embedding**: Chunks are processed locally using `abhinand/MedEmbed-base-v0.1` (dimension: 768), yielding clinical/pharmacological domain-specific vector representations.
- **Indexing**: Embeddings are inserted into PostgreSQL and indexed using an `HNSW` index with cosine distance operators (`vector_cosine_ops`).

---

## Retrieval & Governance Pipeline Details
When a query is received by the `POST /query` endpoint:
1. The query text is embedded using `MedEmbed`.
2. A SQL query resolves the list of matching `doc_ids` based on status (`Approved`) and active version (highest `effective_date` grouped by title and submodule).
3. Chunks are queried with pgvector cosine distance (`<=>`), matching only chunks belonging to the valid `doc_ids`.
4. If the closest chunk's distance exceeds **0.45**, the system refuses and triggers a fallback query that locates the top 3 closest documents across all versions/statuses.
5. If the closest chunk is within 0.45, context is compiled and sent to the local Ollama Chat API (`llama3.1:8b`) along with strict grounding instructions.
6. The answer is parsed to map citations and log the transaction in `query_log`.

---

## Evaluation Results

To evaluate performance, configure the Ollama connection in your `.env` file and run:
```bash
uv run python evaluation/evaluator.py
```

### Top 4 Metrics Summary
The benchmark results computed against the 25 evaluation questions in `evaluation/questions.json` using the local network **Ollama (`llama3.1:8b`)** model:

| Metric | Goal | Actual Score (`llama3.1:8b`) | Description |
|---|---|---|---|
| **Answer Accuracy (AA)** | > 90% | **82.0%** | Measures % of queries answered correctly according to a keyword-matching rubric (0, 0.5, 1.0), scoring correct refusals as 1.0. |
| **Hallucination Rate (HR)** | 0% | **8.0%** | Measures % of responses containing statements/numbers not directly present in the cited chunks. |
| **Retrieval Recall@5 (R@5)** | > 95% | **80.0%** | Measures if the gold document was successfully identified in the top 5 retrieved chunks. Note: 5 questions in the benchmark set query draft/non-existent documents and are governed to refuse, making 80.0% the maximum possible recall score. |
| **Citation Precision (CP)** | > 90% | **88.0%** | Measures the alignment between cited chunks and expected answers, corrected via post-processing mapping. |

---

## Design Decisions: Why We Built a Custom RAG (No LangChain/LlamaIndex)

For this enterprise pharma RAG assistant, we intentionally chose **not** to use LangChain or similar wrapper frameworks. Our custom native Python implementation offers the following core benefits:

1. **Deterministic Version Governance (Zero Abstraction)**: Regulated pharmaceutical environments require exact matching of version and status tags (`Approved` and latest version based on `effective_date`). Writing raw `psycopg2` queries allows us to perform explicit SQL filtering and `DISTINCT ON` logic with absolute transparency, rather than relying on a vector store's opaque metadata filtering wrappers.
2. **Local LLM optimization**: Using direct HTTP requests to Ollama's Chat API (`/api/chat`) gives us full, precise control over system parameters (like `temperature=0.0`) and prompt wrappers. This prevents LangChain's internal prompting templates from interfering with smaller models like `llama3.1:8b`.
3. **Transparent Grounding and Citation Suffix Correction**: Smaller local LLMs often hallucinate citation numbers (e.g., citing `#c2` instead of `#c1`). We implemented a custom regex mapper that dynamically corrects hallucinated citations back to retrieved chunks and updates the text answer. This is highly custom logic that is complex to write within standard LangChain chain structures.
4. **No Dependency Bloat**: Our implementation relies strictly on stable, core libraries (`psycopg2`, `fastapi`, `urllib`). This keeps package size small, avoids security vulnerabilities, prevents API breakage during updates, and speeds up server startup times.
5. **Structured Audit Logging**: cGMP compliance requires auditing every interaction. By keeping the RAG pipeline simple, we easily log every request, filter, retrieved chunk, final answer, corrected citation, and refusal status directly to PostgreSQL without needing custom LangChain callbacks or tracing agents.

---

## Interface & Results Screenshots

Below are screenshots of the interactive web frontend showing the RAG Assistant in action:

### 1. Grounded Query & Collapsible Citations (Chopper Torque)
![Grounded Response and Citations](./results/result1.png)
*Figure 1: The assistant answering a setup query concisely with citation highlights, alongside the collapsible "Show More" citation evidence grid.*

### 2. Multi-Fact Grounded Query (Impeller and Chopper Speeds)
![Multi-Fact Response and Citations](./results/result2.png)
*Figure 2: The assistant resolving a multi-part query about impeller and chopper speeds, citing specific metrics from MBR-PRD-001#c2.*

---

## Assumptions
- **Language**: English is assumed to be the sole language for document inputs and query strings.
- **Document Structure**: Documents are formatted as plain-text paragraphs. Complex structures such as PDF tables are linearized during extraction.
- **Version Sequence**: Document versions are ordered by `effective_date`. In the case of date collisions, versions are resolved using alphabetical version strings (`v2` over `v1`).
