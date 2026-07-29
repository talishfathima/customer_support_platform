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


def unwrap_results(agent_results):
    unwrapped = {}
    for name, result in agent_results.items():
        if isinstance(result, dict) and "data" in result:
            unwrapped[name] = result["data"]
        elif isinstance(result, dict) and "error" in result:
            unwrapped[name] = f"[unavailable] {result['error']}"
        else:
            unwrapped[name] = result
    return unwrapped


async def generate_final_response(state: dict) -> dict:
    history_text = format_history(state.get("history", []))
    clean_results = unwrap_results(state.get("agent_results", {}))

    has_errors = any(
        isinstance(v, str) and v.startswith("[unavailable]")
        for v in clean_results.values()
    )

    history_section = ""
    if history_text:
        history_section = f"\nConversation history for context:\n{history_text}\n"

    unavailable_note = ""
    if has_errors:
        unavailable_agents = [
            name for name, v in clean_results.items()
            if isinstance(v, str) and v.startswith("[unavailable]")
        ]
        unavailable_note = f"\nNote: {', '.join(unavailable_agents)} could not be reached."

    prompt = f"""Customer asked: "{state['raw_message']}"

Information gathered: {json.dumps(clean_results, indent=2)}{history_section}{unavailable_note}

Write a concise, direct answer to ONLY the customer's current question. Use the conversation history for context if needed, but do NOT repeat or summarize it in your response. Keep it to 2-4 sentences unless more detail is genuinely needed. Use plain language."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return {"final_response": response.choices[0].message.content}
