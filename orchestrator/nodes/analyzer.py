import os
import json
from groq import Groq
from dotenv import load_dotenv
from orchestrator.agent_registry import get_registry_summary

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def format_history(history):
    if not history:
        return ""
    lines = []
    for msg in history:
        role = "Customer" if msg["role"] == "user" else "Assistant"
        lines.append(f"- {role}: {msg['content']}")
    return "\n".join(lines)


async def analyze_and_plan(state: dict) -> dict:
    registry_summary = get_registry_summary()
    history_text = format_history(state.get("history", []))

    history_section = ""
    if history_text:
        history_section = f"\nPrevious conversation:\n{history_text}\n"

    prompt = f"""You are an orchestrator deciding which specialist agents should
handle a customer request. Available agents:

{registry_summary}
{history_section}
Customer message: "{state['raw_message']}"

Respond with ONLY a JSON array of agent names that should be called,
e.g. ["Billing Agent"] or ["Customer Profile Agent", "Billing Agent"].
Pick only the agents genuinely needed. If none apply, return []."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    raw = response.choices[0].message.content.strip()
    try:
        plan = json.loads(raw)
    except json.JSONDecodeError:
        plan = []

    return {"plan": plan}
