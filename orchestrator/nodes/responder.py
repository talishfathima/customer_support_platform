import os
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


async def generate_final_response(state: dict) -> dict:
    history_text = format_history(state.get("history", []))

    history_section = ""
    if history_text:
        history_section = f"\nPrevious conversation:\n{history_text}\n"

    prompt = f"""Customer asked: "{state['raw_message']}"

Information gathered from specialist agents: {state.get('agent_results', {})}
{history_section}
Write a clear, helpful final answer to the customer using this information.
If the customer is following up on a previous topic, acknowledge the context."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return {"final_response": response.choices[0].message.content}
