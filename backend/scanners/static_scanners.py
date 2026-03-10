from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from utils.files import get_scan_upload_dir


Issue = Dict[str, Any]


def _run_command(cmd: list[str], cwd: Path) -> str:
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return ""
    return result.stdout or result.stderr


def _normalize_generic(tool: str, output: str) -> List[Issue]:
    if not output:
        return []
    return [
        {
            "id": f"{tool}-raw",
            "severity": "medium",
            "category": "static",
            "resource": "N/A",
            "description": f"{tool} reported potential issues",
            "details": output[:4000],
            "recommendation": f"Inspect raw {tool} output for details.",
        }
    ]


def run_static_scanners(scan_id: str) -> List[Issue]:
    base_dir = get_scan_upload_dir(scan_id)
    issues: List[Issue] = []

    terraform_out = _run_command(["terraform", "validate"], cwd=base_dir)
    issues.extend(_normalize_generic("terraform-validate", terraform_out))

    tflint_out = _run_command(["tflint", "--format", "json"], cwd=base_dir)
    if tflint_out:
        try:
            data = json.loads(tflint_out)
            for d in data.get("issues", []):
                issues.append(
                    {
                        "id": d.get("rule", "tflint"),
                        "severity": (d.get("severity") or "medium").lower(),
                        "category": "static",
                        "resource": d.get("range", {}).get("filename", "unknown"),
                        "description": d.get("message", ""),
                        "recommendation": "",
                    }
                )
        except json.JSONDecodeError:
            issues.extend(_normalize_generic("tflint", tflint_out))

    tfsec_out = _run_command(["tfsec", "--format", "json"], cwd=base_dir)
    if tfsec_out:
        try:
            data = json.loads(tfsec_out)
            for r in data.get("results", []):
                issues.append(
                    {
                        "id": r.get("rule_id", "tfsec"),
                        "severity": (r.get("severity") or "medium").lower(),
                        "category": "static",
                        "resource": r.get("resource", "unknown"),
                        "description": r.get("description", ""),
                        "recommendation": r.get("resolution", ""),
                    }
                )
        except json.JSONDecodeError:
            issues.extend(_normalize_generic("tfsec", tfsec_out))

    checkov_out = _run_command(["checkov", "-d", ".", "-o", "json"], cwd=base_dir)
    if checkov_out:
        try:
            data = json.loads(checkov_out)
            for r in data.get("results", {}).get("failed_checks", []):
                issues.append(
                    {
                        "id": r.get("check_id", "checkov"),
                        "severity": (r.get("severity") or "medium").lower(),
                        "category": "static",
                        "resource": r.get("resource", "unknown"),
                        "description": r.get("check_name", ""),
                        "recommendation": r.get("guideline", ""),
                    }
                )
        except json.JSONDecodeError:
            issues.extend(_normalize_generic("checkov", checkov_out))

    return issues

