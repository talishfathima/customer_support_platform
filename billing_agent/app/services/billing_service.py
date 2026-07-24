from shared.database.session import get_connection
from billing_agent.app.services.profile_client import get_customer_tier

async def process_refund_request(customer_id: str, record_id: str, amount: float, reason: str, token: str):
    tier = await get_customer_tier(customer_id, token)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO refund_requests (customer_id, record_id, amount, reason, status)
        VALUES (%s, %s, %s, %s, 'approved')
        RETURNING refund_id
        """,
        (customer_id, record_id, amount, reason),
    )
    refund_id = cur.fetchone()[0]
    conn.commit()
    conn.close()

    return {
        "refund_id": str(refund_id),
        "status": "approved",
        "message": f"Refund of ${amount} approved for {tier}-tier customer.",
    }