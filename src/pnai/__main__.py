"""Interactive command-line interface for pnai."""

import argparse
import sys
from collections.abc import Sequence

from . import rep


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="pnai",
        description="Run shell commands interactively.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="show each command's exit status on stderr",
    )
    args = parser.parse_args(argv)

    try:
        while True:
            command = input("pnai> ")
            if not command.strip():
                continue

            try:
                result = rep.eval_(rep.read_(command))
            except (OSError, ValueError) as exc:
                print(f"pnai: {exc}", file=sys.stderr)
                continue

            if args.status:
                print(f"[exit {result.proc.returncode}]", file=sys.stderr)
    except (EOFError, KeyboardInterrupt):
        print()
    except OSError as exc:
        parser.exit(1, f"pnai: {exc}\n")


if __name__ == "__main__":
    main()
