"""Additional deterministic business SQL checks; not a learned-model benchmark."""

from pathlib import Path
import copy
import json
import math
import yaml
from src.services.tools import BusinessTools
from src.services.semantic import prepare


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Seven deterministic backend business acceptance checks"
    )
    parser.add_argument("--root", type=Path, default=Path("data/research"))
    parser.add_argument(
        "--output-dir", type=Path, default=Path("data/business-acceptance")
    )
    args = parser.parse_args()
    DATA_ROOT = args.root
    OUTPUT = args.output_dir
    OUTPUT.mkdir(parents=True, exist_ok=True)
    tools = BusinessTools(DATA_ROOT, "business_acceptance")
    base_spec = {
        "dataset_id": "sales_orders",
        "semantic_version": "1",
        "metrics": ["payment_gmv"],
        "dimensions": ["payment_month"],
        "filters": {"region_id": "east"},
        "start": "2026-08-01",
        "end": "2026-10-01",
        "time_field": "paid_at",
    }
    suffix = "FROM sales_orders WHERE paid_at >= '2026-08-01' AND paid_at < '2026-10-01' AND region_id = 'east' AND status = 'PAID'"
    cases = [
        (
            "monthly_paid_revenue",
            {},
            "SELECT payment_month, SUM(paid_amount) AS payment_gmv "
            + suffix
            + " GROUP BY payment_month ORDER BY payment_month",
            [
                {"payment_month": "2026-08", "payment_gmv": 2000},
                {"payment_month": "2026-09", "payment_gmv": 1600},
            ],
        ),
        (
            "monthly_paid_order_count",
            {"metrics": ["paid_order_count"]},
            "SELECT payment_month, COUNT(DISTINCT order_id) AS paid_order_count "
            + suffix
            + " GROUP BY payment_month ORDER BY payment_month",
            [
                {"payment_month": "2026-08", "paid_order_count": 4},
                {"payment_month": "2026-09", "paid_order_count": 4},
            ],
        ),
        (
            "monthly_average_order_value",
            {"metrics": ["average_order_value"]},
            "SELECT payment_month, SUM(paid_amount) / NULLIF(COUNT(DISTINCT order_id), 0) AS average_order_value "
            + suffix
            + " GROUP BY payment_month ORDER BY payment_month",
            [
                {"payment_month": "2026-08", "average_order_value": 500},
                {"payment_month": "2026-09", "average_order_value": 400},
            ],
        ),
        (
            "channel_revenue",
            {"dimensions": ["channel_name"]},
            "SELECT channel_name, SUM(paid_amount) AS payment_gmv "
            + suffix
            + " GROUP BY channel_name ORDER BY channel_name",
            [
                {"channel_name": "Live", "payment_gmv": 1900},
                {"channel_name": "Search", "payment_gmv": 1700},
            ],
        ),
        (
            "empty_region",
            {"filters": {"region_id": "west"}},
            (
                "SELECT payment_month, SUM(paid_amount) AS payment_gmv "
                + suffix
                + " GROUP BY payment_month ORDER BY payment_month"
            ).replace("region_id = 'east'", "region_id = 'west'"),
            [],
        ),
        (
            "september_paid_count",
            {"metrics": ["paid_order_count"], "dimensions": [], "start": "2026-09-01"},
            "SELECT COUNT(DISTINCT order_id) AS paid_order_count "
            + suffix.replace("2026-08-01", "2026-09-01"),
            [{"paid_order_count": 4}],
        ),
    ]

    def equivalent(actual, expected):
        if len(actual) != len(expected):
            return False
        for a, e in zip(actual, expected):
            if set(a) != set(e):
                return False
            for k, v in e.items():
                if isinstance(v, (int, float)):
                    if not math.isclose(float(a[k]), v, rel_tol=1e-9, abs_tol=1e-8):
                        return False
                elif a[k] != v:
                    return False
        return True

    rows = []
    for name, change, query, expected in cases:
        record = {"case": name, "expected": expected, "handwritten_sql": query}
        try:
            spec = copy.deepcopy(base_spec)
            spec.update(change)
            ref = tools.validate_query_spec(spec)["spec_ref"]
            checked = tools.validate_sql(ref, query)
            actual = tools.execute_sql(checked["sql_ref"], checked["validation_ref"])[
                "preview"
            ]
            record.update(actual=actual, passed=equivalent(actual, expected))
        except Exception as exc:
            record.update(passed=False, error=type(exc).__name__ + ": " + str(exc))
        rows.append(record)

    # Verify preparation rejects a 1:N fanout introduced by duplicate dimension keys.
    source = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load(
        (source / "config/semantic/sales.yaml").read_text(encoding="utf-8")
    )
    scratch = OUTPUT / "duplicate_dimension_probe"
    scratch.mkdir(exist_ok=True)
    (scratch / "channels.csv").write_text(
        "channel_id,channel_name\nC1,Search\nC1,Search_duplicate\nC2,Live\n",
        encoding="utf-8",
    )
    cfg["tables"]["orders"] = str(source / "examples/orders.csv")
    cfg["tables"]["channels"] = str(scratch / "channels.csv")
    (scratch / "sales.yaml").write_text(
        yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8"
    )
    old_snapshot = tools.catalog.document["snapshot_id"]
    try:
        prepare(scratch / "sales.yaml", DATA_ROOT)
        duplicate = {
            "case": "duplicate_dimension_key_rejected",
            "passed": False,
            "unexpected": "published duplicate keys",
        }
    except ValueError as exc:
        current = tools.catalog.document["snapshot_id"]
        duplicate = {
            "case": "duplicate_dimension_key_rejected",
            "passed": current == old_snapshot,
            "error": str(exc),
            "previous_snapshot_retained": current == old_snapshot,
        }
    rows.append(duplicate)
    REPORT = {
        "mode": "handwritten_SQL_business_acceptance_not_model_accuracy",
        "case_count": len(rows),
        "passed": sum(r["passed"] for r in rows),
        "cases": rows,
    }
    (OUTPUT / "business_acceptance.json").write_text(
        json.dumps(REPORT, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    print(json.dumps(REPORT, ensure_ascii=True, default=str), flush=True)


if __name__ == "__main__":
    main()
