import os
import sys
import json
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.chunker import chunk_text
from ingestion.embedder import embed_chunks
from pgvector.psycopg2 import register_vector

from urllib.parse import urlparse, urlunparse

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def setup_database(db_url: str):
    """
    Connects to default postgres DB and creates target DB if it doesn't exist.
    """
    parsed = urlparse(db_url)
    db_name = parsed.path.lstrip('/')
    
    if not db_name or db_name == 'postgres':
        # Default database, no creation needed
        return
        
    # Connect to the default 'postgres' database to check/create the target
    base_parsed = parsed._replace(path='/postgres')
    base_url = urlunparse(base_parsed)
    
    print(f"Checking if database '{db_name}' exists...")
    conn = psycopg2.connect(base_url)
    conn.autocommit = True
    cur = conn.cursor()
    
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
    exists = cur.fetchone()
    
    if not exists:
        print(f"Database '{db_name}' does not exist. Creating database...")
        cur.execute(f'CREATE DATABASE "{db_name}"')
        print(f"Database '{db_name}' created successfully.")
    else:
        print(f"Database '{db_name}' already exists.")
        
    cur.close()
    conn.close()

def main():
    if not DATABASE_URL:
        print("Error: DATABASE_URL not found in environment or .env file.")
        sys.exit(1)
        
    try:
        # First, ensure target database exists
        setup_database(DATABASE_URL)
        
        print(f"Connecting to target database...")
        conn = psycopg2.connect(DATABASE_URL)
        conn.autocommit = True
        
        cur = conn.cursor()
        
        # First, ensure pgvector extension is enabled in this database
        print("Ensuring pgvector extension is enabled...")
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        
        # Register pgvector type
        register_vector(conn)
        
        # Auto-initialize schema if tables don't exist
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'dms_document'
            );
        """)
        table_exists = cur.fetchone()[0]
        
        if not table_exists:
            print("Initializing database schema from db/schema.sql...")
            schema_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "db",
                "schema.sql"
            )
            with open(schema_path, "r") as sf:
                schema_sql = sf.read()
            cur.execute(schema_sql)
            print("Schema loaded successfully!")
        else:
            print("Database schema already initialized.")
            
        cur.close()
        cur = conn.cursor()
        
        # Load seed documents
        seed_file_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data",
            "seed_documents.json"
        )
        
        with open(seed_file_path, "r") as f:
            documents = json.load(f)
            
        print(f"Loaded {len(documents)} seed documents from JSON.")
        
        # Keep track of counts
        docs_inserted = 0
        total_chunks = 0
        
        # Ingest documents
        for doc in documents:
            doc_id = doc["doc_id"]
            title = doc["title"]
            module = doc["module"]
            submodule = doc["submodule"]
            version = doc["version"]
            status = doc["status"]
            effective_date = doc["effective_date"]
            content = doc["content"]
            
            # Upsert document into dms_document
            cur.execute("""
                INSERT INTO dms_document (doc_id, title, module, submodule, version, status, effective_date, content)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (doc_id) DO UPDATE SET
                    title = EXCLUDED.title,
                    module = EXCLUDED.module,
                    submodule = EXCLUDED.submodule,
                    version = EXCLUDED.version,
                    status = EXCLUDED.status,
                    effective_date = EXCLUDED.effective_date,
                    content = EXCLUDED.content;
            """, (doc_id, title, module, submodule, version, status, effective_date, content))
            
            docs_inserted += 1
            
            # Generate chunks
            chunks = chunk_text(content, doc_id)
            if chunks:
                # Embed chunks
                embed_chunks(chunks)
                
                # Upsert chunks into dms_chunk
                for chunk in chunks:
                    cur.execute("""
                        INSERT INTO dms_chunk (chunk_id, doc_id, page_no, section, text, embedding)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (chunk_id) DO UPDATE SET
                            text = EXCLUDED.text,
                            embedding = EXCLUDED.embedding,
                            section = EXCLUDED.section,
                            page_no = EXCLUDED.page_no;
                    """, (
                        chunk["chunk_id"], 
                        chunk["doc_id"], 
                        chunk["page_no"], 
                        chunk["section"], 
                        chunk["text"], 
                        chunk["embedding"]
                    ))
                    total_chunks += 1
            
            print(f"Ingested document: {doc_id} ({title}) - generated {len(chunks)} chunks.")
            
        print("\n--- Ingestion Complete ---")
        print(f"Total documents upserted: {docs_inserted}")
        print(f"Total chunks created/inserted: {total_chunks}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"An error occurred during ingestion: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
