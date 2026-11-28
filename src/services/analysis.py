"""Deterministic analytics and an explicitly limited local Python executor."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import uuid

from .artifacts import ArtifactStore


class AnalysisService:
    def __init__(self, store: ArtifactStore, allow_python: bool = False):
        self.store, self.allow_python = store, allow_python

    def compare(
        self, dataset_ref: str, metric: str, baseline_period: str, current_period: str
    ) -> dict:
        data = self.store.get(dataset_ref, "dataset")
        rows = data["rows"]

        def amount(period):
            matches = [r for r in rows if str(r.get("payment_month", "")) == period]
            if len(matches) != 1:
                raise ValueError(
                    "Period comparison requires exactly one aggregate row per period"
                )
            return float(matches[0][metric])

        baseline, current = amount(baseline_period), amount(current_period)
        values = {
            "baseline": baseline,
            "current": current,
            "change": current - baseline,
            "growth_rate": None if baseline == 0 else (current - baseline) / baseline,
        }
        return self.save(values, [dataset_ref], "compare_periods")

    def contribution(
        self,
        dataset_ref: str,
        metric: str,
        dimension: str,
        baseline_period: str,
        current_period: str,
    ) -> dict:
        rows = self.store.get(dataset_ref, "dataset")["rows"]
        periods = {}
        for row in rows:
            key, period = str(row[dimension]), str(row["payment_month"])
            if period not in (baseline_period, current_period):
                continue
            if (key, period) in periods:
                raise ValueError("Contribution requires unique dimension-period rows")
            periods[key, period] = float(row[metric])
        keys = sorted({key for key, _ in periods})
        deltas = {
            key: periods.get((key, baseline_period), 0)
            - periods.get((key, current_period), 0)
            for key in keys
        }
        total = sum(deltas.values())
        values = {
            "total_decline": total,
            "contributions": [
                {
                    "dimension": key,
                    "decline": value,
                    "contribution": None if total == 0 else value / total,
                }
                for key, value in deltas.items()
            ],
        }
        return self.save(values, [dataset_ref], "calculate_contribution")

    def save(self, values: dict, parents: list[str], method: str) -> dict:
        ref = self.store.put(
            "calculation", {"values": values, "method": method}, parents
        )
        return {"status": "success", "calculation_ref": ref, "result": values}

    def execute_python(
        self, input_refs: list[str], code: str, timeout: int = 20
    ) -> dict:
        """Opt-in trusted-code subprocess, NOT an OS/container security sandbox."""
        if not self.allow_python:
            raise PermissionError(
                "Generated Python is disabled; enable only in a trusted or isolated environment"
            )
        if not 1 <= timeout <= 60 or len(code) > 50000:
            raise ValueError("Invalid execution limits")
        tree = ast.parse(code)
        allowed_imports = {
            "json",
            "csv",
            "math",
            "statistics",
            "numpy",
            "pandas",
            "scipy",
            "matplotlib",
            "pathlib",
        }
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                modules = (
                    [a.name for a in node.names]
                    if isinstance(node, ast.Import)
                    else [node.module or ""]
                )
                if any(m.split(".")[0] not in allowed_imports for m in modules):
                    raise ValueError("Import outside analysis allowlist")
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in {"eval", "exec", "compile", "__import__"}
            ):
                raise ValueError("Dynamic evaluation is prohibited")
            if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                raise ValueError("Dunder attribute access is prohibited")
        job = self.store.root / "jobs" / uuid.uuid4().hex
        (job / "inputs").mkdir(parents=True)
        (job / "outputs").mkdir()
        manifest = {}
        for index, ref in enumerate(input_refs):
            payload = self.store.get(ref, "dataset")
            name = f"inputs/data_{index}.json"
            (job / name).write_text(json.dumps(payload, default=str), encoding="utf-8")
            manifest[ref] = name
        (job / "inputs/manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        (job / "analysis.py").write_text(code, encoding="utf-8")
        code_ref = self.store.put(
            "code", {"code": code, "input_refs": input_refs}, input_refs
        )
        env = {
            k: v
            for k, v in os.environ.items()
            if k in {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "PATH"}
        }
        env.update({"PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"})
        # Files bound log memory; production OS isolation must additionally bound disk and descendants.
        with (
            (job / "stdout.log").open("w", encoding="utf-8") as out,
            (job / "stderr.log").open("w", encoding="utf-8") as err,
        ):
            try:
                done = subprocess.run(
                    [sys.executable, "-I", "analysis.py"],
                    cwd=job,
                    env=env,
                    stdout=out,
                    stderr=err,
                    timeout=timeout,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return {
                    "status": "error",
                    "error_type": "timeout",
                    "code_ref": code_ref,
                }
        logs = {
            name: (job / name).read_text(encoding="utf-8", errors="replace")[:10000]
            for name in ("stdout.log", "stderr.log")
        }
        log_ref = self.store.put("log", logs, [code_ref])
        if done.returncode:
            return {
                "status": "error",
                "error_type": "execution_failed",
                "log_ref": log_ref,
                "code_ref": code_ref,
            }
        result_path = (job / "outputs/result.json").resolve()
        result_path.relative_to(job.resolve())
        if not result_path.is_file() or result_path.stat().st_size > 100000:
            raise ValueError("Missing or oversized outputs/result.json")
        result = json.loads(
            result_path.read_text(encoding="utf-8"),
            parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)),
        )
        if not isinstance(result, dict):
            raise ValueError("Python result must be an object")
        response = self.save(
            result, [code_ref, log_ref, *input_refs], "generated_python"
        )
        images = []
        for image in (job / "outputs").glob("*.png"):
            image.resolve().relative_to(job.resolve())
            if image.stat().st_size > 5_000_000:
                raise ValueError("Chart file too large")
            import base64

            images.append(
                self.store.put(
                    "chart",
                    {"png_base64": base64.b64encode(image.read_bytes()).decode()},
                    [response["calculation_ref"]],
                )
            )
        return {
            **response,
            "code_ref": code_ref,
            "log_ref": log_ref,
            "chart_refs": images,
        }
