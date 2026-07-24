from shared.database.session import get_connection

def log_query(customer_id: str, question: str, category: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO support_queries (customer_id, question_text, category)
        VALUES (%s, %s, %s)
        RETURNING query_id
        """,
        (customer_id, question, category),
    )
    query_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return query_id