import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


async def default_answer(state: dict) -> dict:
    prompt = f"""The customer asked: "{state['raw_message']}"

This is a general question not related to billing, technical support, or account/profile. Answer it directly in a helpful, concise way. Keep it to 2-4 sentences."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    return {"final_response": response.choices[0].message.content}
