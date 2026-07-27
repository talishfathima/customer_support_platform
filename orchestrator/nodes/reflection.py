import os
import json
from groq import Groq
from dotenv import load_dotenv
from shared.agent_reflection import is_valid_result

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


def fast_check(agent_results):
    if not agent_results:
        return False, "No agent results gathered"

    failed = []
    for agent_name, result in agent_results.items():
        if not is_valid_result(result):
            error = result.get("error", "Unknown error") if isinstance(result, dict) else "Invalid response"
            failed.append(f"{agent_name}: {error}")

    if failed:
        return False, f"Agent validation failed: {'; '.join(failed)}"

    return True, ""


def llm_check(state):
    history_text = format_history(state.get("history", []))

    history_section = ""
    if history_text:
        history_section = f"\nPrevious conversation:\n{history_text}\n"

    prompt = f"""Customer asked: "{state['raw_message']}"

Agent results gathered: {state.get('agent_results', {})}
{history_section}
Is this enough information to give the customer a complete, accurate, and well-structured answer?
Check that:
1. The information directly addresses the customer's question
2. The data is complete (no missing critical fields)
3. The answer can be formulated clearly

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

    return result.get("complete", True), result.get("feedback", "")


def reflect(state: dict) -> dict:
    passed, feedback = fast_check(state.get("agent_results", {}))
    if not passed:
        return {
            "reflection_passed": False,
            "reflection_feedback": feedback,
            "retry_count": state.get("retry_count", 0) + 1,
        }

    complete, feedback = llm_check(state)

    return {
        "reflection_passed": complete,
        "reflection_feedback": feedback,
        "retry_count": state.get("retry_count", 0) + 1,
    }
