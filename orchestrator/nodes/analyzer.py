import os
from groq import Groq
from dotenv import load_dotenv
from orchestrator.agent_registry import AGENT_REGISTRY

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


CATEGORY_TO_AGENT = {
    "billing": "Billing Agent",
    "technical": "Technical Support Agent",
    "profile": "Customer Profile Agent",
}


def format_history(history):
    if not history:
        return ""
    lines = []
    for msg in history[-4:]:
        role = "Customer" if msg["role"] == "user" else "Assistant"
        content = msg["content"][:200]
        lines.append(f"- {role}: {content}")
    return "\n".join(lines)


async def analyze_and_plan(state: dict) -> dict:
    history_text = format_history(state.get("history", []))

    history_section = ""
    if history_text:
        history_section = f"\nRecent conversation:\n{history_text}\n"

    prompt = f"""Classify this customer support request into one or more categories.
Return a comma-separated list (no spaces) from these options:
- "billing" — payments, refunds, invoices, charges, receipts, subscription costs
- "technical" — login problems, errors, bugs, crashes, troubleshooting, how-to questions, system issues
- "profile" — account details, personal information, contact info, preferences, customer data
- "other" — anything else not covered above
{history_section}
Customer message: "{state['raw_message']}"

Respond with ONLY the category word(s) in lowercase, comma-separated (e.g. "billing,technical" or "technical" or "other")."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    raw = response.choices[0].message.content.strip().lower()
    categories = [c.strip() for c in raw.replace(" ", "").split(",") if c.strip()]

    if "other" in categories:
        return {"plan": [""], "category": "other"}

    plan = []
    for cat in categories:
        agent = CATEGORY_TO_AGENT.get(cat)
        if agent and agent in AGENT_REGISTRY:
            plan.append(agent)

    category = ",".join(categories) if plan else "unknown"
    return {"plan": plan, "category": category}
