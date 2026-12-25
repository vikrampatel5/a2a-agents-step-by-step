# Build two AI agents that talk, step by step (A2A)

Your two AI agents should be talking. Then one old line of code, and snap: **no reply.**

This repo is the companion to the TheVectorForge reel. It builds two small Python agents that talk over **A2A (Agent2Agent)** in five steps, then shows the silent killer: **a tutorial you copied perfectly that was written before A2A 1.0.**

> Think of a kirana shop. The rice is running out. A supplier has plenty, so the shop must ask.
> Give each one an agent. A2A is one shared way for them to talk, like a thread between two paper cups.

## Run it

You need Python 3.10 or newer.

```bash
git clone https://github.com/vikrampatel5/a2a-agents-step-by-step.git
cd a2a-agents-step-by-step
pip install -r requirements.txt

python demo.py            # the whole story in one command, no API key
python -m pytest -q       # 13 tests
```

Or run the two agents yourself, like in the reel:

```bash
python supplier_agent.py      # terminal 1: prints nothing, that is normal
python shop_agent.py          # terminal 2: asks about rice
python shop_agent.py dal      # ask about something else
```

Terminal 2 prints:

```text
found: Supplier Agent | skills: ['check_stock']
supplier says: rice: 40 bags in stock
```

While the supplier is running, open <http://127.0.0.1:9999/.well-known/agent-card.json> to see its card.

## The five steps

| Step | What you do | Where |
|---|---|---|
| 1. Write the agent card | who the agent is, its address, its skills | `supplier_agent.py`, `AgentCard` |
| 2. Write the executor | the real work. Your AI model would go here | `supplier_agent.py`, `SupplierExecutor` |
| 3. Serve it | a small web server shares the card and waits for messages | `supplier_agent.py`, `Starlette` |
| 4. Find the agent | read the card, check the skill is listed | `shop_agent.py`, `find_agent` |
| 5. Send a message | ask about rice, read the reply | `shop_agent.py`, `ask` |

## The silent killer: old tutorials

Many older tutorials were written before version 1.0. On today's SDK they crash at the import line:

```text
$ python examples/old_tutorial.py
ModuleNotFoundError: No module named 'a2a.server.apps'
```

**Check before you copy.** This prints your SDK version and points at old names in a file:

```bash
python check_version.py path/to/tutorial.py
```

Then pick one:

1. **Use the 1.0 names.** `a2a.server.apps` is gone, use `a2a.server.routes`.
2. **Or pin the old SDK** in a separate virtual environment, so the old code can still run:
   `pip install "a2a-sdk[http-server]==0.3.26" uvicorn`

**Old agents calling yours?** That is a separate setting, compatibility mode: add a `0.3` entry to your card and pass `enable_v0_3_compat=True`. See `examples/supplier_agent_compat.py`.

## Honest limits

- **For learning, on one computer.** There is no login check and no HTTPS. Add both before you put an agent on a network.
- **There is no AI model inside yet.** The supplier looks up sample data in a dictionary. Put your model call inside `execute`.
- The supplier replies at once with one message. Long jobs should use A2A *tasks*, which this repo does not cover.
- Tested with `a2a-sdk` 1.4.1 (the version is pinned). `check_version.py` knows a short list of old names, not all of them.

## Layout

```text
supplier_agent.py                  steps 1 to 3
shop_agent.py                      steps 4 and 5
demo.py                            the whole story in one command
check_version.py                   finds pre-1.0 names in a file
examples/old_tutorial.py           0.3-style code, here to fail on 1.x
examples/supplier_agent_compat.py  lets 0.3 agents call yours
tests/                             13 pytest tests
docs/                              the PDF guide
```

The full guide with every step explained is in [`docs/`](docs/a2a-agents-step-by-step-guide.pdf).

Made by Vikram Patel for **TheVectorForge**. Follow on Instagram for more AI explained simply. MIT licence.
