from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import requests


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-70b-versatile"


def _call_groq(system_prompt: str, user_prompt: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return ""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }
    resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _safe_json_parse(content: str) -> Dict[str, Any]:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"raw_response": content}


def analyze_infrastructure(resources: List[Dict[str, Any]], graph_summary: Dict[str, Any]) -> Dict[str, Any]:
    system_prompt = (
        "You are an expert cloud security and infrastructure architect. "
        "Given Terraform resources and a dependency graph summary, find architecture weaknesses, "
        "insecure network configurations, excessive privileges, and misconfigurations. "
        "Respond in strict JSON with a top-level 'issues' array."
    )
    user_prompt = json.dumps(
        {
            "resources": resources,
            "graph_summary": graph_summary,
        }
    )
    content = _call_groq(system_prompt, user_prompt)
    if not content:
        return {"issues": []}
    parsed = _safe_json_parse(content)
    if "issues" not in parsed:
        parsed["issues"] = parsed.get("issues", [])
    return parsed


def analyze_cost_optimization(resources: List[Dict[str, Any]], graph_summary: Dict[str, Any]) -> Dict[str, Any]:
    system_prompt = (
        "You are an expert cloud cost optimization specialist. "
        "Given Terraform resources and a dependency graph summary, identify cost risks such as "
        "oversized instances, unnecessary high availability, expensive storage tiers, and unused resources. "
        "Respond in strict JSON with a top-level 'issues' array."
    )
    user_prompt = json.dumps(
        {
            "resources": resources,
            "graph_summary": graph_summary,
        }
    )
    content = _call_groq(system_prompt, user_prompt)
    if not content:
        return {"issues": []}
    parsed = _safe_json_parse(content)
    if "issues" not in parsed:
        parsed["issues"] = parsed.get("issues", [])
    return parsed

