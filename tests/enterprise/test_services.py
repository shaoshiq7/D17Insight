import pytest
from src.services.artifacts import ArtifactStore


def dataset(tools, spec, sql):
    ref = tools.validate_query_spec(spec)["spec_ref"]
    context = tools.store.get(ref, "spec")["semantic_context"]
    assert context["metrics"]["payment_gmv"]["sql"] == "SUM(paid_amount)"
    assert context["sql_dialect"] == "postgres"
    assert "view_sql" not in context
    checked = tools.validate_sql(ref, sql)
    return tools.execute_sql(checked["sql_ref"], checked["validation_ref"])


def test_query_and_fixed_math(tools, spec, sql):
    result = dataset(tools, spec, sql)
    assert [float(r["payment_gmv"]) for r in result["preview"]] == [2000, 1600]
    compared = tools.compare_periods(
        result["dataset_ref"], "payment_gmv", "2026-08", "2026-09"
    )
    assert compared["result"]["growth_rate"] == -0.2
    assert (
        tools.store.get(compared["calculation_ref"], "calculation")["method"]
        == "compare_periods"
    )


@pytest.mark.parametrize(
    "change",
    [
        lambda sql: "DROP TABLE orders",
        lambda sql: sql + "; SELECT 1",
        lambda sql: sql.replace("sales_orders", "orders"),
        lambda sql: sql.replace("paid_at >=", "created_at >="),
        lambda sql: sql.replace("SUM(paid_amount)", "SUM(paid_amount)*2"),
        lambda sql: sql.replace("status = 'PAID'", "status = 'PENDING'"),
        lambda sql: sql.replace("region_id = 'east'", "region_id = 'east' OR 1=1"),
        lambda sql: sql.replace(
            "FROM sales_orders", "FROM read_csv_auto('secret.csv')"
        ),
        lambda sql: sql.replace(
            "FROM sales_orders", "FROM sales_orders JOIN orders USING(order_id)"
        ),
        lambda sql: sql.replace(
            "FROM sales_orders", "FROM (SELECT * FROM sales_orders)"
        ),
        lambda sql: sql + " LIMIT 10001",
    ],
)
def test_fail_closed_sql(tools, spec, sql, change):
    ref = tools.validate_query_spec(spec)["spec_ref"]
    with pytest.raises((ValueError, Exception)):
        tools.validate_sql(ref, change(sql))


def test_bad_semantic_time_is_upstream(tools, spec):
    with pytest.raises(ValueError, match="upstream_spec_error"):
        tools.validate_query_spec({**spec, "time_field": "created_at"})


def test_foreign_run_and_transitive_invalidation(unit_tools):
    tools = unit_tools
    first = tools.store.put("dataset", {"rows": []})
    second = tools.store.put("calculation", {"value": 3}, [first])
    foreign = ArtifactStore(tools.store.root, "another-run")
    with pytest.raises(PermissionError):
        foreign.get(first)
    tools.store.invalidate(first)
    with pytest.raises(ValueError):
        tools.store.get(second)


def test_validation_receipt_bound_to_sql(tools, spec, sql):
    ref = tools.validate_query_spec(spec)["spec_ref"]
    a, b = tools.validate_sql(ref, sql), tools.validate_sql(ref, sql)
    with pytest.raises(ValueError):
        tools.execute_sql(a["sql_ref"], b["validation_ref"])


def test_generated_python_and_replay(tools, spec, sql):
    ref = dataset(tools, spec, sql)["dataset_ref"]
    code = 'import json\nfrom pathlib import Path\nm=json.loads(Path("inputs/manifest.json").read_text())\np=json.loads(Path(next(iter(m.values()))).read_text())\nPath("outputs/result.json").write_text(json.dumps({"rows": len(p["rows"])}))\n'
    first = tools.execute_python_analysis([ref], code, "python-request")
    assert first["result"] == {"rows": 2}
    assert tools.execute_python_analysis([ref], code, "python-request") == first
    with pytest.raises(ValueError):
        tools.execute_python_analysis([ref], code + "\nprint(1)", "python-request")


def test_python_disabled_by_default(unit_tools):
    tools = unit_tools
    from src.services.analysis import AnalysisService

    with pytest.raises(PermissionError):
        AnalysisService(tools.store).execute_python([], "print(1)")


def test_python_error_not_success(unit_tools):
    tools = unit_tools
    result = tools.execute_python_analysis(
        [], "raise ValueError('intentional')", "bad-code"
    )
    assert result["status"] == "error"
    assert result["error_type"] == "execution_failed"


def test_python_timeout(unit_tools):
    tools = unit_tools
    result = tools.analysis.execute_python([], "while True:\n    pass", timeout=1)
    assert result["status"] == "error" and result["error_type"] == "timeout"


def test_python_missing_output(unit_tools):
    tools = unit_tools
    with pytest.raises(ValueError, match="Missing"):
        tools.analysis.execute_python([], 'print("No result file")')


def test_approved_query_rejected_after_snapshot_change(tools, spec, sql):
    ref = tools.validate_query_spec(spec)["spec_ref"]
    checked = tools.validate_sql(ref, sql)
    from psycopg import sql as pgsql

    settings = tools.catalog.database
    with settings.connect(readonly=False) as db:
        db.execute(
            pgsql.SQL("DELETE FROM {} WHERE catalog_id=%s").format(
                settings.table("catalog_publications")
            ),
            (tools.catalog.catalog_id,),
        )
    with pytest.raises(ValueError, match="snapshot"):
        tools.execute_sql(checked["sql_ref"], checked["validation_ref"])


def test_report_checks_numeric_claims(tools, spec, sql):
    ref = dataset(tools, spec, sql)["dataset_ref"]
    calc = tools.compare_periods(ref, "payment_gmv", "2026-08", "2026-09")[
        "calculation_ref"
    ]
    good = tools.save_report("Revenue fell 20%.", [calc], "good")["report_ref"]
    bad = tools.save_report("Revenue fell 25%.", [calc], "bad")["report_ref"]
    assert tools.check_report_consistency(good)["passed"]
    assert not tools.check_report_consistency(bad)["passed"]


def test_dimension_candidates_and_catalog(tools):
    assert tools.search_datasets("成交额")["datasets"][0]["id"] == "sales_orders"
    assert tools.search_dimension_values("sales_orders", "channel_name", "Sea")[
        "values"
    ] == ["Search"]
    assert "view_sql" not in tools.get_dataset_detail("sales_orders")["dataset"]
