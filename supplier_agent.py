"""The Supplier Agent: steps 1, 2 and 3 of the reel.

Run it:  python supplier_agent.py     (it prints nothing, that is normal)
"""
import uvicorn
from starlette.applications import Starlette

from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill

URL = "http://127.0.0.1:9999"
STOCK = {"rice": 40, "dal": 12}  # sample data

# Step 1: write the agent card (who I am, where I am, what I can do)
card = AgentCard(
    name="Supplier Agent",
    description="Tells you how many bags of an item are in stock.",
    version="1.0.0",
    supported_interfaces=[
        AgentInterface(url=URL, protocol_binding="JSONRPC", protocol_version="1.0")
    ],
    capabilities=AgentCapabilities(),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[
        AgentSkill(
            id="check_stock",
            name="Check stock",
            description="Send an item name, get the number of bags in stock.",
            tags=["stock"],
            examples=["rice"],
        )
    ],
)


# Step 2: write the executor (the real work, your AI model would go here)
class SupplierExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        item = context.get_user_input().strip().lower()
        if item in STOCK:
            answer = f"{item}: {STOCK[item]} bags in stock"
        else:
            answer = f"{item}: not in our list"
        await event_queue.enqueue_event(
            new_text_message(answer, context_id=context.context_id)
        )

    async def cancel(self, context, event_queue):
        raise NotImplementedError("this agent answers at once, nothing to cancel")


# Step 3: serve it (share the card, wait for messages)
handler = DefaultRequestHandler(
    agent_executor=SupplierExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(
    routes=create_agent_card_routes(card) + create_jsonrpc_routes(handler, rpc_url="/")
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9999, log_level="warning")
