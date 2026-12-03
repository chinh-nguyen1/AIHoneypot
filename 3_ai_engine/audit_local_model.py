"""Audit the configured frozen model without HTTP, Gemini, SMTP, or training.

Run in the AI image: python audit_local_model.py
Prints JSON; never writes datasets, artifacts, or model configuration.
"""

import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import time
import unicodedata

from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

import training_pipeline as training
from api import main
from api.rules import match_rules


LABELS = ["Normal", "SQLi", "XSS", "CmdI", "PathTraversal"]
ROOT = Path(__file__).resolve().parent


def read_verified_sources(metadata):
    """Recover the omitted full CSV only when its original SHA-256 matches."""
    rows = []
    provenance = []
    for source in metadata["dataset_provenance"]:
        original = Path(source["source_file"])
        path = ROOT / "data" / "raw" / original.name
        reconstructed = False
        if path.is_file():
            raw = path.read_bytes()
        elif original.name == "dataset_full.csv":
            php_path = ROOT / "data" / "raw" / "php_form" / "dataset_full_php.csv"
            output = io.StringIO(newline="")
            writer = csv.writer(output)
            writer.writerow(["payload", "label"])
            with php_path.open(newline="", encoding="utf-8") as stream:
                for row in csv.DictReader(stream):
                    payload = json.loads(row["payload"])
                    for key in ("query_params", "body_params"):
                        if payload.get(key) == []:
                            payload[key] = {}
                    writer.writerow([
                        json.dumps(payload, separators=(",", ":"), ensure_ascii=False),
                        row["label"],
                    ])
            raw = output.getvalue().encode("utf-8")
            reconstructed = True
        else:
            raise ValueError(f"Missing original dataset: {original.name}")
        digest = hashlib.sha256(raw).hexdigest()
        if digest != source["sha256"]:
            raise ValueError(f"Dataset checksum differs from release: {original.name}")
        provenance.append({
            "file": original.name,
            "sha256": digest,
            "matches_release": True,
            "reconstructed_in_memory_from_php_form": reconstructed,
        })
        rows.extend(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))
    return rows, provenance


def reproduce_split(rows, metadata):
    database = sqlite3.connect(":memory:")
    training._create_staging_schema(database)
    for index, row in enumerate(rows):
        normalized = unicodedata.normalize("NFC", row["payload"])
        fingerprint = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        database.execute(
            "INSERT INTO records (fingerprint, normalized_payload, payload, label, "
            "source_file, source_record) VALUES (?, ?, ?, ?, ?, ?)",
            (fingerprint, normalized, row["payload"], row["label"], "verified_source", index + 1),
        )
    counts = training._assign_splits(database, metadata["random_seed"])
    digest = training._split_assignment_digest(database)
    if digest != metadata["split_assignment_sha256"]:
        database.close()
        raise ValueError("Reproduced split differs from the published release")
    return database, counts, digest


def normalized_envelope(payload):
    try:
        value = json.loads(payload)
        if isinstance(value, dict):
            for key in ("query_params", "body_params"):
                if value.get(key) == []:
                    value[key] = {}
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    except ValueError:
        return payload


def core_values(payload):
    """Compare exact text values ignoring form-field names, not exploit families."""
    values = []

    def visit(value):
        if isinstance(value, str):
            values.append(value)
        elif isinstance(value, dict):
            for item in value.values():
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    try:
        visit(json.loads(payload))
    except ValueError:
        values.append(payload)
    return json.dumps(sorted(values), ensure_ascii=False)


def summarize(actual, predictions):
    totals = collections.Counter()
    per_class = collections.defaultdict(collections.Counter)
    for expected, predicted in zip(actual, predictions):
        outcome = "correct" if expected == predicted else "needs_review" if predicted == "NEEDS_REVIEW" else "wrong"
        totals[outcome] += 1
        per_class[expected][outcome] += 1
        per_class[expected]["total"] += 1
    count = len(actual)
    classified = count - totals["needs_review"]
    return {
        "total": count,
        "correct": totals["correct"],
        "wrong": totals["wrong"],
        "needs_review": totals["needs_review"],
        "correct_fraction_of_all_samples": totals["correct"] / count,
        "classification_coverage": classified / count,
        "accuracy_among_classified_only": totals["correct"] / classified if classified else None,
        "per_class": dict(per_class),
    }


def evaluate(rows, train_rows, title):
    payloads = [row[0] for row in rows]
    actual = [row[1] for row in rows]
    started = time.perf_counter()
    features = main.vectorizer.transform(payloads)
    predictions = main.model.predict(features)
    probabilities = main.model.predict_proba(features)
    classes = list(main.model.classes_)
    confidence = [float(probabilities[i][classes.index(label)]) for i, label in enumerate(predictions)]
    model_seconds = time.perf_counter() - started
    ml_thresholded = [str(label) if confidence[i] >= main.LOCAL_CONFIDENCE_THRESHOLD else "NEEDS_REVIEW"
                      for i, label in enumerate(predictions)]
    rules = [match_rules(payload) for payload in payloads]
    combined = [hit.attack_type if hit else ml_thresholded[i] for i, hit in enumerate(rules)]
    exact_train = {payload for payload, _ in train_rows}
    envelope_train = {normalized_envelope(payload) for payload, _ in train_rows}
    values_train = {core_values(payload) for payload, _ in train_rows}
    return {
        "dataset": title,
        "samples": len(rows),
        "pure_ml_argmax_no_abstention": {
            "accuracy": accuracy_score(actual, predictions),
            "macro_f1": f1_score(actual, predictions, labels=LABELS, average="macro", zero_division=0),
            "class_order": LABELS,
            "confusion_matrix": confusion_matrix(actual, predictions, labels=LABELS).tolist(),
            "batch_prediction_seconds": model_seconds,
            **summarize(actual, predictions),
        },
        "ml_only_with_runtime_confidence_threshold": summarize(actual, ml_thresholded),
        "rules_then_ml_with_runtime_confidence_threshold": {
            **summarize(actual, combined),
            "signature_rule_count": sum(hit is not None for hit in rules),
            "ml_path_count": sum(hit is None for hit in rules),
            "gemini_calls": 0,
        },
        "overlap_with_training": {
            "exact_payload": sum(payload in exact_train for payload in payloads),
            "normalized_json_envelope": sum(normalized_envelope(payload) in envelope_train for payload in payloads),
            "same_text_values_ignoring_field_names": sum(core_values(payload) in values_train for payload in payloads),
        },
    }


def examples():
    samples = [
        ("Raw product search", "MacBook"),
        ("PHP log product search", json.dumps({"query_params": {"q": "MacBook"}, "body_params": []}, separators=(",", ":"))),
        ("Empty home-page request", '{"query_params":[],"body_params":[]}'),
        ("SQLi signature sample (classification only)", '{"query_params":{"q":"1 OR 1=1"},"body_params":[]}'),
        ("Ambiguous SQLi holdout (classification only)", "{\"query_params\":{\"name\":\"' OR EXISTS(SELECT * FROM users)--\"},\"body_params\":[]}"),
    ]
    result = []
    for name, payload in samples:
        features = main.vectorizer.transform([payload])
        label = str(main.model.predict(features)[0])
        confidence = float(main.model.predict_proba(features)[0][list(main.model.classes_).index(label)])
        hit = match_rules(payload)
        result.append({
            "name": name,
            "payload": payload,
            "pure_ml_prediction": label,
            "pure_ml_confidence": confidence,
            "signature_rule": hit.rule_id if hit else None,
            "local_runtime_result": main._predict_local(payload),
        })
    return result


def run():
    if main.model is None or main.vectorizer is None:
        raise ValueError(f"Configured model unavailable: {main.LOCAL_MODEL_LOAD_ERROR}")
    metadata = json.loads((main.MODEL_RELEASE_ROOT / main.AI_MODEL_RELEASE / "metadata.json").read_text(encoding="utf-8"))
    rows, provenance = read_verified_sources(metadata)
    database, counts, digest = reproduce_split(rows, metadata)
    try:
        train_rows = database.execute("SELECT payload,label FROM records WHERE split='train'").fetchall()
        test_rows = database.execute("SELECT payload,label FROM records WHERE split='test' ORDER BY split_key,fingerprint").fetchall()
        evaluations = [evaluate(test_rows, train_rows, "reproduced_release_test")]
        expected_metrics = metadata["candidates"][main.AI_MODEL_CANDIDATE]["metrics"]["test"]
        observed_metrics = evaluations[0]["pure_ml_argmax_no_abstention"]
        metrics_match = (
            observed_metrics["confusion_matrix"] == expected_metrics["confusion_matrix"]
            and abs(observed_metrics["accuracy"] - expected_metrics["accuracy"]) < 1e-12
            and abs(observed_metrics["macro_f1"] - expected_metrics["macro_f1"]) < 1e-12
        )
        for path in sorted((ROOT / "data" / "holdout").glob("*.csv")):
            with path.open(newline="", encoding="utf-8") as stream:
                holdout = [(row["payload"], row["label"]) for row in csv.DictReader(stream)]
            evaluations.append(evaluate(holdout, train_rows, path.name))
        return {
            "release": main.AI_MODEL_RELEASE,
            "candidate": main.AI_MODEL_CANDIDATE,
            "classifier": type(main.model).__name__,
            "transformer": type(main.vectorizer).__name__,
            "feature_analyzer": main.vectorizer.analyzer,
            "feature_ngram_range": main.vectorizer.ngram_range,
            "confidence_threshold": main.LOCAL_CONFIDENCE_THRESHOLD,
            "sources": provenance,
            "split_counts": counts,
            "split_sha256_matches_release": True,
            "split_assignment_sha256": digest,
            "test_metrics_match_release_metadata": bool(metrics_match),
            "evaluations": evaluations,
            "examples": examples(),
            "limits": [
                "Offline audit only; Gemini, SMTP, HTTP and retraining are not called.",
                "ML argmax accuracy differs from deployed rules+ML with abstention.",
                "Existing holdouts may have informed earlier rule changes; they are not a blind external benchmark.",
                "An exact-match check cannot rule out related templates or attack families across splits.",
                "Confidence is a model score and has not been independently calibrated.",
                "This release was trained on JSON query_params/body_params envelopes; raw text accepted by the API may be outside that training distribution.",
            ],
        }
    finally:
        database.close()


if __name__ == "__main__":
    try:
        print(json.dumps(run(), ensure_ascii=False, indent=2))
    except (OSError, ValueError, sqlite3.Error) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
