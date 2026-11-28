"""Independent deterministic grading for supplied numeric task expectations."""

import math


def grade(state: dict, expected_values: dict) -> dict:
    actual = {
        key: value
        for finding in state.get("findings", [])
        if finding.get("verified")
        for key, value in finding.get("values", {}).items()
    }
    numeric = all(
        key in actual and math.isclose(actual[key], value, rel_tol=1e-6, abs_tol=1e-8)
        for key, value in expected_values.items()
    )
    return {
        "answer_correct": numeric,
        "task_completed": state.get("task_status") == "completed" and numeric,
        "actual_values": actual,
    }
