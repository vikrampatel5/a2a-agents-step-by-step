"""The silent killer: will the tutorial you are copying run on your SDK?

    python check_version.py                    shows your installed a2a-sdk version
    python check_version.py old_tutorial.py    also looks for pre-1.0 names in a file
"""
import re
import sys
from importlib.metadata import version
from pathlib import Path

# Names from the 0.x SDK that fail on 1.4.1, and what to use now.
OLD_NAMES = {
    "a2a.server.apps": "a2a.server.routes (create_agent_card_routes, create_jsonrpc_routes)",
    "A2AStarletteApplication": "Starlette(routes=create_agent_card_routes(...) + create_jsonrpc_routes(...))",
    "A2AFastAPIApplication": "create_agent_card_routes(...) and create_jsonrpc_routes(...)",
    "A2AClient": "create_client(card)",
    "TextPart": "Part(text=...) or new_text_message(...)",
    "new_agent_text_message": "new_text_message from a2a.helpers",
}


def find_old_names(source):
    """Return [(line number, old name, what to use now)] for one source file."""
    hits = []
    for number, line in enumerate(source.splitlines(), 1):
        for old, new in OLD_NAMES.items():
            if re.search(rf"(?<![\w.]){re.escape(old)}\b", line):
                hits.append((number, old, new))
    return hits


def main(paths):
    print(f"installed: a2a-sdk {version('a2a-sdk')}")
    found = 0
    for path in paths:
        for number, old, new in find_old_names(Path(path).read_text(encoding="utf-8")):
            found += 1
            print(f"{path}:{number}  old name: {old}\n    use now: {new}")
    if paths and not found:
        print("no old names from our list found (the list is short, so still run the code)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
