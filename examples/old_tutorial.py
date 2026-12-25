"""A tutorial-style server written for the 0.3 SDK. It is here to FAIL on 1.x.

On a2a-sdk 1.4.1:   ModuleNotFoundError: No module named 'a2a.server.apps'
On a2a-sdk 0.3.26:  it runs (port 9998).  pip install "a2a-sdk[http-server]==0.3.26" uvicorn
"""
import uvicorn

from a2a.server.apps import A2AStarletteApplication
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2a.utils import new_agent_text_message


class SupplierExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        await event_queue.enqueue_event(new_agent_text_message("rice: 40 bags in stock"))

    async def cancel(self, context, event_queue):
        raise NotImplementedError


card = AgentCard(
    name="Old Supplier Agent",
    description="Written before A2A 1.0.",
    url="http://127.0.0.1:9998/",
    version="1.0.0",
    capabilities=AgentCapabilities(),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[AgentSkill(id="check_stock", name="Check stock", description="Stock.", tags=["stock"])],
)
handler = DefaultRequestHandler(agent_executor=SupplierExecutor(), task_store=InMemoryTaskStore())
app = A2AStarletteApplication(agent_card=card, http_handler=handler).build()

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9998, log_level="warning")
