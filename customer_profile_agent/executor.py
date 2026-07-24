import json
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import new_text_message

from customer_profile_agent.app.services.profile_service import get_customer_profile
from shared.logging_config import get_agent_logger

logger = get_agent_logger("customer-profile-agent")


class CustomerProfileExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        raw_input = context.get_user_input()

        logger.info("Customer profile request received")
        try:
            payload = json.loads(raw_input)
            customer_id = payload["customer_id"]
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning("Customer profile request failed validation: %s", e)
            await event_queue.enqueue_event(
                new_text_message('Error: expected JSON input like {"customer_id": "<uuid>"}')
            )
            return

        logger.info("Loading profile for customer %s", customer_id)
        profile = get_customer_profile(customer_id)

        if profile is None:
            logger.info("Customer profile not found for %s", customer_id)
            await event_queue.enqueue_event(new_text_message("Customer not found."))
            return

        logger.info("Customer profile found for %s", customer_id)
        await event_queue.enqueue_event(new_text_message(json.dumps(profile)))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception("cancel not supported")