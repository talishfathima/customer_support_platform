from shared.database.session import get_connection

def get_customer_profile(customer_id: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT customer_id, name, email, phone, tier, preferred_language
        FROM customers
        WHERE customer_id = %s
        """,
        (customer_id,),
    )
    row = cur.fetchone()
    conn.close()

    if row is None:
        return None

    return {
        "customer_id": str(row[0]),
        "name": row[1],
        "email": row[2],
        "phone": row[3],
        "tier": row[4],
        "preferred_language": row[5],
    }

def update_customer_profile(customer_id: str, updates: dict):
    fields = []
    values = []
    for key, value in updates.items():
        if value is not None:
            fields.append(f"{key} = %s")
            values.append(value)

    if not fields:
        return get_customer_profile(customer_id)

    values.append(customer_id)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        f"UPDATE customers SET {', '.join(fields)} WHERE customer_id = %s",
        values,
    )
    conn.commit()
    conn.close()

    return get_customer_profile(customer_id)