from __future__ import annotations

import argparse

from .agent import AutonomousAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Trep autonomous AI agent.")
    parser.add_argument("task", help="Natural-language task for the agent")
    args = parser.parse_args()

    agent = AutonomousAgent()
    for result in agent.run(args.task):
        status = "ok" if result.ok else "error"
        print(f"[{status}] {result.output}")


if __name__ == "__main__":
    main()
