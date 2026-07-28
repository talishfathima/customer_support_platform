import re

NO_ANSWER_PATTERNS = [
    r"i don'?t have enough information",
    r"i cannot find",
    r"i can'?t find",
    r"not enough information",
    r"no information available",
    r"i don'?t know",
    r"unable to find",
    r"no relevant information",
    r"the provided context does not contain",
    r"the context doesn'?t contain",
]


def make_valid(data):
    return {"valid": True, "data": data}


def make_invalid(error):
    return {"valid": False, "error": error}


def is_valid_result(result):
    if isinstance(result, dict) and result.get("valid") is False:
        return False
    if isinstance(result, dict) and "error" in result and "data" not in result:
        return False
    return True


def validate_rag_answer(answer, chunks, max_distance=1.5):
    if not answer or not answer.strip():
        return make_invalid("Empty LLM response")

    answer_lower = answer.lower()
    for pattern in NO_ANSWER_PATTERNS:
        if re.search(pattern, answer_lower):
            return make_invalid(f"LLM indicated insufficient information: {answer[:100]}")

    if chunks and len(chunks) > 0:
        best_distance = min(c.get("distance", float("inf")) for c in chunks)
        if best_distance > max_distance:
            return make_invalid(f"No relevant chunks found (best distance: {best_distance:.2f})")

    return make_valid({"answer": answer, "chunks_used": len(chunks) if chunks else 0})


def validate_profile(profile, customer_id):
    if profile is None:
        return make_valid({
            "customer_id": customer_id,
            "name": "Unknown Customer",
            "email": None,
            "phone": None,
            "tier": "unknown",
            "preferred_language": "en",
            "note": "Customer not found in database. Treating as new customer."
        })
    return make_valid(profile)


def validate_billing_result(result):
    if result is None:
        return make_invalid("No result returned from billing service")
    if isinstance(result, dict) and result.get("error"):
        return make_invalid(result["error"])
    if isinstance(result, dict) and not result.get("refund_id"):
        return make_invalid("Refund was not created (no refund_id)")
    return make_valid(result)
