"""Validate LLM-authored PostgreSQL SELECT against authoritative semantic tables."""

from __future__ import annotations
from datetime import date
from typing import TYPE_CHECKING
import sqlglot
from sqlglot import exp
from psycopg import sql as pgsql
from ..core.contracts import QuerySpec
from .artifacts import ArtifactStore

if TYPE_CHECKING:
    from .semantic import SemanticCatalog


def validate_spec_definition(spec: dict, ds: dict) -> QuerySpec:
    spec = QuerySpec.model_validate(spec)
    if (
        spec.dataset_id != ds["id"]
        or spec.semantic_version != str(ds["version"])
        or spec.time_field != ds["time_field"]
    ):
        raise ValueError("upstream_spec_error: version or time definition conflicts")
    if not set(spec.metrics) <= ds["metrics"].keys() or not set(spec.dimensions) <= set(
        ds["dimensions"]
    ):
        raise ValueError("upstream_spec_error: unknown metric or dimension")
    if not set(spec.filters) <= set(ds["filter_fields"]):
        raise ValueError("upstream_spec_error: unsupported filter")
    if any(
        k in spec.filters and spec.filters[k] != v
        for k, v in ds.get("required_filters", {}).items()
    ):
        raise ValueError("upstream_spec_error: mandatory business filter conflicts")
    if date.fromisoformat(spec.start) >= date.fromisoformat(spec.end):
        raise ValueError("upstream_spec_error: invalid period")
    if any(
        not isinstance(value, (str, int, float, bool))
        for value in spec.filters.values()
    ):
        raise ValueError("Filters must use scalar equality values")
    for name, value in spec.filters.items():
        constraint = ds.get("field_constraints", {}).get(name, {})
        expected_type = {
            "string": str,
            "integer": int,
            "number": (int, float),
            "boolean": bool,
        }.get(constraint.get("type"))
        if expected_type and (
            not isinstance(value, expected_type)
            or isinstance(value, bool)
            and constraint.get("type") in {"integer", "number"}
        ):
            raise ValueError(
                "upstream_spec_error: filter type violates field constraint"
            )
        if "allowed_values" in constraint and value not in constraint["allowed_values"]:
            raise ValueError(
                "upstream_spec_error: filter value violates field constraint"
            )
    return spec


def validate_sql_tree(spec: QuerySpec, ds: dict, sql: str):
    statements = sqlglot.parse(sql, read="postgres")
    if len(statements) != 1 or not isinstance(statements[0], exp.Select):
        raise ValueError("Exactly one SELECT is permitted")
    tree = statements[0]
    forbidden = (exp.Subquery, exp.Join, exp.CTE, exp.Window, exp.Star, exp.Into)
    if any(isinstance(node, forbidden) for node in tree.walk()):
        raise ValueError(
            "Joins, nested queries, wildcards and writes are not permitted"
        )
    allowed_args = {"expressions", "from_", "where", "group", "order", "limit"}
    if any(value and key not in allowed_args for key, value in tree.args.items()):
        raise ValueError("Unsupported SELECT clause")
    tables = list(tree.find_all(exp.Table))
    if (
        len(tables) != 1
        or tables[0].name != spec.dataset_id
        or tables[0].db
        or tables[0].catalog
        or tables[0].alias
    ):
        raise ValueError("Only the approved logical view is accessible")
    normalize = lambda node: node.sql(dialect="postgres", normalize=True)
    expected = {
        normalize(sqlglot.parse_one(d, read="postgres")) for d in spec.dimensions
    }
    expected |= {
        normalize(
            sqlglot.parse_one(f"{ds['metrics'][m]['sql']} AS {m}", read="postgres")
        )
        for m in spec.metrics
    }
    actual = [normalize(item) for item in tree.expressions]
    if len(actual) != len(expected) or set(actual) != expected:
        raise ValueError("Projection or metric expression conflicts with specification")
    group = tree.args.get("group")
    if {normalize(x) for x in (group.expressions if group else [])} != set(
        spec.dimensions
    ):
        raise ValueError("Grouping conflicts with specification")
    conditions = {
        normalize(
            exp.GTE(
                this=exp.column(spec.time_field), expression=exp.convert(spec.start)
            )
        ),
        normalize(
            exp.LT(this=exp.column(spec.time_field), expression=exp.convert(spec.end))
        ),
    }
    filters = {**ds.get("required_filters", {}), **spec.filters}
    if any(
        k in spec.filters and spec.filters[k] != v
        for k, v in ds.get("required_filters", {}).items()
    ):
        raise ValueError("Mandatory business filter cannot be overridden")
    conditions |= {
        normalize(exp.EQ(this=exp.column(k), expression=exp.convert(v)))
        for k, v in filters.items()
    }
    where = tree.args.get("where")

    def flatten(node):
        if isinstance(node, exp.And):
            return flatten(node.this) + flatten(node.expression)
        return [normalize(node)]

    if not where or set(flatten(where.this)) != conditions:
        raise ValueError("Time range or filters conflict with specification")
    for ordered in tree.args.get("order").expressions if tree.args.get("order") else []:
        if not isinstance(ordered.this, exp.Column) or ordered.this.name not in set(
            spec.metrics + spec.dimensions
        ):
            raise ValueError("Unsupported ordering")
    limit = tree.args.get("limit")
    if limit and (
        not isinstance(limit.expression, exp.Literal)
        or limit.expression.is_string
        or not 1 <= int(limit.expression.this) <= 10000
    ):
        raise ValueError("Limit must be between 1 and 10000")
    return tree


class QueryService:
    """Only an exact, validated SQL artifact can reach a read-only PG transaction."""

    def __init__(self, store: ArtifactStore, catalog: SemanticCatalog):
        self.store, self.catalog = store, catalog

    def validate_spec(self, spec: dict) -> str:
        proposed = QuerySpec.model_validate(spec)
        ds = self.catalog.dataset(proposed.dataset_id)
        checked = validate_spec_definition(proposed.model_dump(), ds)
        return self.store.put(
            "spec",
            {
                "spec": checked.model_dump(),
                "snapshot_id": ds["snapshot_id"],
                # SQL can load canonical formulas without broadening its tool permissions.
                # These values come from PostgreSQL, never model-authored RAG text.
                "semantic_context": {
                    "sql_dialect": "postgres",
                    "fields": ds["fields"],
                    "metrics": {m: ds["metrics"][m] for m in checked.metrics},
                    "required_filters": ds.get("required_filters", {}),
                    "field_constraints": ds.get("field_constraints", {}),
                },
            },
        )

    def validate(self, spec_ref: str, sql: str) -> dict:
        record = self.store.get(spec_ref, "spec")
        spec = QuerySpec.model_validate(record["spec"])
        ds = self.catalog.dataset(spec.dataset_id)
        if record["snapshot_id"] != ds["snapshot_id"]:
            raise ValueError("upstream_spec_error: stale snapshot")
        validate_spec_definition(spec.model_dump(), ds)
        tree = validate_sql_tree(spec, ds, sql)
        sql_ref = self.store.put(
            "sql",
            {"sql": tree.sql(dialect="postgres"), "spec_ref": spec_ref},
            [spec_ref],
        )
        validation_ref = self.store.put(
            "validation",
            {"sql_ref": sql_ref, "snapshot_id": ds["snapshot_id"]},
            [sql_ref],
        )
        return {
            "status": "success",
            "sql_ref": sql_ref,
            "validation_ref": validation_ref,
        }

    def execute(self, sql_ref: str, validation_ref: str) -> dict:
        checked = self.store.get(validation_ref, "validation")
        sql_record = self.store.get(sql_ref, "sql")
        published = self.catalog.document
        if (
            checked["sql_ref"] != sql_ref
            or checked["snapshot_id"] != published["snapshot_id"]
        ):
            raise ValueError("Validation does not match SQL or current snapshot")
        settings = self.catalog.database
        with settings.connect(business_schema=published["business_schema"]) as db:
            # Check publication inside the same repeatable-read query transaction.
            active = db.execute(
                pgsql.SQL("SELECT snapshot_id FROM {} WHERE catalog_id=%s").format(
                    settings.table("catalog_publications")
                ),
                (self.catalog.catalog_id,),
            ).fetchone()
            if not active or active[0] != checked["snapshot_id"]:
                raise ValueError("Published snapshot changed before execution")
            # Named cursor bounds transfer and client memory, not only final JSON size.
            with db.cursor(name="datagen_query") as cursor:
                cursor.execute(sql_record["sql"])
                rows = cursor.fetchmany(10001)
                columns = [c.name for c in cursor.description]
            if len(rows) > 10000:
                raise ValueError("Result exceeds row budget; refine SQL")
        payload = {
            "columns": columns,
            "rows": [dict(zip(columns, row)) for row in rows],
            "row_count": len(rows),
            "spec_ref": sql_record["spec_ref"],
            "snapshot_id": checked["snapshot_id"],
        }
        ref = self.store.put("dataset", payload, [validation_ref])
        return {
            "status": "success" if rows else "empty",
            "dataset_ref": ref,
            "row_count": len(rows),
            "preview": payload["rows"][:5],
            "truncated": False,
        }
