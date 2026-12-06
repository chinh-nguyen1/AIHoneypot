import logging
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector

from api.database_config import get_mysql_config
from api.rules import match_rules
from api.model_loader import ModelLoaderError, load_model_release
from api.schemas import (
    AnalysisResponse,
    CANONICAL_ATTACK_TYPES,
    PayloadRequest,
)
from api.websites import router as websites_router

logger = logging.getLogger(__name__)

app = FastAPI(title="AI-WebHoneypot Core Engine")
app.include_router(websites_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AI_ENGINE_ROOT = Path(__file__).resolve().parents[1]
MODEL_RELEASE_ROOT = AI_ENGINE_ROOT / "artifacts" / "releases"
AI_MODEL_RELEASE = os.getenv("AI_MODEL_RELEASE", "")
AI_MODEL_CANDIDATE = os.getenv("AI_MODEL_CANDIDATE", "")
VALID_ATTACK_TYPES = frozenset(CANONICAL_ATTACK_TYPES)
LOCAL_MODEL_LABELS = VALID_ATTACK_TYPES
# Keep the existing attack scores; Normal uses the minimum score in the API contract.
LOCAL_RISK_SCORES = {"Normal": 1, "SQLi": 9, "XSS": 8, "CmdI": 10, "PathTraversal": 7}


LOCAL_CONFIDENCE_THRESHOLD = 0.85


def _load_local_model():
    try:
        loaded = load_model_release(
            MODEL_RELEASE_ROOT,
            AI_MODEL_RELEASE,
            AI_MODEL_CANDIDATE,
        )
    except ModelLoaderError as exc:
        logger.warning(
            "Local ML model is unavailable (%s)", type(exc).__name__
        )
        return None, None, type(exc).__name__
    except Exception as exc:
        logger.error(
            "Unexpected error loading configured Local ML model (%s)",
            type(exc).__name__,
        )
        return None, None, type(exc).__name__
    return loaded.model, loaded.transformer, None


model, vectorizer, LOCAL_MODEL_LOAD_ERROR = _load_local_model()

RULE_RECOMMENDATIONS = {
    "SQLi": "Review SQL query construction and use parameterized statements.",
    "XSS": "Review input handling and apply context-appropriate output encoding.",
    "CmdI": "Never pass user input to a shell; use safe APIs and strict allow-lists.",
    "PathTraversal": "Canonicalize paths and restrict file access to an allow-listed directory.",
}


def _rule_result(hit):
    # A signature match is a deterministic pattern hit, not a probability.
    return {
        "source": "Local_ML",
        "classification_status": "CLASSIFIED",
        "attack_type": hit.attack_type,
        "confidence": 1.0,
        "risk_score": LOCAL_RISK_SCORES[hit.attack_type],
        "reason": None,
        "recommendation": "Signature rule %s. %s"
        % (hit.rule_id, RULE_RECOMMENDATIONS[hit.attack_type]),
    }


def _predict_local(payload: str):
    rule_hit = match_rules(payload)
    if rule_hit is not None:
        return _rule_result(rule_hit)

    if model is None or vectorizer is None:
        return {
            "source": "Local_ML",
            "classification_status": "NEEDS_REVIEW",
            "attack_type": None,
            "confidence": None,
            "risk_score": None,
            "reason": "MODEL_UNAVAILABLE",
            "recommendation": None,
        }

    try:
        features = vectorizer.transform([payload])
        predicted = model.predict(features)
        probabilities = model.predict_proba(features)
        classes = list(model.classes_)
        if len(predicted) != 1 or len(probabilities) != 1:
            raise ValueError("model returned an unexpected prediction shape")

        attack_type = str(predicted[0])
        if not isinstance(attack_type, str) or attack_type not in LOCAL_MODEL_LABELS:
            raise ValueError("model returned an unsupported classification label")
        if attack_type not in classes:
            raise ValueError("model prediction is missing from its class list")

        probability_row = probabilities[0]
        if len(probability_row) != len(classes):
            raise ValueError("model probability count does not match its classes")
        probability_values = []
        for value in probability_row:
            if isinstance(value, bool):
                raise ValueError("model returned a boolean confidence score")
            probability = float(value)
            if not math.isfinite(probability) or not 0 <= probability <= 1:
                raise ValueError("model returned an invalid confidence score")
            probability_values.append(probability)
        if not math.isclose(
            sum(probability_values), 1.0, rel_tol=1e-5, abs_tol=1e-5
        ):
            raise ValueError("model probabilities do not sum to one")
        confidence = probability_values[classes.index(attack_type)]
    except Exception as exc:
        logger.warning("Local ML inference failed (%s)", type(exc).__name__)
        return {
            "source": "Local_ML",
            "classification_status": "NEEDS_REVIEW",
            "attack_type": None,
            "confidence": None,
            "risk_score": None,
            "reason": "INFERENCE_ERROR",
            "recommendation": None,
        }

    if confidence < LOCAL_CONFIDENCE_THRESHOLD:
        logger.info(
            "Local ML confidence %.4f is below threshold %.4f",
            confidence,
            LOCAL_CONFIDENCE_THRESHOLD,
        )
        return {
            "source": "Local_ML",
            "classification_status": "NEEDS_REVIEW",
            "attack_type": None,
            "confidence": confidence,
            "risk_score": None,
            "reason": "LOW_CONFIDENCE",
            "recommendation": None,
        }

    result = {
        "source": "Local_ML",
        "classification_status": "CLASSIFIED",
        "attack_type": attack_type,
        "confidence": confidence,
        "risk_score": LOCAL_RISK_SCORES[attack_type],
        "reason": None,
        "recommendation": None,
    }
    if attack_type == "SQLi":
        result["recommendation"] = (
            "Review SQL query construction and use parameterized statements."
        )
    elif attack_type == "XSS":
        result["recommendation"] = (
            "Review input handling and apply context-appropriate output encoding."
        )
    return result


def _llm_escalation_enabled() -> bool:
    return os.getenv("AI_LLM_ESCALATION", "0").strip().lower() in ("1", "true", "yes", "on")


def _escalate_to_llm(payload, local_result):
    """Ask Gemini only about suspicious payloads that the local path left in NEEDS_REVIEW."""
    if local_result.get("classification_status") != "NEEDS_REVIEW":
        return local_result
    if not _llm_escalation_enabled():
        return local_result
    from api.gate import should_escalate

    if not should_escalate(payload):
        return local_result
    from api import llm_escalation

    try:
        verdict = llm_escalation.classify(payload)
    except Exception as exc:  # the optional path must never break /analyze
        logger.error("LLM escalation failed (%s)", type(exc).__name__)
        return local_result
    if verdict is None:
        return local_result
    attack_type, confidence = verdict
    return {
        "source": "Cloud_Gemini_LLM",
        "classification_status": "CLASSIFIED",
        "attack_type": attack_type,
        "confidence": confidence,
        "risk_score": LOCAL_RISK_SCORES[attack_type],
        "reason": None,
        "recommendation": "Escalated to Gemini. %s" % RULE_RECOMMENDATIONS[attack_type],
    }


@app.get("/soc/pipeline-status")
def pipeline_status():
    location = os.getenv("PIPELINE_HEALTH_FILE")
    try:
        if not location:
            raise ValueError("Pipeline health path is missing")
        snapshot = json.loads(Path(location).read_text(encoding="utf-8"))
        heartbeat = datetime.fromisoformat(snapshot["heartbeat_at"])
        elapsed = (datetime.now(timezone.utc) - heartbeat).total_seconds()
        return {
            "status": "running" if 0 <= elapsed <= 30 else "stale",
            "last_ingested_at": snapshot.get("last_ingested_at"),
        }
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {"status": "unavailable", "last_ingested_at": None}


@app.get("/stats")
def get_stats():
    connection = None
    cursor = None
    error = None
    result = None
    try:
        connection = mysql.connector.connect(**get_mysql_config())
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT COUNT(*) AS total_logs, "
            "COUNT(DISTINCT client_ip) AS unique_ips FROM raw_logs"
        )
        totals = cursor.fetchone()
        if not isinstance(totals, dict):
            raise RuntimeError("database returned invalid total statistics")

        cursor.execute(
            """
            SELECT latest.attack_type, COUNT(*) AS event_count
            FROM raw_logs r
            JOIN ai_labels latest ON latest.id = (
                SELECT a2.id
                FROM ai_labels a2
                WHERE a2.log_id = r.id
                ORDER BY a2.analyzed_at DESC, a2.id DESC
                LIMIT 1
            )
            WHERE latest.classification_status = 'CLASSIFIED'
            GROUP BY latest.attack_type
            """
        )
        attack_counts = {
            row["attack_type"]: row["event_count"]
            for row in cursor.fetchall()
        }

        cursor.execute(
            "SELECT COUNT(CASE WHEN a.id IS NULL OR a.classification_status <> 'CLASSIFIED' THEN 1 END) AS unclassified_count, "
            f"COUNT(CASE WHEN ({EVENT_KIND_SQL}) = 'REVIEW' THEN 1 END) AS review_count "
            + LOG_EVENTS_FROM
        )
        unclassified = cursor.fetchone()
        if not isinstance(unclassified, dict):
            raise RuntimeError("database returned invalid unclassified statistics")

        result = {
            "total_logs": totals["total_logs"],
            "classified_count": sum(attack_counts.values()),
            "unclassified_count": unclassified["unclassified_count"],
            "review_count": unclassified["review_count"],
            "attack_counts": attack_counts,
            "sqli_count": attack_counts.get("SQLi", 0),
            "xss_count": attack_counts.get("XSS", 0),
            "normal_count": attack_counts.get("Normal", 0),
            "cmdi_count": attack_counts.get("CmdI", 0),
            "pathtraversal_count": attack_counts.get("PathTraversal", 0),
            "unique_ips": totals["unique_ips"],
        }
    except Exception as exc:
        error = exc

    for resource in (cursor, connection):
        if resource is not None:
            try:
                resource.close()
            except Exception as exc:
                if error is None:
                    error = exc

    if error is not None:
        logger.error(
            "Dashboard statistics query failed",
            exc_info=(type(error), error, error.__traceback__),
        )
        raise HTTPException(
            status_code=503,
            detail="Dashboard statistics are temporarily unavailable",
        ) from error
    return result

LOG_EVENTS_FROM = """
    FROM raw_logs r
    LEFT JOIN ai_labels a ON a.id = (
        SELECT a2.id
        FROM ai_labels a2
        WHERE a2.log_id = r.id
        ORDER BY a2.analyzed_at DESC, a2.id DESC
        LIMIT 1
    )
"""

# Operational triage for undecided events. Use specific signals in the recorded
# input, and keep the model's original classification status intact.
REVIEW_SIGNAL_PATTERN = (
    r"<[[:space:]]*/?[[:space:]]*(script|iframe|object)([[:space:]/>]|$)"
    r"|(^|[^[:alnum:]_])union[[:space:]]+(all[[:space:]]+)?select([^[:alnum:]_]|$)"
    r"|[.][.][/\\]"
    r"|(^|[[:space:];|&])(/bin/(sh|bash)|powershell)([[:space:]]|$)"
)
REVIEW_SIGNAL_SQL = "CONVERT(X'" + REVIEW_SIGNAL_PATTERN.encode("utf-8").hex() + "' USING utf8mb4)"
EVENT_KIND_SQL = f"""
    CASE
        WHEN a.classification_status = 'CLASSIFIED' THEN
            CASE WHEN a.attack_type = 'Normal' THEN 'ACCESS' ELSE 'ATTACK' END
        WHEN REGEXP_LIKE(LEFT(COALESCE(r.raw_payload, ''), 16384), {REVIEW_SIGNAL_SQL}, 'i') THEN 'REVIEW'
        ELSE 'ACCESS'
    END
"""
LOG_EVENTS_SQL = f"""
    SELECT CAST(r.id AS CHAR) AS id,
           r.created_at, r.client_ip, r.http_method, r.request_uri,
           a.attack_type, a.confidence_score, a.risk_score,
           CASE
               WHEN a.id IS NULL OR a.classification_status <> 'CLASSIFIED' THEN 'UNCLASSIFIED'
               ELSE 'CLASSIFIED'
           END AS classification_status,
           a.recommendation AS recommendation, a.ai_source AS ai_source,
           {EVENT_KIND_SQL} AS event_kind
""" + LOG_EVENTS_FROM

EVENT_SCOPES = {
    "security": f"({EVENT_KIND_SQL}) IN ('ATTACK', 'REVIEW')",
    "review": f"({EVENT_KIND_SQL}) = 'REVIEW'",
    "access": f"({EVENT_KIND_SQL}) = 'ACCESS'",
}


def read_log_events(query, parameters=None):
    connection = None
    cursor = None
    error = None
    rows = None
    try:
        connection = mysql.connector.connect(**get_mysql_config())
        cursor = connection.cursor(dictionary=True)
        if parameters is None:
            cursor.execute(query)
        else:
            cursor.execute(query, parameters)
        rows = cursor.fetchall()
        for row in rows:
            if row["classification_status"] != "CLASSIFIED":
                row["attack_type"] = None
                row["confidence_score"] = None
                row["risk_score"] = None
    except Exception as exc:
        error = exc

    for resource in (cursor, connection):
        if resource is not None:
            try:
                resource.close()
            except Exception as exc:
                if error is None:
                    error = exc

    if error is not None:
        logger.error(
            "Dashboard log query failed",
            exc_info=(type(error), error, error.__traceback__),
        )
        raise HTTPException(
            status_code=503,
            detail="Dashboard events are temporarily unavailable",
        ) from error
    return rows


@app.get("/logs/live")
def get_live_logs(scope: Literal["all", "security"] = "all"):
    where = " WHERE " + EVENT_SCOPES[scope] if scope != "all" else ""
    return read_log_events(LOG_EVENTS_SQL + where + " ORDER BY r.id DESC LIMIT 10")


@app.get("/logs/history")
def get_log_history(
    before: Annotated[int | None, Query(gt=0, le=9223372036854775807)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
    q: Annotated[str, Query(max_length=160)] = "",
    period: Literal["all", "24h", "7d", "30d"] = "all",
    status: Literal["all", "CLASSIFIED", "UNCLASSIFIED"] = "all",
    high_risk: bool = False,
    scope: Literal["all", "security", "review", "access"] = "all",
):
    conditions = []
    parameters = []
    if scope != "all":
        conditions.append(EVENT_SCOPES[scope])
    if before is not None:
        conditions.append("r.id < %s")
        parameters.append(before)
    if period != "all":
        conditions.append("r.created_at >= CURRENT_TIMESTAMP - INTERVAL %s HOUR")
        parameters.append({"24h": 24, "7d": 168, "30d": 720}[period])
    if status == "CLASSIFIED" or high_risk:
        conditions.append("a.classification_status = 'CLASSIFIED'")
    if status == "UNCLASSIFIED":
        conditions.append("(a.id IS NULL OR a.classification_status <> 'CLASSIFIED')")
    if high_risk:
        conditions.append("a.risk_score >= 8 AND a.attack_type <> 'Normal'")
    search = q.strip()
    if search:
        conditions.append(
            "(LOCATE(%s, CAST(r.id AS CHAR)) > 0 OR LOCATE(%s, r.client_ip) > 0 "
            "OR LOCATE(%s, r.http_method) > 0 OR LOCATE(%s, r.request_uri) > 0 "
            "OR (a.classification_status = 'CLASSIFIED' AND LOCATE(%s, a.attack_type) > 0))"
        )
        parameters.extend([search] * 5)

    query = LOG_EVENTS_SQL
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    rows = read_log_events(query + " ORDER BY r.id DESC LIMIT %s", (*parameters, limit + 1))
    items = rows[:limit]
    return {
        "items": items,
        "next_before": items[-1]["id"] if len(rows) > limit else None,
    }



@app.get("/soc/demo")
def read_soc_demo():
    from api.soc_demo import list_events

    return list_events()


@app.post("/soc/demo")
def create_soc_demo(payload: dict, request: Request):
    from api.soc_demo import SCENARIOS, VARIANTS, add_event

    if request.headers.get("origin") not in ("http://localhost:8081", "http://127.0.0.1:8081"):
        raise HTTPException(403, "DEMO_ORIGIN_NOT_ALLOWED")
    scenario = payload.get("scenario")
    if not isinstance(scenario, str) or scenario not in SCENARIOS:
        raise HTTPException(422, "UNKNOWN_DEMO_SCENARIO")
    variant = payload.get("variant")
    if variant is not None and (not isinstance(variant, str) or variant not in VARIANTS[scenario]):
        raise HTTPException(422, "UNKNOWN_DEMO_VARIANT")
    return add_event(scenario, variant)


@app.get("/soc/demo/variants")
def read_soc_demo_variants():
    from api.soc_demo import VARIANTS

    return VARIANTS


@app.post("/soc/chat")
def ask_soc_chat(payload: dict, request: Request):
    from pydantic import ValidationError
    from api.soc_chat import ALLOWED_ORIGINS, ChatRequest, event_context, generate_answer, require_gemini

    if request.headers.get("origin") not in ALLOWED_ORIGINS:
        raise HTTPException(403, "CHAT_ORIGIN_NOT_ALLOWED")
    try:
        chat = ChatRequest.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(422, "INVALID_CHAT_REQUEST") from exc

    config = require_gemini()
    if isinstance(chat.event_id, str):
        from api.demo_guidance import guidance_for
        from api.soc_demo import find_event

        event = find_event(chat.event_id)
        if event is None:
            raise HTTPException(404, "EVENT_NOT_FOUND")
        context = {
            "simulation": True,
            "event": {**event_context(event), "demo_variant": event.get("demo_variant")},
            "defensive_guidance": guidance_for(event),
        }
    elif chat.event_id is not None:
        events = read_log_events(LOG_EVENTS_SQL + " WHERE r.id = %s LIMIT 1", (chat.event_id,))
        if not events:
            raise HTTPException(404, "EVENT_NOT_FOUND")
        context = {"simulation": False, "event": event_context(events[0])}
    else:
        context = {"simulation": False, "statistics": get_stats(), "recent_events": [event_context(event) for event in get_live_logs()]}
    return {"answer": generate_answer(config, chat, context)}


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(data: PayloadRequest):
    return _escalate_to_llm(data.payload, _predict_local(data.payload))
