import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


async def reflect(state: dict) -> dict:
    prompt = f"""Customer asked: "{state['raw_message']}"

Agent results gathered: {state.get('agent_results', {})}

Is this enough information to give the customer a complete, accurate answer?
Respond with ONLY JSON: {{"complete": true/false, "feedback": "why or what's missing"}}"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    import json
    try:
        result = json.loads(response.choices[0].message.content.strip())
    except json.JSONDecodeError:
        result = {"complete": True, "feedback": ""}

    return {
        "reflection_passed": result.get("complete", True),
        "reflection_feedback": result.get("feedback", ""),
        "retry_count": state.get("retry_count", 0) + 1,
    }