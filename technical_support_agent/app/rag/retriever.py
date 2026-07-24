from sentence_transformers import SentenceTransformer
from shared.database.session import get_connection
import os
os.environ["HF_HUB_OFFLINE"] = "1"

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def retrieve_chunks(question: str, top_k: int = 4):
    query_embedding = model.encode(question).tolist()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT chunk_text, doc_id, embedding <-> %s::vector AS distance
        FROM knowledge_chunks
        ORDER BY distance ASC
        LIMIT %s
        """,
        (query_embedding, top_k),
    )
    results = cur.fetchall()
    conn.close()

    return [
        {"text": row[0], "doc_id": str(row[1]), "distance": row[2]}
        for row in results
    ]