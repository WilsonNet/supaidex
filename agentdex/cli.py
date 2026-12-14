"""Single entry point: `python -m agentdex.cli <command>`."""

from __future__ import annotations

import argparse

COMMANDS = {
    "fetch_source": "agentdex.source",
    "select_words": "agentdex.select_words",
    "batch": "agentdex.batch",
    "merge": "agentdex.merge",
    "build": "agentdex.build",
    "validate": "agentdex.validate",
    "generate": "agentdex.generate",
}


def main() -> None:
    parser = argparse.ArgumentParser(prog="agentdex")
    parser.add_argument("command", choices=sorted(COMMANDS))
    args, rest = parser.parse_known_args()
    module = __import__(COMMANDS[args.command], fromlist=["main"])
    import sys

    sys.argv = [f"agentdex {args.command}", *rest]
    module.main()


if __name__ == "__main__":
    main()
