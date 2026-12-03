"""Publish a small liveness record after the watcher completes a polling cycle."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path


def publish(path: Path, last_ingested_at):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps({
        "heartbeat_at": datetime.now(timezone.utc).isoformat(),
        "last_ingested_at": last_ingested_at,
    }), encoding="utf-8")
    temporary.replace(path)


def configured_path():
    location = os.getenv("PIPELINE_HEALTH_FILE")
    return Path(location) if location else None
