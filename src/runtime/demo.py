"""Scripted chat decisions for integration checks, NOT an LLM benchmark.

Business tools, including configured embedding and rerank APIs, still execute.
"""

import json
import uuid
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage


class DemoModel:
    def __init__(self, role):
        self.role = role

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        context = json.loads(
            next(
                m.content.removeprefix("Current task state: ")
                for m in messages
                if isinstance(m, HumanMessage)
                and m.content.startswith("Current task state: ")
            )
        )
        results = {}
        last_names = {}
        for message in messages:
            for call in getattr(message, "tool_calls", []):
                last_names[call["id"]] = call["name"]
            if isinstance(message, ToolMessage):
                results[last_names[message.tool_call_id]] = json.loads(message.content)

        def tool(name, **args):
            return AIMessage(
                content="",
                tool_calls=[{"id": uuid.uuid4().hex, "name": name, "args": args}],
            )

        def final(summary, **kwargs):
            return AIMessage(content=json.dumps({"summary": summary, **kwargs}))

        def ref(prefix):
            return next(
                r for r in context["task"]["input_refs"] if r.startswith(prefix)
            )

        role = self.role
        if role == "Hypothesis":
            return final(
                "Compare paid revenue across August and September in east region, attribute changes by channel; produce chart and report."
            )
        if role == "Supervisor":
            completed = [
                t for t in context.get("tasks", []) if t["status"] == "completed"
            ]
            sequence = [
                "Search",
                "SQL",
                "Analysis",
                "Search",
                "SQL",
                "Analysis",
                "Visualization",
                "Report",
            ]
            index = len(completed)
            if index >= len(sequence):
                return final("Required stages complete", next_workflow_step="FINISH")
            next_role = sequence[index]
            refs = context.get("available_refs", [])
            # Supervisor context intentionally contains metadata refs, not full datasets.
            if not refs:
                # Read host snapshot when input refs are not included in the compact overview.
                for message in messages:
                    if isinstance(
                        message, HumanMessage
                    ) and not message.content.startswith("Current task state:"):
                        initial = json.loads(message.content)
                        if "snapshot_ref" in initial:
                            if "get_run_overview" not in results:
                                return tool(
                                    "get_run_overview",
                                    snapshot_ref=initial["snapshot_ref"],
                                )
                            refs = results["get_run_overview"]["snapshot"].get(
                                "available_refs", []
                            )
                            break
            input_refs = []
            if next_role in {"SQL", "Analysis", "Visualization"}:
                prefix = "spec_" if next_role == "SQL" else "dataset_"
                input_refs = [next(r for r in reversed(refs) if r.startswith(prefix))]
            if next_role == "Report":
                input_refs = [
                    r for r in refs if r.startswith(("calculation_", "chart_"))
                ]
            return final(
                "Advance to next task",
                next_workflow_step=next_role,
                current_instruction="channel" if index >= 3 else "overall",
                input_refs=input_refs,
            )
        if role == "Search":
            channel = context["current_instruction"] == "channel"
            for name, args in (
                ("search_datasets", {"query": "支付成交额 地区 渠道 月度经营分析"}),
                ("get_dataset_detail", {"dataset_id": "sales_orders"}),
                (
                    "get_metric_definition",
                    {"dataset_id": "sales_orders", "metric": "payment_gmv"},
                ),
                (
                    "search_dimension_values",
                    {
                        "dataset_id": "sales_orders",
                        "dimension": "region_id",
                        "keyword": "east",
                    },
                ),
            ):
                if name not in results:
                    return tool(name, **args)
                if results[name].get("status") == "error":
                    return final(
                        "Retrieval/semantic lookup failed",
                        status="blocked",
                        suggested_owner="Search",
                    )
            if "validate_query_spec" not in results:
                return tool(
                    "validate_query_spec",
                    spec={
                        "dataset_id": "sales_orders",
                        "semantic_version": "1",
                        "metrics": ["payment_gmv"],
                        "dimensions": ["payment_month", "channel_name"]
                        if channel
                        else ["payment_month"],
                        "filters": {"region_id": "east"},
                        "start": "2026-08-01",
                        "end": "2026-10-01",
                        "time_field": "paid_at",
                    },
                )
            return final(
                "Query specification validated",
                output_refs=[results["validate_query_spec"]["spec_ref"]],
            )
        if role == "SQL":
            if "load_artifact" not in results:
                return tool("load_artifact", artifact_ref=ref("spec_"))
            spec = results["load_artifact"]["content"]["spec"]
            dims = ", ".join(spec["dimensions"])
            sql = f"SELECT {dims}, SUM(paid_amount) AS payment_gmv FROM sales_orders WHERE paid_at >= '2026-08-01' AND paid_at < '2026-10-01' AND region_id = 'east' AND status = 'PAID' GROUP BY {dims} ORDER BY payment_month"
            if "validate_sql" not in results:
                return tool("validate_sql", spec_ref=ref("spec_"), sql=sql)
            if results["validate_sql"].get("status") == "error":
                return final(
                    results["validate_sql"]["error"],
                    status="blocked",
                    suggested_owner="Search",
                )
            if "execute_sql" not in results:
                checked = results["validate_sql"]
                return tool(
                    "execute_sql",
                    sql_ref=checked["sql_ref"],
                    validation_ref=checked["validation_ref"],
                )
            return final(
                "Query executed", output_refs=[results["execute_sql"]["dataset_ref"]]
            )
        if role == "Analysis":
            channel = context["current_instruction"] == "channel"
            name = "calculate_contribution" if channel else "compare_periods"
            if name not in results:
                args = {
                    "dataset_ref": ref("dataset_"),
                    "metric": "payment_gmv",
                    "baseline_period": "2026-08",
                    "current_period": "2026-09",
                }
                if channel:
                    args["dimension"] = "channel_name"
                return tool(name, **args)
            result = results[name]
            value = result["result"]
            findings = [
                {
                    "id": "channel" if channel else "total",
                    "description": "Channel contribution"
                    if channel
                    else "Revenue declined by 20%",
                    "evidence_refs": [result["calculation_ref"]],
                    "values": {"search_contribution": 0.75}
                    if channel
                    else {"growth_rate": value["growth_rate"]},
                }
            ]
            return final(
                "Analysis complete",
                output_refs=[result["calculation_ref"]],
                findings=findings,
                status="success" if channel else "need_more_data",
                data_requests=[]
                if channel
                else [
                    {
                        "id": "channels",
                        "dimensions": ["channel_name"],
                        "metrics": ["payment_gmv"],
                    }
                ],
            )
        if role == "Visualization":
            if "render_chart" not in results:
                return tool(
                    "render_chart",
                    dataset_ref=ref("dataset_"),
                    x="channel_name",
                    y="payment_gmv",
                    title="Paid revenue by channel and month",
                )
            return final(
                "Chart saved", output_refs=[results["render_chart"]["chart_ref"]]
            )
        if role in {"Report", "Refiner"}:
            refs = context.get("available_refs", [])
            evidence = [r for r in refs if r.startswith("calculation_")]
            if "save_report" not in results:
                return tool(
                    "save_report",
                    markdown="# Sales analysis\nRevenue declined by 20%. Search accounts for 75% of the decline.\nNo causal claim is made without traffic or advertising evidence.",
                    evidence_refs=evidence,
                    request_id=f"demo-{role}-{context.get('task', {}).get('id', 'delivery')}",
                )
            return final(
                "Report saved", output_refs=[results["save_report"]["report_ref"]]
            )
        if role == "QualityReview":
            return final("Stage reviewed", verdict="pass")
        if role == "NoteTaker":
            return final(
                "Progress and evidence preserved; see canonical pending requests and open issues.",
                highlight_finding_ids=[
                    f["id"] for f in context.get("verified_findings", [])
                ],
            )
        raise ValueError(role)
