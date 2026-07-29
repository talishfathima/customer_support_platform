import os
from groq import Groq
from dotenv import load_dotenv
from orchestrator.agent_registry import get_registry_summary

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


CATEGORY_LABELS = {
    "billing": "billing and payments",
    "technical": "technical support",
    "profile": "account and profile information",
}


async def cannot_handle(state: dict) -> dict:
    registry_summary = get_registry_summary()
    category = state.get("category", "")
    needed = CATEGORY_LABELS.get(category, "this topic")

    prompt = f"""The customer asked: "{state['raw_message']}"

This is a {needed} question, but the specialist that handles that isn't available right now.

Available specialists:
{registry_summary}

Tell the customer that {needed} support is currently unavailable, and list what they CAN ask about based on the available specialists above. Keep it to 2-3 sentences. Be straightforward — don't apologize excessively."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return {"final_response": response.choices[0].message.content}
