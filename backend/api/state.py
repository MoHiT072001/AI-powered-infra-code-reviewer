from typing import Any, Dict, Optional
from uuid import uuid4
from threading import Lock

_store: Dict[str, Any] = {}
_lock = Lock()


def create_scan_id() -> str:
    return uuid4().hex


def save_scan_result(scan_id: str, result: Any) -> None:
    with _lock:
        _store[scan_id] = result


def get_scan_result(scan_id: str) -> Optional[Any]:
    with _lock:
        return _store.get(scan_id)

