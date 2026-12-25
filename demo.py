"""The whole reel in one command: python demo.py

Starts the supplier as its own process, lets the shop talk to it over HTTP on
this computer, then shows the silent killer. No API key, no internet needed.
"""
import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path

import check_version
import shop_agent

HERE = Path(__file__).resolve().parent


def port_open(port=9999):
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


def start(script):
    """Start a server script and wait until it answers on port 9999."""
    if port_open():
        sys.exit("Port 9999 is busy. Stop the other supplier_agent.py first.")
    process = subprocess.Popen([sys.executable, str(HERE / script)])
    for _ in range(100):
        if port_open():
            return process
        if process.poll() is not None:
            break
        time.sleep(0.1)
    process.terminate()
    sys.exit(f"{script} did not start")


def main():
    print("=== Steps 1 to 3: the supplier agent is live")
    supplier = start("supplier_agent.py")
    try:
        print("serving its card at http://127.0.0.1:9999/.well-known/agent-card.json")
        print("\n=== Step 4: the shop finds the supplier")
        card = asyncio.run(shop_agent.find_agent(shop_agent.SUPPLIER))
        print("\n=== Step 5: the shop sends a message")
        for item in ("rice", "dal", "sugar"):
            print(f"shop asks: {item}")
            print("supplier says:", asyncio.run(shop_agent.ask(card, item)))
    finally:
        supplier.terminate()
        supplier.wait()

    print("\n=== The silent killer: an old tutorial on today's SDK")
    old = subprocess.run(
        [sys.executable, str(HERE / "examples/old_tutorial.py")], capture_output=True, text=True
    )
    print(old.stderr.strip().splitlines()[-1])
    print("\n=== The fix: check the version before you copy")
    old_file = HERE / "examples/old_tutorial.py"
    print(f"installed: a2a-sdk {check_version.version('a2a-sdk')}")
    for number, name, new in check_version.find_old_names(old_file.read_text(encoding="utf-8")):
        if "import" in old_file.read_text(encoding="utf-8").splitlines()[number - 1]:
            print(f"line {number}: {name}\n    use now: {new}")


if __name__ == "__main__":
    main()
