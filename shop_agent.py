"""The Shop Agent: steps 4 and 5 of the reel.

Run it (while supplier_agent.py is running in another terminal):
    python shop_agent.py          asks about rice
    python shop_agent.py dal      asks about dal
"""
import asyncio
import sys

import httpx

from a2a.client import A2ACardResolver, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest

SUPPLIER = "http://127.0.0.1:9999"


# Step 4: find the agent (read its card before you talk to it)
async def find_agent(agent_url):
    async with httpx.AsyncClient() as http:
        card = await A2ACardResolver(http, agent_url).get_agent_card()
    skills = [s.id for s in card.skills]
    print(f"found: {card.name} | skills: {skills}")
    if "check_stock" not in skills:
        raise LookupError(f"{card.name} cannot check stock")
    return card


# Step 5: send a message and read the reply
async def ask(card, item):
    client = await create_client(card)
    async with client:
        request = SendMessageRequest(message=new_text_message(item, role=Role.ROLE_USER))
        reply = [get_stream_response_text(r) async for r in client.send_message(request)]
    return "".join(reply)


async def main(item="rice", agent_url=SUPPLIER):
    card = await find_agent(agent_url)
    print("supplier says:", await ask(card, item))


if __name__ == "__main__":
    try:
        asyncio.run(main(*sys.argv[1:2]))
    except Exception as error:
        sys.exit(f"no reply: {error}\nIs supplier_agent.py running in another terminal?")
