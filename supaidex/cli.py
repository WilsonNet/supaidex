"""Single entry point: `python -m supaidex.cli <command>`."""

from __future__ import annotations

import argparse

COMMANDS = {
    "fetch_source": "supaidex.source",
    "select_words": "supaidex.select_words",
    "batch": "supaidex.batch",
    "merge": "supaidex.merge",
    "build": "supaidex.build",
    "validate": "supaidex.validate",
    "generate": "supaidex.generate",
}


def main() -> None:
    parser = argparse.ArgumentParser(prog="supaidex")
    parser.add_argument("command", choices=sorted(COMMANDS))
    args, rest = parser.parse_known_args()
    module = __import__(COMMANDS[args.command], fromlist=["main"])
    import sys

    sys.argv = [f"supaidex {args.command}", *rest]
    module.main()


if __name__ == "__main__":
    main()
