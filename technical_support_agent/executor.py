import json
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.helpers import new_text_message

from shared.classification.classifier import classify_query
from shared.logging_config import get_agent_logger
from shared.agent_reflection import validate_rag_answer
from technical_support_agent.app.rag.retriever import retrieve_chunks
from technical_support_agent.app.services.llm_client import generate_answer
from technical_support_agent.app.services.query_logger import log_query

logger = get_agent_logger("technical-support-agent")


class TechnicalSupportExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        question = context.get_user_input()

        logger.info("Technical support request received")
        category = classify_query(question)
        logger.info("Question category selected: %s", category)

        chunks = retrieve_chunks(question)
        context_texts = [c["text"] for c in chunks]
        answer = generate_answer(question, context_texts)

        reflection = validate_rag_answer(answer, chunks)

        logger.info("Technical support response ready with %d context chunks, valid=%s",
                     len(context_texts), reflection["valid"])

        await event_queue.enqueue_event(new_text_message(json.dumps(reflection)))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise Exception("cancel not supported")
