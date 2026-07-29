import os
import json
from a2a.client import create_client
from a2a.types import SendMessageRequest, Message, Role
from a2a.helpers import new_text_message

PROFILE_AGENT_URL = os.getenv("PROFILE_AGENT_URL", "http://localhost:8101")


async def get_customer_tier(customer_id: str, token: str) -> str:
    client = await create_client(PROFILE_AGENT_URL)

    payload = json.dumps({"customer_id": customer_id})
    message = new_text_message(payload, role=Role.ROLE_USER)

    request = SendMessageRequest(message=message)

    async for response in client.send_message(request):
        if response.message and response.message.parts:
            result_text = response.message.parts[0].text
            result = json.loads(result_text)
            return result["data"]["tier"]

    raise RuntimeError("No response received from Customer Profile Agent")