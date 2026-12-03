"""Local website registry and isolated storage for web server access logs."""

import hashlib
import ipaddress
import os
import re
import secrets
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from api.gate import should_escalate
from api.rules import match_rules

router = APIRouter(prefix="/soc/websites")
ADMIN_ORIGINS = {"http://localhost:3000", "http://127.0.0.1:3000"}
MAX_BYTES = 512 * 1024
MAX_LINES = 1000
LOG_LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>[A-Z]{1,16}) (?P<target>\S{1,4096}) HTTP/[\d.]+" (?P<status>[1-5]\d\d) (?:\d+|-)(?: .*)?'
)
LOG_TIME = re.compile(r"(\d\d)/([A-Za-z]{3})/(\d{4}):(\d\d):(\d\d):(\d\d) ([+-])(\d\d)(\d\d)")
MONTHS = {name: index for index, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
SCHEMA = """
CREATE TABLE IF NOT EXISTS websites (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, host TEXT NOT NULL UNIQUE, token_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS website_events (
    id INTEGER PRIMARY KEY, website_id TEXT NOT NULL REFERENCES websites(id),
    created_at TEXT NOT NULL, client_ip TEXT NOT NULL, http_method TEXT NOT NULL,
    request_uri TEXT NOT NULL, http_status INTEGER NOT NULL, event_kind TEXT NOT NULL,
    attack_type TEXT, confidence_score REAL, risk_score INTEGER
);
CREATE INDEX IF NOT EXISTS website_events_source_id ON website_events(website_id, id DESC);
CREATE TABLE IF NOT EXISTS website_batches (
    website_id TEXT NOT NULL REFERENCES websites(id), digest TEXT NOT NULL,
    PRIMARY KEY(website_id, digest)
);
"""


class WebsiteInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    host: str = Field(min_length=1, max_length=253)


@contextmanager
def database():
    location = Path(os.getenv("SOC_DEMO_STORE") or "/app/demo_state/events.json").with_name("websites.sqlite3")
    location.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(location, timeout=15)) as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        with connection:
            yield connection


def require_dashboard(request):
    if request.headers.get("origin") not in ADMIN_ORIGINS or request.url.hostname not in {"localhost", "127.0.0.1"}:
        raise HTTPException(403, "WEBSITE_ADMIN_LOCAL_ONLY")


def token_digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def parse_time(value):
    match = LOG_TIME.fullmatch(value)
    if not match:
        raise ValueError("invalid access log timestamp")
    day, month, year, hour, minute, second, sign, offset_hour, offset_minute = match.groups()
    offset = timedelta(hours=int(offset_hour), minutes=int(offset_minute))
    return datetime(
        int(year), MONTHS[month], int(day), int(hour), int(minute), int(second),
        tzinfo=timezone(offset if sign == "+" else -offset),
    ).astimezone(timezone.utc).isoformat()


def parse_log(line, classify):
    match = LOG_LINE.fullmatch(line)
    if not match:
        return None
    try:
        ip = ipaddress.ip_address(match["ip"])
        timestamp = parse_time(match["time"])
        target = match["target"]
        parts = urlsplit(target)
        if not target.startswith("/") or parts.netloc or not parts.path:
            return None
    except (ValueError, KeyError, OverflowError):
        return None
    path = unquote(parts.path)
    signal = unquote(target)
    result = classify(signal) if match_rules(signal) or (parts.query and should_escalate(unquote(parts.query))) else None
    attack = result and result["attack_type"]
    kind = "SECURITY" if attack and attack != "Normal" else "REVIEW" if result and not attack else "ACCESS"
    return (
        timestamp, str(ip), match["method"], path[:1024], int(match["status"]), kind,
        attack if kind == "SECURITY" else None,
        result["confidence"] if kind == "SECURITY" else None,
        result["risk_score"] if kind == "SECURITY" else None,
    )


def check_bearer(website_id, authorization):
    with database() as connection:
        website = connection.execute("SELECT token_hash FROM websites WHERE id = ?", (website_id,)).fetchone()
    scheme, _, value = authorization.partition(" ")
    if not website or scheme.lower() != "bearer" or not secrets.compare_digest(website["token_hash"], token_digest(value)):
        raise HTTPException(401, "WEBSITE_TOKEN_INVALID")


@router.get("")
def list_websites(request: Request):
    require_dashboard(request)
    with database() as connection:
        return [dict(row) for row in connection.execute("SELECT id, name, host FROM websites ORDER BY name, id")]


@router.post("", status_code=201)
def add_website(payload: WebsiteInput, request: Request):
    require_dashboard(request)
    host = payload.host.strip().lower().rstrip(".")
    name = payload.name.strip()
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if not name or not re.fullmatch(fr"{label}(?:\.{label})*", host):
        raise HTTPException(422, "WEBSITE_INVALID_HOST")
    website_id, token = secrets.token_hex(12), secrets.token_urlsafe(32)
    try:
        with database() as connection:
            connection.execute(
                "INSERT INTO websites (id, name, host, token_hash) VALUES (?, ?, ?, ?)",
                (website_id, name, host, token_digest(token)),
            )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, "WEBSITE_ALREADY_EXISTS") from exc
    return {"id": website_id, "name": name, "host": host, "token": token}


@router.post("/{website_id}/token")
def rotate_token(website_id: str, request: Request):
    require_dashboard(request)
    token = secrets.token_urlsafe(32)
    with database() as connection:
        if not connection.execute("UPDATE websites SET token_hash = ? WHERE id = ?", (token_digest(token), website_id)).rowcount:
            raise HTTPException(404, "WEBSITE_NOT_FOUND")
    return {"token": token}


def save_batch(website_id, body):
    from api.main import _predict_local

    try:
        lines = [line for line in body.decode("utf-8-sig").splitlines() if line.strip()]
    except UnicodeDecodeError as exc:
        raise HTTPException(422, "WEBSITE_LOG_ENCODING") from exc
    if len(lines) > MAX_LINES:
        raise HTTPException(413, "WEBSITE_LOG_TOO_LARGE")
    events = [event for line in lines if (event := parse_log(line, _predict_local)) is not None]
    if not events:
        raise HTTPException(422, "WEBSITE_LOG_FORMAT")
    with database() as connection:
        digest = hashlib.sha256(body).hexdigest()
        written = connection.execute(
            "INSERT OR IGNORE INTO website_batches (website_id, digest) VALUES (?, ?)", (website_id, digest)
        ).rowcount
        if written:
            connection.executemany(
                """INSERT INTO website_events
                (website_id, created_at, client_ip, http_method, request_uri, http_status, event_kind,
                 attack_type, confidence_score, risk_score) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [(website_id, *event) for event in events],
            )
    return {"imported": len(events) if written else 0, "skipped": len(lines) - len(events), "duplicate": not written}


async def ingest(website_id, request):
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BYTES:
            raise HTTPException(413, "WEBSITE_LOG_TOO_LARGE")
        body.extend(chunk)
    return await run_in_threadpool(save_batch, website_id, body)


@router.post("/{website_id}/import")
async def import_logs(website_id: str, request: Request):
    require_dashboard(request)
    def ensure_exists():
        with database() as connection:
            if not connection.execute("SELECT 1 FROM websites WHERE id = ?", (website_id,)).fetchone():
                raise HTTPException(404, "WEBSITE_NOT_FOUND")
    await run_in_threadpool(ensure_exists)
    return await ingest(website_id, request)


@router.post("/{website_id}/logs")
async def receive_logs(website_id: str, request: Request):
    await run_in_threadpool(check_bearer, website_id, request.headers.get("authorization", ""))
    return await ingest(website_id, request)


@router.get("/{website_id}/events")
def list_events(website_id: str, request: Request, kind: str = "SECURITY", before: int | None = Query(None, gt=0)):
    require_dashboard(request)
    if kind not in {"ALL", "SECURITY", "REVIEW", "ACCESS"}:
        raise HTTPException(422, "WEBSITE_EVENT_KIND")
    with database() as connection:
        if not connection.execute("SELECT 1 FROM websites WHERE id = ?", (website_id,)).fetchone():
            raise HTTPException(404, "WEBSITE_NOT_FOUND")
        counts = connection.execute(
            "SELECT event_kind, COUNT(*) AS count FROM website_events WHERE website_id = ? GROUP BY event_kind", (website_id,)
        )
        rows = connection.execute(
            """SELECT id, created_at, client_ip, http_method, request_uri, http_status, event_kind,
                      attack_type, confidence_score, risk_score
               FROM website_events WHERE website_id = ? AND (? = 'ALL' OR event_kind = ?)
               AND (? IS NULL OR id < ?) ORDER BY id DESC LIMIT 51""",
            (website_id, kind, kind, before, before),
        ).fetchall()
        return {
            "counts": {row["event_kind"]: row["count"] for row in counts},
            "items": [dict(row) for row in rows[:50]],
            "next_before": rows[49]["id"] if len(rows) > 50 else None,
        }
