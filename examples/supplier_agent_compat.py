"""Compatibility mode: the same supplier, but old (0.3) agents can call it too.

Two changes from supplier_agent.py:
  1. a second entry on the card with protocol_version="0.3"
  2. enable_v0_3_compat=True on the JSON-RPC route

Run it from the repo root:  python examples/supplier_agent_compat.py
"""
import sys
from pathlib import Path

import uvicorn
from starlette.applications import Starlette

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCard, AgentInterface
from supplier_agent import URL, SupplierExecutor, card

compat_card = AgentCard()
compat_card.CopyFrom(card)
compat_card.supported_interfaces.append(
    AgentInterface(url=URL, protocol_binding="JSONRPC", protocol_version="0.3")
)

handler = DefaultRequestHandler(
    agent_executor=SupplierExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=compat_card,
)
app = Starlette(
    routes=create_agent_card_routes(compat_card)
    + create_jsonrpc_routes(handler, rpc_url="/", enable_v0_3_compat=True)
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9999, log_level="warning")
