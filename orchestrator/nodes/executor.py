import json
import asyncio
from a2a.client import create_client
from a2a.types import SendMessageRequest, Role
from a2a.helpers import new_text_message
from orchestrator.agent_registry import AGENT_REGISTRY


async def call_agent(agent_name: str, payload: dict) -> dict:
    agent_info = AGENT_REGISTRY.get(agent_name)
    if not agent_info:
        return {"error": f"Unknown agent: {agent_name}"}

    try:
        client = await create_client(agent_info["url"])
        message = new_text_message(json.dumps(payload), role=Role.ROLE_USER)
        request = SendMessageRequest(message=message)

        async for response in client.send_message(request):
            print(f"[DEBUG] Response from {agent_name}: {response}")
            if response.message and response.message.parts:
                text = response.message.parts[0].text
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return {"text": text}
        return {"error": "no response"}
    except Exception as e:
        print(f"[DEBUG] Exception calling {agent_name}: {e}")
        return {"error": f"Failed to call {agent_name}: {e}"}


async def execute_agents(state: dict) -> dict:
    plan = state.get("plan", [])
    customer_id = state["customer_id"]
    token = state["token"]

    payload_by_agent = {
        "Customer Profile Agent": {"customer_id": customer_id},
        "Technical Support Agent": {"question": state["raw_message"]},
        "Billing Agent": {
            "customer_id": customer_id,
            "token": token,
            "record_id": state.get("record_id", ""),
            "amount": state.get("amount", 0),
            "reason": state["raw_message"],
        },
    }

    tasks = [
        call_agent(agent_name, payload_by_agent.get(agent_name, {"question": state["raw_message"]}))
        for agent_name in plan
    ]
    results = await asyncio.gather(*tasks)

    return {"agent_results": dict(zip(plan, results))}