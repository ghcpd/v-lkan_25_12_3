from collections import Counter
from typing import List, Dict, Any, Tuple


def extract_labels(annotations: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Normalize per-annotator labels into simple dicts (annotator, intent, urgency, combined label)."""
    labels = []
    for a in annotations:
        annotator = a.get("annotator")
        intent = a.get("intent")
        urgency = a.get("urgency")
        combined = {"intent": intent, "urgency": urgency}
        labels.append({"annotator": annotator, "label": combined})
    return labels


def detect_conflict(sample: Dict[str, Any]) -> Dict[str, Any]:
    """Return detection output for a single sample including per-field conflict detection."""
    labels = extract_labels(sample.get("annotations", []))

    intents = [l["label"].get("intent") for l in labels]
    urgencies = [l["label"].get("urgency") for l in labels]

    intent_conflict = len(set(intents)) > 1
    urgency_conflict = len(set(urgencies)) > 1
    is_conf = intent_conflict or urgency_conflict

    # Attach simple counts to help reasoning later
    intent_counts = dict(Counter(intents))
    urgency_counts = dict(Counter(urgencies))

    return {
        "id": sample.get("id"),
        "text": sample.get("text"),
        "labels": labels,
        "is_conflict": is_conf,
        "conflict_details": {
            "intent_conflict": intent_conflict,
            "urgency_conflict": urgency_conflict,
            "intent_counts": intent_counts,
            "urgency_counts": urgency_counts,
        },
        "conflict_reason": None,
        "suggested_label": None,
    }


def extract_conflicts(dataset: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return list of samples where intent or urgency (or both) conflict."""
    results = []
    for s in dataset:
        det = detect_conflict(s)
        if det["is_conflict"]:
            results.append(det)
    return results
