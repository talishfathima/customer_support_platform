import os
import glob
from sentence_transformers import SentenceTransformer
from shared.database.session import get_connection

model = SentenceTransformer("all-MiniLM-L6-v2")  # outputs 384-dim vectors

def chunk_text(text, chunk_size=40, overlap=10):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def ingest_file(filepath, conn):
    title = os.path.basename(filepath).replace(".txt", "").replace("_", " ").title()
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO knowledge_documents (title, source_type) VALUES (%s, %s) RETURNING doc_id",
        (title, "troubleshooting_guide"),
    )
    doc_id = cur.fetchone()[0]

    chunks = chunk_text(text)
    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk).tolist()
        cur.execute(
            "INSERT INTO knowledge_chunks (doc_id, chunk_text, chunk_index, embedding) VALUES (%s, %s, %s, %s)",
            (doc_id, chunk, i, embedding),
        )
    conn.commit()
    print(f"Ingested {len(chunks)} chunks from {title}")

if __name__ == "__main__":
    conn = get_connection()
    files = glob.glob("data/troubleshooting_docs/*.txt")
    for filepath in files:
        ingest_file(filepath, conn)
    conn.close()
    print("Ingestion complete.")