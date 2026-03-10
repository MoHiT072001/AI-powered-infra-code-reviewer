from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional
import re

import hcl2  # type: ignore[import]

from utils.files import get_scan_upload_dir


@dataclass
class TerraformResource:
    resource_type: str
    name: str
    attributes: Dict[str, Any]


@dataclass
class TerraformSources:
    resources: List[TerraformResource]


def _parse_hcl_file(path: Path) -> List[TerraformResource]:
    resources: List[TerraformResource] = []
    with path.open("r", encoding="utf-8") as f:
        data = hcl2.load(f)

    for resource_block in data.get("resource", []):
        for r_type, instances in resource_block.items():
            for name, attrs in instances.items():
                resources.append(
                    TerraformResource(
                        resource_type=r_type,
                        name=name,
                        attributes=attrs if isinstance(attrs, dict) else {},
                    )
                )
    return resources


def _discover_tf_files(base_dir: Path) -> List[Path]:
    return list(base_dir.rglob("*.tf"))


def parse_terraform_sources(terraform_code: Optional[str], scan_id: Optional[str]) -> TerraformSources:
    resources: List[TerraformResource] = []

    if terraform_code:
        temp_dir = get_scan_upload_dir(scan_id or "inline")
        temp_dir.mkdir(parents=True, exist_ok=True)
        tf_file = temp_dir / "inline.tf"
        tf_file.write_text(terraform_code, encoding="utf-8")
        files = [tf_file]
    else:
        if not scan_id:
            raise ValueError("scan_id must be provided when terraform_code is not set")
        upload_dir = get_scan_upload_dir(scan_id)
        files = _discover_tf_files(upload_dir)

    for path in files:
        try:
            resources.extend(_parse_hcl_file(path))
        except Exception:
            continue

    return TerraformSources(resources=resources)


REFERENCE_PATTERN = re.compile(r"([a-zA-Z0-9_]+)\.([a-zA-Z0-9_]+)")


def extract_references_from_attributes(attributes: Dict[str, Any]) -> List[str]:
    refs: List[str] = []

    def _walk(value: Any) -> None:
        if isinstance(value, str):
            for match in REFERENCE_PATTERN.findall(value):
                refs.append(".".join(match))
        elif isinstance(value, dict):
            for v in value.values():
                _walk(v)
        elif isinstance(value, list):
            for v in value:
                _walk(v)

    _walk(attributes)
    return refs

