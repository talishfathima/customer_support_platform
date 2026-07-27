import os
import json
from groq import Groq
from dotenv import load_dotenv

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


async def reflect(state: dict) -> dict:
    history_text = format_history(state.get("history", []))

    history_section = ""
    if history_text:
        history_section = f"\nPrevious conversation:\n{history_text}\n"

    prompt = f"""Customer asked: "{state['raw_message']}"

Agent results gathered: {state.get('agent_results', {})}
{history_section}
Is this enough information to give the customer a complete, accurate answer?
Respond with ONLY JSON: {{"complete": true/false, "feedback": "why or what's missing"}}"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    try:
        result = json.loads(response.choices[0].message.content.strip())
    except json.JSONDecodeError:
        result = {"complete": True, "feedback": ""}

    return {
        "reflection_passed": result.get("complete", True),
        "reflection_feedback": result.get("feedback", ""),
        "retry_count": state.get("retry_count", 0) + 1,
    }
