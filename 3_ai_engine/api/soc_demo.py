"""Isolated fixtures for the SOC dashboard demonstration."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from api.demo_guidance import VARIANTS, guidance_for

SCENARIOS = {
    "SQLi": ("GET", "/demo/catalog", 9),
    "XSS": ("POST", "/demo/reviews", 7),
    "CmdI": ("POST", "/demo/diagnostics", 10),
    "PathTraversal": ("GET", "/demo/documents", 8),
}
MAX_EVENTS = 30
_events = []
_store_path = os.getenv("SOC_DEMO_STORE")
_lock = Lock()


def _load_events():
    if not _store_path:
        return list(_events)
    try:
        return json.loads(Path(_store_path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def _save_events(events):
    if not _store_path:
        _events[:] = events
        return
    path = Path(_store_path)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            json.dump(events, stream, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def _with_guidance(event):
    steps = guidance_for(event)
    return {**event, "demo_guidance": steps} if steps else event


def add_event(attack_type, variant=None):
    method, uri, risk = SCENARIOS[attack_type]
    with _lock:
        events = _load_events()
        next_id = int(events[0]["id"].removeprefix("DEMO-")) + 1 if events else 1
        event = {
            "id": f"DEMO-{next_id:03d}",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "client_ip": "192.0.2.10",
            "http_method": method,
            "request_uri": uri,
            "attack_type": attack_type,
            "classification_status": "CLASSIFIED",
            "confidence_score": None,
            "risk_score": risk,
            "ai_source": "Mô phỏng",
        }
        if variant is not None:
            event["demo_variant"] = VARIANTS[attack_type][variant]
        _save_events([event, *events[:MAX_EVENTS - 1]])
        return _with_guidance(event)


def list_events():
    with _lock:
        return [_with_guidance(event) for event in _load_events()]


def find_event(event_id):
    return next((event for event in list_events() if event["id"] == event_id), None)
