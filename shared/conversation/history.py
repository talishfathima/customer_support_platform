import json
from shared.database.session import get_connection


def save_message(conversation_id, customer_id, role, content, agent_results=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO conversation_history (conversation_id, customer_id, role, content, agent_results)
               VALUES (%s, %s, %s, %s, %s)""",
            (conversation_id, customer_id, role, content,
             json.dumps(agent_results) if agent_results else None),
        )
        conn.commit()
    finally:
        conn.close()


def get_history(conversation_id, limit=20):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT role, content, agent_results, created_at
               FROM conversation_history
               WHERE conversation_id = %s
               ORDER BY created_at ASC
               LIMIT %s""",
            (conversation_id, limit),
        )
        rows = cur.fetchall()
        return [
            {
                "role": row[0],
                "content": row[1],
                "agent_results": row[2] if isinstance(row[2], dict) else (json.loads(row[2]) if row[2] else None),
                "created_at": row[3].isoformat() if row[3] else None,
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_conversations(customer_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT conversation_id, MIN(created_at) as started_at, MAX(created_at) as last_message_at,
                      COUNT(*) as message_count
               FROM conversation_history
               WHERE customer_id = %s
               GROUP BY conversation_id
               ORDER BY last_message_at DESC""",
            (customer_id,),
        )
        rows = cur.fetchall()
        return [
            {
                "conversation_id": str(row[0]),
                "started_at": row[1].isoformat() if row[1] else None,
                "last_message_at": row[2].isoformat() if row[2] else None,
                "message_count": row[3],
            }
            for row in rows
        ]
    finally:
        conn.close()
