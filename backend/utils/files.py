from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple
from uuid import uuid4

from fastapi import UploadFile


BASE_DIR = Path(__file__).resolve().parents[2]
UPLOADS_DIR = BASE_DIR / "uploads"
POLICIES_DIR = BASE_DIR / "policies"
TEMP_DIR = BASE_DIR / "tmp"


def ensure_dirs() -> None:
    for d in (UPLOADS_DIR, POLICIES_DIR, TEMP_DIR):
        d.mkdir(parents=True, exist_ok=True)


ensure_dirs()


def get_scan_upload_dir(scan_id: str) -> Path:
    return UPLOADS_DIR / scan_id


def get_policies_dir() -> Path:
    return POLICIES_DIR


def get_temp_dir() -> Path:
    return TEMP_DIR


async def save_upload_to_temp_dir(files: List[UploadFile]) -> Tuple[str, List[str]]:
    scan_id = uuid4().hex
    target_dir = get_scan_upload_dir(scan_id)
    target_dir.mkdir(parents=True, exist_ok=True)

    max_size_bytes = 5 * 1024 * 1024
    saved_paths: List[str] = []

    for f in files:
        contents = await f.read()
        if len(contents) > max_size_bytes:
            continue
        safe_name = os.path.basename(f.filename or "terraform.tf")
        path = target_dir / safe_name
        path.write_bytes(contents)
        saved_paths.append(str(path))

    return scan_id, saved_paths

