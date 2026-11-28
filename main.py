"""Run the DATAGEN research graph with real tools and live or scripted models."""

import argparse
from src.system import MultiAgentSystem


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="data/research")
    parser.add_argument("--run-id")
    parser.add_argument(
        "--query",
        default="Compare east-region paid revenue in August and September 2026, explain channel contributions and produce a chart and report.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Scripted models; real MCP/SQL/math/chart/checkpoints. Not an LLM evaluation.",
    )
    parser.add_argument("--resume", action="store_true")
    parser.add_argument(
        "--auto-confirm",
        action="store_true",
        help="Predefined confirmation only; never resolves business ambiguity",
    )
    parser.add_argument(
        "--allow-python",
        action="store_true",
        help="Opt in to trusted generated Python subprocesses; not a security sandbox",
    )
    args = parser.parse_args()
    with MultiAgentSystem(
        args.root, args.run_id, args.demo, args.allow_python, args.auto_confirm
    ) as system:
        print(f"run_id={system.run_id}")
        result = system.run(args.query, args.resume)
        print(
            f"task_status={result['task_status']} delivery_ref={result.get('delivery_ref')}"
        )


if __name__ == "__main__":
    main()
