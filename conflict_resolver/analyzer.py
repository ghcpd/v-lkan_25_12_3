from __future__ import annotations

import re
from typing import Dict, List, Tuple

from .models import InputSample

# Keyword heuristics per intent
INTENT_KEYWORDS: Dict[str, List[str]] = {
    "billing_issue": [
        "refund",
        "payment",
        "billed",
        "charged",
        "invoice",
        "billing",
        "auto-renew",
        "auto renew",
        "renewal",
        "payment failed",
        "payment fail",
    ],
    "bug_report": [
        "crash",
        "error",
        "bug",
        "blank",
        "won't open",
        "wont open",
        "not open",
        "wrong information",
        "wrong info",
        "app won't",
        "app wont",
    ],
    "account_issue": [
        "account",
        "login",
        "password",
        "verification",
        "locked",
        "delete my account",
        "recover",
    ],
    "general_inquiry": [
        "know",
        "inquire",
        "what is",
        "return policy",
        "phone number",
        "number",
        "how do i",
    ],
    "subscription_issue": [
        "subscription",
        "cancel",
        "auto-renew",
        "auto renew",
        "activate",
        "renewal",
        "plan",
    ],
}

URGENCY_KEYWORDS: Dict[str, List[str]] = {
    "critical": ["crash", "error", "critical", "won't open", "wont open"],
    "high": ["urgent", "please", "immediately", "assist", "help", "failed"],
    "medium": ["retry", "failed", "cannot", "can't", "cant"],
    "low": ["know", "inquire", "what", "when", "how"],
}


def find_intent_candidates(text: str) -> List[str]:
    t = text.lower()
    found = []
    for intent, kws in INTENT_KEYWORDS.items():
        if any(k in t for k in kws):
            found.append(intent)
    return found


def find_urgency_candidates(text: str) -> List[str]:
    t = text.lower()
    found = []
    for urgency, kws in URGENCY_KEYWORDS.items():
        if any(k in t for k in kws):
            found.append(urgency)
    return found


def analyze_conflict(
    sample: InputSample,
    conflict_attrs: List[str],
    unique: Dict[str, List[str]],
) -> str:
    """
    Produce a human-readable conflict reason based on diverging labels and text cues.
    """
    pieces: List[str] = []
    intents_in_text = find_intent_candidates(sample.text)
    urgency_in_text = find_urgency_candidates(sample.text)

    if "intent" in conflict_attrs:
        pieces.append(f"Annotators disagree on intent: {unique['intent']}.")
        if len(intents_in_text) > 1:
            pieces.append(
                f"Text mentions multiple aspects ({intents_in_text}), suggesting ambiguity or mixed intents."
            )
        elif len(intents_in_text) == 1 and intents_in_text[0] not in unique["intent"]:
            pieces.append(
                f"Text cues ({intents_in_text[0]}) differ from provided intents, hinting at guideline mismatch."
            )
        elif len(intents_in_text) == 0:
            pieces.append("Text is generic; intent classification may be ambiguous.")

    if "urgency" in conflict_attrs:
        pieces.append(f"Annotators disagree on urgency: {unique['urgency']}.")
        if len(urgency_in_text) > 1:
            pieces.append(
                f"Text contains signals for multiple urgency levels ({urgency_in_text}), causing disagreement."
            )
        elif len(urgency_in_text) == 0:
            pieces.append("Urgency cues are weak; guidelines may be unclear.")

    return " ".join(pieces)


__all__ = ["analyze_conflict", "find_intent_candidates", "find_urgency_candidates", "INTENT_KEYWORDS", "URGENCY_KEYWORDS"]
