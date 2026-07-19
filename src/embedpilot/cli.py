from __future__ import annotations

import argparse

from .agent import DebugAgent
from .config import Settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Safety-first automotive debugging agent")
    parser.add_argument("question", help="Problem statement, log excerpt, or debugging request")
    args = parser.parse_args()
    print(DebugAgent(Settings.from_env()).investigate(args.question))


if __name__ == "__main__":
    main()
