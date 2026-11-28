"""Host-owned state transitions, review decisions and advisory note commits."""

from __future__ import annotations

import uuid
from langchain_core.messages import AIMessage, HumanMessage

from .contracts import AgentOutput, WORKERS


def as_dict(state):
    return state.model_dump() if hasattr(state, "model_dump") else dict(state)


def execute(state, harness, role):
    """Normalize recoverable role failures without treating them as success."""
    try:
        if getattr(harness, "agents", None):
            return harness.agents[role].invoke(state)
        return harness.run(role, state)
    except Exception as exc:
        harness.store.event("agent_error", {"role": role, "error": str(exc)})
        return AgentOutput(status="failed", summary=str(exc), issues=[str(exc)])


def worker_node(state, harness, role):
    s = as_dict(state)
    task = dict(s["current_task"])
    task["attempt"] = task.get("attempt", 0) + 1
    task["status"] = "running"
    s["current_task"] = task
    s["invocation_reason"] = "revision" if task["attempt"] > 1 else "new_task"
    if task["attempt"] > harness.policy.max_task_attempts:
        output = AgentOutput(status="failed", summary="Task attempt budget exhausted")
    else:
        output = execute(s, harness, role)
    tasks = [task if t["id"] == task["id"] else t for t in s["tasks"]]
    return {
        "current_task": task,
        "tasks": tasks,
        "last_output": output.model_dump(),
        "review_target": role,
        "current_review": {},
        "last_active_agent": role,
        "step_count": s["step_count"] + 1,
        "state_revision": s["state_revision"] + 1,
        "messages": [AIMessage(content=output.summary, name=role)],
    }


def supervisor_node(state, harness):
    s = as_dict(state)
    if s["step_count"] >= harness.policy.max_nodes:
        return {"next_workflow_step": "FINISH", "task_status": "partial"}
    output = execute(s, harness, "Supervisor")
    if output.status != "success":
        return {
            "next_workflow_step": "FINISH",
            "task_status": "partial",
            "failure_history": s["failure_history"]
            + [{"role": "Supervisor", "error": output.summary}],
        }
    if output.next_workflow_step == "FINISH":
        satisfied = (
            bool(s["delivery_ref"])
            and not s["open_issues"]
            and not any(r.get("status") != "fulfilled" for r in s["data_requests"])
            and all(
                any(
                    t["role"] == role and t["status"] == "completed" for t in s["tasks"]
                )
                for role in s["required_roles"]
            )
            and not any(
                t["status"] in {"pending", "running", "blocked", "failed"}
                for t in s["tasks"]
            )
        )
        return {
            "next_workflow_step": "FINISH",
            "task_status": "completed" if satisfied else "partial",
        }
    role = output.next_workflow_step
    if role not in WORKERS or any(
        ref not in s["artifact_refs"] for ref in output.input_refs
    ):
        return {
            "next_workflow_step": "",
            "step_count": s["step_count"] + 1,
            "open_issues": s["open_issues"]
            + [
                {"owner": "Supervisor", "message": "Invalid route or unavailable input"}
            ],
        }
    if role == "SQL" and (
        not any(r.startswith("spec_") for r in output.input_refs)
        or any(i.get("owner") == "Search" for i in s["open_issues"])
    ):
        repair = {
            "id": uuid.uuid4().hex,
            "role": "Search",
            "instruction": "Repair specification",
            "input_refs": [],
            "attempt": 0,
            "status": "pending",
        }
        return {
            "next_workflow_step": "Search",
            "current_instruction": "Resolve semantic specification issues before SQL",
            "current_task": repair,
            "tasks": s["tasks"] + [repair],
            "step_count": s["step_count"] + 1,
        }
    if role in {"Analysis", "Visualization"} and not any(
        r.startswith("dataset_") for r in output.input_refs
    ):
        return {
            "next_workflow_step": "",
            "step_count": s["step_count"] + 1,
            "open_issues": s["open_issues"]
            + [{"owner": "Supervisor", "message": "Missing dataset dependency"}],
        }
    old = next((t for t in s["tasks"] if t["id"] == output.resume_task_id), None)
    if output.resume_task_id and (
        not old
        or old["role"] != role
        or old["attempt"] >= harness.policy.max_task_attempts
    ):
        return {"next_workflow_step": "FINISH", "task_status": "partial"}
    task = {
        "id": old["id"] if old else uuid.uuid4().hex,
        "role": role,
        "instruction": output.current_instruction,
        "input_refs": output.input_refs,
        "status": "pending",
        "attempt": old["attempt"] if old else 0,
    }
    if role == "Search":
        task["repair_task_id"] = next(
            (i.get("task_id") for i in s["open_issues"] if i.get("owner") == "Search"),
            None,
        )
    tasks = [t for t in s["tasks"] if t["id"] != task["id"]] + [task]
    return {
        "current_task": task,
        "tasks": tasks,
        "next_workflow_step": role,
        "current_instruction": output.current_instruction,
        "revision_count": 0,
        "invocation_reason": "new_task",
        "step_count": s["step_count"] + 1,
        "state_revision": s["state_revision"] + 1,
        "messages": [AIMessage(content=output.summary, name="Supervisor")],
    }


def quality_review_node(state, harness):
    s = as_dict(state)
    candidate = AgentOutput.model_validate(s["last_output"])
    checks = harness.call_tool(
        "QualityReview",
        "run_review_checks",
        {
            "output_refs": candidate.output_refs,
            "findings": [f.model_dump() for f in candidate.findings],
        },
    )
    proposed = execute(s, harness, "QualityReview")
    technical_error = checks.get("status") != "success" or proposed.status == "failed"
    hard_failure = not checks.get("passed", False)
    role = s["review_target"]
    expected_kind = {
        "Search": "spec_",
        "SQL": "dataset_",
        "Analysis": "calculation_",
        "Visualization": "chart_",
        "Report": "report_",
    }[role]
    if candidate.status in {"success", "need_more_data"} and not any(
        r.startswith(expected_kind) for r in candidate.output_refs
    ):
        hard_failure = True
        checks.setdefault("issues", []).append("Missing required artifact kind")
    for ref in candidate.output_refs:
        for parent in s["current_task"].get("input_refs", []):
            if role in {"SQL", "Analysis", "Visualization"}:
                try:
                    if not harness.store.depends_on(ref, parent):
                        raise ValueError("Output does not descend from assigned input")
                except (PermissionError, ValueError) as exc:
                    hard_failure = True
                    checks.setdefault("issues", []).append(str(exc))
    upstream = (
        candidate.suggested_owner == "Search"
        or "upstream_spec_error" in candidate.summary
    )
    verdict = proposed.verdict or "revise"
    if technical_error:
        verdict = "replan"
    elif upstream:
        verdict = "replan"
    elif candidate.status == "blocked":
        verdict = "replan"
    elif candidate.status == "failed" or hard_failure:
        verdict = "revise"
    count = s["revision_count"] + 1 if verdict == "revise" else s["revision_count"]
    exhausted = (
        count > harness.policy.max_revisions
        or s["current_task"].get("attempt", 0) >= harness.policy.max_task_attempts
    )
    if exhausted and verdict != "pass":
        verdict = "replan"
    review = {
        "verdict": verdict,
        "target": s["review_target"],
        "task_id": s["current_task"]["id"],
        "issues": candidate.issues + checks.get("issues", []) + proposed.issues,
        "owner": "Search"
        if upstream
        else (proposed.suggested_owner or s["review_target"]),
        "max_revisions": harness.policy.max_revisions,
        "review_error": technical_error,
    }
    harness.store.event("review", review)
    issues = s["open_issues"]
    if verdict != "pass":
        issues = [i for i in issues if i.get("task_id") != review["task_id"]] + [
            {
                "task_id": review["task_id"],
                "owner": review["owner"],
                "message": "; ".join(review["issues"]) or "Review incomplete",
            }
        ]
    return {
        "current_review": review,
        "revision_count": count,
        "open_issues": issues,
        "step_count": s["step_count"] + 1,
        "state_revision": s["state_revision"] + 1,
        "messages": [AIMessage(content=str(review), name="QualityReview")],
    }


def note_agent_node(state, harness):
    s = as_dict(state)
    output = AgentOutput.model_validate(s["last_output"])
    review = s["current_review"]
    accepted = review.get("verdict") == "pass"
    task = {**s["current_task"], "status": "completed" if accepted else "blocked"}
    refs, findings, requests, issues = (
        list(s["artifact_refs"]),
        list(s["findings"]),
        list(s["data_requests"]),
        list(s["open_issues"]),
    )
    if accepted:
        refs = list(dict.fromkeys(refs + output.output_refs))
        findings += [{**f.model_dump(), "verified": True} for f in output.findings]
        scope = {}
        if s["review_target"] == "Analysis":
            dataset_input = next(
                (r for r in task.get("input_refs", []) if r.startswith("dataset_")),
                None,
            )
            if dataset_input:
                data = harness.store.get(dataset_input, "dataset")
                if data.get("spec_ref"):
                    scope = harness.store.get(data["spec_ref"], "spec")["spec"]
        requests += [{**scope, **r, "status": "pending"} for r in output.data_requests]
        issues = [
            i
            for i in issues
            if i.get("task_id") != task["id"]
            and not (
                s["review_target"] == "Search"
                and i.get("task_id") == task.get("repair_task_id")
            )
        ]
        if s["review_target"] == "SQL":
            datasets = []
            for ref in output.output_refs:
                if ref.startswith("dataset_"):
                    data = harness.store.get(ref, "dataset")
                    spec = harness.store.get(data["spec_ref"], "spec")["spec"]
                    datasets.append((set(data["columns"]), spec))

            def fulfilled(request):
                return any(
                    set(request.get("dimensions", []) + request.get("metrics", []))
                    <= columns
                    and all(
                        request.get(k) == spec.get(k)
                        for k in (
                            "dataset_id",
                            "semantic_version",
                            "filters",
                            "start",
                            "end",
                        )
                        if k in request
                    )
                    for columns, spec in datasets
                )

            requests = [
                {**r, "status": "fulfilled"} if fulfilled(r) else r for r in requests
            ]
    staged = {
        **s,
        "artifact_refs": refs,
        "findings": findings,
        "data_requests": requests,
        "open_issues": issues,
    }
    note = execute(staged, harness, "NoteTaker")
    valid_ids = {f["id"] for f in findings}
    summary = s["task_summary"]
    if note.status == "success" and set(note.highlight_finding_ids) <= valid_ids:
        summary = note.summary
    else:
        harness.store.event("note_rejected", {"summary": note.summary})
    # Only host logic commits tasks/findings/issues. A note can never grant verification.
    delivery = s["delivery_ref"]
    if accepted and s["review_target"] == "Report":
        delivery = next(
            (r for r in output.output_refs if r.startswith("report_")), delivery
        )
    return {
        "tasks": [task if t["id"] == task["id"] else t for t in s["tasks"]],
        "current_task": task,
        "artifact_refs": refs,
        "findings": findings,
        "data_requests": requests,
        "open_issues": issues,
        "task_summary": summary,
        "delivery_ref": delivery,
        "state_revision": s["state_revision"] + 1,
        "messages": [AIMessage(content=summary, name="NoteTaker")],
    }


def hypothesis_node(state, harness):
    s = as_dict(state)
    output = execute(s, harness, "Hypothesis")
    return {
        "hypothesis": output.summary,
        "messages": [AIMessage(content=output.summary, name="Hypothesis")],
    }


def refiner_node(state, harness):
    s = as_dict(state)
    output = execute(s, harness, "Refiner")
    report = next((r for r in output.output_refs if r.startswith("report_")), "")
    if report:
        check = harness.call_tool(
            "Refiner", "check_report_consistency", {"report_ref": report}
        )
        if check.get("status") != "success" or not check.get("passed"):
            report = ""
    # Keep the last approved report if refinement fails; never turn partial into complete.
    return {
        "delivery_ref": report or s["delivery_ref"],
        "messages": [AIMessage(content=output.summary, name="Refiner")],
    }


def human_choice_node(state):
    choice = input("Enter 1 to regenerate, 2 to continue: ").strip()
    while choice not in {"1", "2"}:
        choice = input("Enter 1 or 2: ").strip()
    if choice == "1":
        return {
            "human_action": "regenerate",
            "messages": [HumanMessage(content=input("Modification: "))],
        }
    return {"human_action": "continue"}


def human_review_node(state):
    s = as_dict(state)
    if input("Additional analysis? yes/no: ").strip().lower() == "yes":
        request = input("Request: ").strip()
        return {
            "human_action": "continue",
            "current_instruction": request,
            "user_query": s["user_query"] + "\nFollow-up: " + request,
            "task_status": "running",
            "step_count": 0,
            "round_id": s["round_id"] + 1,
            "messages": [HumanMessage(content=request)],
        }
    return {"human_action": "end"}
