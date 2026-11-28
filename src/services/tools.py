"""One authoritative business tool layer used locally and through MCP."""

from __future__ import annotations

import hashlib
import json
import math
import re

from .analysis import AnalysisService
from .artifacts import ArtifactStore
from .query import QueryService
from .semantic import SemanticCatalog


ROLE_TOOLS = {
    "Hypothesis": {"search_datasets", "get_dataset_detail", "get_metric_definition"},
    "Supervisor": {"get_run_overview", "load_artifact"},
    "Search": {
        "search_datasets",
        "get_dataset_detail",
        "get_metric_definition",
        "search_dimension_values",
        "validate_query_spec",
        "load_artifact",
    },
    "SQL": {"validate_sql", "execute_sql", "load_artifact"},
    "Analysis": {
        "compare_periods",
        "calculate_contribution",
        "execute_python_analysis",
        "load_artifact",
    },
    "Visualization": {"render_chart", "load_artifact"},
    "Report": {"save_report", "check_report_consistency", "load_artifact"},
    "QualityReview": {
        "run_review_checks",
        "get_review_history",
        "load_artifact",
        "get_metric_definition",
    },
    "NoteTaker": {"get_stage_snapshot", "load_artifact"},
    "Refiner": {
        "get_delivery_bundle",
        "save_report",
        "check_report_consistency",
        "load_artifact",
    },
}


class BusinessTools:
    def __init__(self, root, run_id: str, allow_python: bool = False):
        self.store = ArtifactStore(root, run_id)
        self.catalog = SemanticCatalog(root)
        self.query = QueryService(self.store, self.catalog)
        self.analysis = AnalysisService(self.store, allow_python)
        names = set().union(*ROLE_TOOLS.values())
        self.functions = {name: getattr(self, name) for name in names}

    def search_datasets(self, query: str, limit: int = 5) -> dict:
        """Find logical datasets with metadata lexical/dense retrieval."""
        return {"status": "success", "datasets": self.catalog.search(query, limit)}

    def get_dataset_detail(self, dataset_id: str) -> dict:
        """Read approved business fields without exposing trusted physical view SQL."""
        ds = self.catalog.dataset(dataset_id)
        return {
            "status": "success",
            "dataset": {k: v for k, v in ds.items() if k != "view_sql"},
        }

    def get_metric_definition(self, dataset_id: str, metric: str) -> dict:
        """Read a canonical metric formula and business definition."""
        ds = self.catalog.dataset(dataset_id)
        return {
            "status": "success",
            "metric": ds["metrics"][metric],
            "version": str(ds["version"]),
        }

    def search_dimension_values(
        self,
        dataset_id: str,
        dimension: str,
        keyword: str = "",
        offset: int = 0,
        limit: int = 10,
    ) -> dict:
        """Search a high-cardinality dimension without loading the whole value domain."""
        from psycopg import sql

        ds = self.catalog.dataset(dataset_id)
        if (
            dimension not in ds["dimensions"] + ds["filter_fields"]
            or not 0 <= offset <= 10000
        ):
            raise ValueError("Unknown dimension or invalid offset")
        published = self.catalog.document
        if published["snapshot_id"] != ds["snapshot_id"]:
            raise ValueError("Published snapshot changed; repeat dimension lookup")
        with self.catalog.database.connect(
            business_schema=published["business_schema"]
        ) as db:
            rows = db.execute(
                sql.SQL(
                    "SELECT DISTINCT {0} FROM {1} WHERE CAST({0} AS VARCHAR) ILIKE %s ORDER BY 1 LIMIT %s OFFSET %s"
                ).format(sql.Identifier(dimension), sql.Identifier(dataset_id)),
                [f"%{keyword}%", min(50, max(1, limit)), offset],
            ).fetchall()
        return {
            "status": "success",
            "values": [r[0] for r in rows],
            "next_offset": offset + len(rows),
        }

    def validate_query_spec(self, spec: dict) -> dict:
        """Validate Search's specification against the published semantic version."""
        return {"status": "success", "spec_ref": self.query.validate_spec(spec)}

    def validate_sql(self, spec_ref: str, sql: str) -> dict:
        """Validate LLM-authored SQL; this tool never generates SQL."""
        return self.query.validate(spec_ref, sql)

    def execute_sql(self, sql_ref: str, validation_ref: str) -> dict:
        """Execute the exact immutable SQL bound to a current validation receipt."""
        return self.query.execute(sql_ref, validation_ref)

    def load_artifact(
        self,
        artifact_ref: str,
        offset: int = 0,
        limit: int = 5,
        fields: list[str] | None = None,
    ) -> dict:
        """Load a bounded result slice; never accept a filesystem path."""
        value = self.store.get(artifact_ref)
        if offset < 0:
            raise ValueError("Offset must be non-negative")
        if isinstance(value, dict) and "rows" in value:
            if not 0 <= offset <= value["row_count"]:
                raise ValueError("Invalid row offset")
            value = {
                **value,
                "rows": value["rows"][offset : offset + min(100, max(1, limit))],
                "truncated": value["row_count"] > limit,
            }
            if fields:
                if not set(fields) <= set(value["columns"]):
                    raise ValueError("Unknown projected columns")
                value["rows"] = [{k: row[k] for k in fields} for row in value["rows"]]
                value["columns"] = fields
        elif fields and isinstance(value, dict):
            value = {k: value[k] for k in fields}
        if isinstance(value, dict) and "png_base64" in value:
            value = {
                "type": "chart",
                "bytes": len(value["png_base64"]),
                "artifact_ref": artifact_ref,
            }
        encoded = json.dumps(value, ensure_ascii=False, default=str)
        if len(encoded) > 5000:
            end = offset + min(4000, max(256, limit * 256))
            value = {
                "json_text_chunk": encoded[offset:end],
                "next_offset": end if end < len(encoded) else None,
                "total_chars": len(encoded),
            }
        return {"status": "success", "artifact_ref": artifact_ref, "content": value}

    def compare_periods(
        self, dataset_ref: str, metric: str, baseline_period: str, current_period: str
    ) -> dict:
        """Compute a two-period change from full stored data."""
        return self.analysis.compare(
            dataset_ref, metric, baseline_period, current_period
        )

    def calculate_contribution(
        self,
        dataset_ref: str,
        metric: str,
        dimension: str,
        baseline_period: str,
        current_period: str,
    ) -> dict:
        """Compute signed dimension contributions; zero-denominator ratios are null."""
        return self.analysis.contribution(
            dataset_ref, metric, dimension, baseline_period, current_period
        )

    def execute_python_analysis(
        self, input_refs: list[str], code: str, request_id: str
    ) -> dict:
        """Opt-in trusted Python: read inputs/manifest.json, write outputs/result.json."""
        fingerprint = hashlib.sha256(
            json.dumps([input_refs, code]).encode()
        ).hexdigest()
        previous = self.store.receipt(request_id, fingerprint)
        if previous:
            return previous
        result = self.analysis.execute_python(input_refs, code)
        self.store.receipt(request_id, fingerprint, result)
        return result

    def render_chart(self, dataset_ref: str, x: str, y: str, title: str) -> dict:
        """Render a deterministic bar chart directly from stored data."""
        from html import escape

        data = self.store.get(dataset_ref, "dataset")
        if (
            not data["rows"]
            or len(data["rows"]) > 100
            or x not in data["columns"]
            or y not in data["columns"]
        ):
            raise ValueError("Chart requires 1-100 aggregate rows and known columns")
        values = [float(r[y]) for r in data["rows"]]
        if any(not math.isfinite(v) or v < 0 for v in values):
            raise ValueError(
                "This deterministic bar renderer accepts finite non-negative values"
            )
        maximum = max(values) or 1
        width, height = max(720, len(values) * 130), 500
        step = (width - 100) / len(values)
        pieces = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            '<rect width="100%" height="100%" fill="white"/>',
            f'<text x="50" y="32" font-size="20">{escape(title)}</text>',
            f'<text x="50" y="58" font-size="13">Metric: {escape(y)}; source: {escape(dataset_ref)}</text>',
            '<path d="M50 80 V400 H700" fill="none" stroke="#333"/>',
        ]
        for index, (row, value) in enumerate(zip(data["rows"], values)):
            left, bar_height = 65 + index * step, value / maximum * 280
            label = str(row[x])
            if x != "payment_month" and "payment_month" in row:
                label += " " + str(row["payment_month"])
            pieces += [
                f'<rect x="{left:.1f}" y="{400 - bar_height:.1f}" width="{step * 0.65:.1f}" height="{bar_height:.1f}" fill="#2563eb"/>',
                f'<text x="{left:.1f}" y="{390 - bar_height:.1f}" font-size="13">{value:g}</text>',
                f'<text x="{left:.1f}" y="425" font-size="11">{escape(label)}</text>',
            ]
        pieces.append("</svg>")
        ref = self.store.put(
            "chart",
            {"title": title, "x": x, "y": y, "svg": "".join(pieces)},
            [dataset_ref],
        )
        return {"status": "success", "chart_ref": ref}

    def save_report(
        self, markdown: str, evidence_refs: list[str], request_id: str
    ) -> dict:
        """Save immutable report with evidence lineage; review is a separate operation."""
        if not evidence_refs or len(markdown) > 50000:
            raise ValueError("Report requires evidence and bounded content")
        fingerprint = hashlib.sha256(
            json.dumps([markdown, evidence_refs]).encode()
        ).hexdigest()
        previous = self.store.receipt(request_id, fingerprint)
        if previous:
            return previous
        ref = self.store.put(
            "report",
            {"markdown": markdown, "evidence_refs": evidence_refs},
            evidence_refs,
        )
        response = {"status": "success", "report_ref": ref}
        self.store.receipt(request_id, fingerprint, response)
        return response

    def check_report_consistency(self, report_ref: str) -> dict:
        """Conservatively flag unsupported numeric claims; not a semantic proof."""
        report = self.store.get(report_ref, "report")
        allowed = set()

        def collect(value):
            if isinstance(value, bool):
                return
            if isinstance(value, (int, float)) and math.isfinite(value):
                allowed.add(round(float(value), 6))
                allowed.add(round(float(value) * 100, 6))
                allowed.add(round(abs(float(value)), 6))
                allowed.add(round(abs(float(value)) * 100, 6))
            elif isinstance(value, dict):
                for item in value.values():
                    collect(item)
            elif isinstance(value, list):
                for item in value:
                    collect(item)

        for ref in report["evidence_refs"]:
            collect(self.store.get(ref))
        text = re.sub(r"(?m)^\s*\d+\.\s+", "", report["markdown"])
        text = re.sub(r"\b\d{4}-\d{2}(?:-\d{2})?\b", "", text)
        claims = [
            float(v) for v in re.findall(r"(?<![A-Za-z_0-9])[-+]?\d+(?:\.\d+)?", text)
        ]
        unsupported = [v for v in claims if round(v, 6) not in allowed]
        return {
            "status": "success",
            "passed": not unsupported,
            "unsupported_numbers": unsupported,
        }

    def run_review_checks(
        self, output_refs: list[str], findings: list[dict] | None = None
    ) -> dict:
        """Check scope, lineage and numeric report claims for the current output."""
        issues = []
        for ref in output_refs:
            try:
                self.store.get(ref)
                if (
                    ref.startswith("report_")
                    and not self.check_report_consistency(ref)["passed"]
                ):
                    issues.append("Unsupported report numbers")
            except (ValueError, PermissionError) as exc:
                issues.append(str(exc))
        for finding in findings or []:
            evidence = []

            def numbers(value):
                if isinstance(value, bool):
                    return
                if isinstance(value, (int, float)):
                    evidence.append(float(value))
                elif isinstance(value, dict):
                    for item in value.values():
                        numbers(item)
                elif isinstance(value, list):
                    for item in value:
                        numbers(item)

            try:
                for ref in finding.get("evidence_refs", []):
                    numbers(self.store.get(ref))
                for value in finding.get("values", {}).values():
                    if not any(
                        math.isclose(value, n, rel_tol=1e-8, abs_tol=1e-8)
                        for n in evidence
                    ):
                        issues.append("Finding value is unsupported by its evidence")
            except (ValueError, PermissionError) as exc:
                issues.append(str(exc))
        return {"status": "success", "passed": not issues, "issues": issues}

    def get_review_history(self) -> dict:
        """Return a bounded run-scoped audit history."""
        events = [e for e in self.store.events() if e["kind"] == "review"]
        return {"status": "success", "reviews": events[-10:]}

    def get_stage_snapshot(self, snapshot_ref: str) -> dict:
        """Read an immutable host-authored state snapshot."""
        return {
            "status": "success",
            "snapshot": self.store.get(snapshot_ref, "snapshot"),
        }

    def get_run_overview(self, snapshot_ref: str) -> dict:
        """Read the host's current task overview."""
        return self.get_stage_snapshot(snapshot_ref)

    def get_delivery_bundle(self, artifact_refs: list[str]) -> dict:
        """Read delivery metadata for explicit references, not directory globbing."""
        return {
            "status": "success",
            "artifacts": [self.load_artifact(ref) for ref in artifact_refs[-10:]],
        }

    def dispatch(self, name: str, arguments: dict) -> dict:
        try:
            if name not in self.functions:
                raise PermissionError("Unknown business tool")
            result = self.functions[name](**arguments)
            self.store.event(
                "tool", {"name": name, "arguments": arguments, "result": result}
            )
            return result
        except Exception as exc:
            result = {
                "status": "error",
                "error_type": type(exc).__name__,
                "error": str(exc),
            }
            self.store.event("tool_error", {"name": name, "result": result})
            return result
