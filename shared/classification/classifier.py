from shared.logging_config import get_agent_logger


logger = get_agent_logger("agent-router")


def classify_query(question: str) -> str:
    q = question.lower()
    if any(word in q for word in ["refund", "invoice", "charge", "payment"]):
        category = "billing"
    elif any(word in q for word in ["password", "error", "not working", "bug", "connect"]):
        category = "technical"
    elif any(word in q for word in ["plan", "upgrade", "downgrade", "cancel subscription"]):
        category = "subscription"
    else:
        category = "other"

    logger.info("Agent category selected: %s", category)
    return category