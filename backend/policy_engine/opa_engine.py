from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from utils.files import get_policies_dir, get_temp_dir


PolicyIssue = Dict[str, Any]


def _run_opa(input_data: Dict[str, Any]) -> Dict[str, Any]:
    policies_dir = get_policies_dir()
    input_path = get_temp_dir() / "opa_input.json"
    input_path.write_text(json.dumps(input_data), encoding="utf-8")

    cmd = [
        "opa",
        "eval",
        "--format",
        "json",
        "--data",
        str(policies_dir),
        "--input",
        str(input_path),
        "data",
    ]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return {}

    if not result.stdout:
        return {}

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {}


def evaluate_policies(scan_id: str, resources: List[Dict[str, Any]]) -> List[PolicyIssue]:
    input_data = {"scan_id": scan_id, "resources": resources}
    opa_result = _run_opa(input_data)
    issues: List[PolicyIssue] = []

    if not opa_result:
        return issues

    for result in opa_result.get("result", []):
        expressions = result.get("expressions", [])
        for expr in expressions:
            val = expr.get("value")
            if isinstance(val, list):
                for item in val:
                    if not isinstance(item, dict):
                        continue
                    issues.append(
                        {
                            "id": item.get("id", "opa-policy"),
                            "severity": (item.get("severity") or "medium").lower(),
                            "category": "policy",
                            "resource": item.get("resource", "unknown"),
                            "description": item.get("description", ""),
                            "recommendation": item.get("recommendation", ""),
                        }
                    )

    return issues

