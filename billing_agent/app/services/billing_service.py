from decimal import Decimal
from shared.database.session import get_connection
from billing_agent.app.services.profile_client import get_customer_tier


async def process_refund_request(customer_id: str, record_id: str, amount: float, reason: str, token: str):
    tier = await get_customer_tier(customer_id, token)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT record_id, invoice_id, amount, status, payment_method FROM billing_records WHERE customer_id = %s ORDER BY created_at DESC",
        (customer_id,),
    )
    records = [{"record_id": str(r[0]), "invoice_id": r[1], "amount": float(r[2]), "status": r[3], "payment_method": r[4]} for r in cur.fetchall()]

    duplicates = _find_duplicates(records)

    cur.execute(
        "SELECT refund_id, status, amount, reason FROM refund_requests WHERE customer_id = %s ORDER BY created_at DESC LIMIT 10",
        (customer_id,),
    )
    existing_refunds = [{"refund_id": str(r[0]), "status": r[1], "amount": float(r[2]), "reason": r[3]} for r in cur.fetchall()]

    approved = [r for r in existing_refunds if r["status"] == "approved"]

    refund_id = None
    refund_status = "not_processed"

    if approved:
        refund_id = approved[0]["refund_id"]
        refund_status = "approved"
        conn.close()
        return {
            "refund_id": refund_id,
            "status": "already_approved",
            "duplicate_charges": duplicates,
            "billing_records": records,
            "existing_refunds": existing_refunds,
            "message": f"A refund (${approved[0]['amount']}) was already approved for this customer. No action needed.",
        }

    cur.execute(
        """
        INSERT INTO refund_requests (customer_id, record_id, amount, reason, status)
        VALUES (%s, %s, %s, %s, 'pending')
        RETURNING refund_id
        """,
        (customer_id, record_id, Decimal(str(amount)) if amount else None, reason),
    )
    refund_id = str(cur.fetchone()[0])
    refund_status = "pending"
    conn.commit()
    conn.close()

    return {
        "refund_id": refund_id,
        "status": "pending",
        "duplicate_charges": duplicates,
        "billing_records": records,
        "existing_refunds": existing_refunds,
        "message": f"Refund request created and is pending review. Found {len(records)} billing record(s)." + (f" Detected {len(duplicates)} duplicate charge(s)." if duplicates else ""),
    }


def _find_duplicates(records):
    seen = {}
    duplicates = []
    for r in records:
        key = (r["amount"], r["payment_method"])
        if key in seen:
            if seen[key] not in duplicates:
                duplicates.append(seen[key])
            duplicates.append(r)
        else:
            seen[key] = r
    return list({d["record_id"]: d for d in duplicates}.values())
