import json
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import new_text_message

from billing_agent.app.services.billing_service import process_refund_request
from shared.logging_config import get_agent_logger
from shared.agent_reflection import validate_billing_result

logger = get_agent_logger("billing-agent")


class BillingExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        raw_input = context.get_user_input()

        logger.info("Billing request received")
        try:
            payload = json.loads(raw_input)
            record_id = payload.get("record_id") or None
            amount = payload["amount"]
            reason = payload["reason"]
            customer_id = payload["customer_id"]
            token = payload.get("token", "")
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning("Billing request failed validation: %s", e)
            await event_queue.enqueue_event(
                new_text_message(json.dumps({"valid": False, "error": f"Missing or invalid field: {e}"}))
            )
            return

        result = await process_refund_request(
            customer_id=customer_id,
            record_id=record_id,
            amount=amount,
            reason=reason,
            token=token,
        )

        reflection = validate_billing_result(result)

        logger.info("Billing request completed for customer %s, valid=%s",
                     customer_id, reflection["valid"])

        await event_queue.enqueue_event(new_text_message(json.dumps(reflection)))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception("cancel not supported")
