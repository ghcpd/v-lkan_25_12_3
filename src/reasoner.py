from collections import Counter
from typing import Dict, Any, List, Tuple


def _majority_vote(items: List[str]) -> Tuple[str, float, Dict[str, int]]:
    counts = Counter(items)
    most_common, count = counts.most_common(1)[0]
    total = len(items)
    confidence = count / total
    return most_common, confidence, dict(counts)


def analyze_disagreement(sample: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze per-field disagreements (intent, urgency) and suggest resolved label + confidence.

    Returns a dict with conflict_reason, suggested_label (dict), per-field confidence and explanation.
    """
    labels = [l["label"] for l in sample["labels"]]
    intents = [lbl.get("intent") for lbl in labels]
    urgencies = [lbl.get("urgency") for lbl in labels]

    intent_choice, intent_conf, intent_counts = _majority_vote(intents)
    urg_choice, urg_conf, urg_counts = _majority_vote(urgencies)

    reasons: List[str] = []
    if len(set(intents)) > 1 and len(set(urgencies)) > 1:
        reasons.append("Disagreement on both intent and urgency — likely ambiguous or multi-aspect text.")
    elif len(set(intents)) > 1:
        reasons.append("Disagreement on intent — text may be ambiguous or contain multiple intents.")
    elif len(set(urgencies)) > 1:
        reasons.append("Disagreement on urgency — annotators differ on perceived severity/time-sensitivity.")

    # Additional heuristics
    if intent_conf < 0.6:
        reasons.append("Low intent confidence suggests guidelines may be unclear for intents.")
    if urg_conf < 0.6:
        reasons.append("Low urgency confidence suggests urgency criteria are ambiguous.")

    suggested = {"intent": intent_choice, "urgency": urg_choice}
    # Overall confidence is geometric mean of per-field confidences to penalize low confidence in either.
    overall_confidence = (intent_conf * urg_conf) ** 0.5

    explanation = (
        f"Intent votes: {intent_counts} -> '{intent_choice}' (confidence={intent_conf:.2f}); "
        f"Urgency votes: {urg_counts} -> '{urg_choice}' (confidence={urg_conf:.2f})."
    )

    return {
        "conflict_reason": " ".join(reasons) if reasons else None,
        "suggested_label": suggested,
        "confidence": overall_confidence,
        "explanation": explanation,
        "per_field": {
            "intent": {"choice": intent_choice, "confidence": intent_conf, "counts": intent_counts},
            "urgency": {"choice": urg_choice, "confidence": urg_conf, "counts": urg_counts},
        },
    }
