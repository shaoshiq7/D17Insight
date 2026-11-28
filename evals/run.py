"""Run frozen tasks; expected answers are used only AFTER agent execution."""

import argparse
import json
import time
import uuid
from pathlib import Path
from src.system import MultiAgentSystem
from .grade import grade


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default="data/research")
    parser.add_argument("--tasks", default="evals/tasks.jsonl")
    parser.add_argument("--output", default="data/eval-results.json")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument(
        "--input-price",
        type=float,
        help="Optional uncached USD per million input tokens",
    )
    parser.add_argument(
        "--output-price", type=float, help="Optional USD per million output tokens"
    )
    args = parser.parse_args()
    tasks = [
        json.loads(line)
        for line in Path(args.tasks).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if args.demo and any(task["id"] != "sales_decline" for task in tasks):
        raise ValueError(
            "Scripted demo supports only the supplied smoke task; use live models for custom tasks"
        )
    results = []
    for task in tasks:
        start, row = (
            time.monotonic(),
            {"id": task["id"], "answer_correct": False, "task_completed": False},
        )
        try:
            with MultiAgentSystem(
                args.root, "eval_" + uuid.uuid4().hex, demo=args.demo, auto_confirm=True
            ) as system:
                state = system.run(task["question"])
                row.update(grade(state, task["expected_values"]))
                row["run_id"] = system.run_id
                events = system.store.events()
                usage = [
                    e["payload"].get("usage") or {}
                    for e in events
                    if e["kind"] == "model"
                ]
                row["input_tokens"] = sum(item.get("input_tokens", 0) for item in usage)
                row["output_tokens"] = sum(
                    item.get("output_tokens", 0) for item in usage
                )
                row["tool_calls"] = sum(e["kind"] == "tool_call" for e in events)
                row["uncached_cost_estimate_usd"] = None
                if (
                    args.input_price is not None
                    and args.output_price is not None
                    and not args.demo
                ):
                    row["uncached_cost_estimate_usd"] = (
                        row["input_tokens"] * args.input_price
                        + row["output_tokens"] * args.output_price
                    ) / 1e6
        except Exception as exc:
            row["error"] = str(exc)
        row["elapsed_seconds"] = time.monotonic() - start
        results.append(row)
    report = {
        "mode": "scripted_integration_not_llm_benchmark" if args.demo else "live",
        "task_count": len(results),
        "answer_accuracy": sum(r["answer_correct"] for r in results)
        / max(1, len(results)),
        "task_completion_rate": sum(r["task_completed"] for r in results)
        / max(1, len(results)),
        "results": results,
    }
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
