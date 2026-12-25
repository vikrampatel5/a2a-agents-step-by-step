import asyncio
import subprocess
import sys
from pathlib import Path

import httpx
import pytest
from starlette.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples"))

import check_version
import shop_agent
import supplier_agent
import supplier_agent_compat
from a2a.client import ClientConfig, ClientFactory
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest

CARD_PATH = "/.well-known/agent-card.json"


def ask(app, card, item):
    """Send one message to an app in memory, no port needed."""

    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app)) as http:
            client = ClientFactory(ClientConfig(httpx_client=http)).create(card)
            request = SendMessageRequest(message=new_text_message(item, role=Role.ROLE_USER))
            return [get_stream_response_text(r) async for r in client.send_message(request)]

    return "".join(asyncio.run(run()))


def test_card_says_who_where_and_what():
    card = TestClient(supplier_agent.app).get(CARD_PATH).json()
    assert card["name"] == "Supplier Agent"
    assert card["supportedInterfaces"][0]["url"] == "http://127.0.0.1:9999"
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"
    assert [s["id"] for s in card["skills"]] == ["check_stock"]


def test_old_card_path_is_not_served():
    assert TestClient(supplier_agent.app).get("/.well-known/agent.json").status_code == 404


@pytest.mark.parametrize(
    "item, answer",
    [
        ("rice", "rice: 40 bags in stock"),
        ("dal", "dal: 12 bags in stock"),
        ("  RICE ", "rice: 40 bags in stock"),
        ("sugar", "sugar: not in our list"),
    ],
)
def test_supplier_answers(item, answer):
    assert ask(supplier_agent.app, supplier_agent.card, item) == answer


def test_shop_refuses_agent_without_the_skill(monkeypatch):
    class FakeResolver:
        def __init__(self, http, url): ...

        async def get_agent_card(self):
            return supplier_agent.AgentCard(name="Tea Agent")

    monkeypatch.setattr(shop_agent, "A2ACardResolver", FakeResolver)
    with pytest.raises(LookupError, match="cannot check stock"):
        asyncio.run(shop_agent.find_agent("http://unused"))


def test_old_tutorial_crashes_at_the_import():
    run = subprocess.run(
        [sys.executable, str(ROOT / "examples/old_tutorial.py")], capture_output=True, text=True
    )
    assert run.returncode != 0
    assert "No module named 'a2a.server.apps'" in run.stderr


def test_checker_flags_old_code_and_passes_ours():
    old = (ROOT / "examples/old_tutorial.py").read_text(encoding="utf-8")
    assert "a2a.server.apps" in [name for _, name, _ in check_version.find_old_names(old)]
    for name in ("supplier_agent.py", "shop_agent.py"):
        assert check_version.find_old_names((ROOT / name).read_text(encoding="utf-8")) == []


OLD_REQUEST = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "message/send",  # the 0.3 method name
    "params": {
        "message": {
            "kind": "message",
            "messageId": "m1",
            "role": "user",
            "parts": [{"kind": "text", "text": "rice"}],
        }
    },
}


def test_old_caller_gets_an_error_without_compat():
    reply = TestClient(supplier_agent.app).post("/", json=OLD_REQUEST).json()
    assert "error" in reply


def test_old_caller_gets_an_answer_with_compat():
    client = TestClient(supplier_agent_compat.app)
    assert client.get(CARD_PATH).json()["url"] == "http://127.0.0.1:9999"
    reply = client.post("/", json=OLD_REQUEST).json()
    assert reply["result"]["parts"][0]["text"] == "rice: 40 bags in stock"


def test_new_caller_still_works_with_compat():
    app, card = supplier_agent_compat.app, supplier_agent_compat.compat_card
    assert ask(app, card, "rice") == "rice: 40 bags in stock"


def test_demo_runs():
    run = subprocess.run([sys.executable, str(ROOT / "demo.py")], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert "supplier says: rice: 40 bags in stock" in run.stdout
    assert "No module named 'a2a.server.apps'" in run.stdout
