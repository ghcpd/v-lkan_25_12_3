import re
from typing import Dict, Tuple

INTENT_KEYWORDS = {
    "bug_report": [r"\bcrash(?:es)?\b", r"\bwon't open", r"\bwon’t open", r"\berror", r"\bblank screen", r"\bapp\b.*(fail|error|crash)", r"\bsystem"],
    "billing_issue": [r"\brefund", r"\bpayment", r"\bcharged", r"\bbilling", r"\binvoice", r"\bauto[- ]?renewal"],
    "subscription_issue": [r"\bsubscription", r"\bcancel", r"\brenew", r"\bactivate"],
    "account_issue": [r"\baccount", r"\blogin", r"\bpassword", r"\bverification", r"\blocked"],
    "general_inquiry": [r"\bhow do i\b", r"\bwhat is\b", r"\bwhen will\b", r"\binquiry", r"\bwant to know\b", r"\breturn policy", r"\bpromotions"],
}

URGENCY_KEYWORDS = {
    "critical": [r"\bcrash(?:es)?\b", r"\bwon't open", r"\bwon’t open", r"\bimmediately", r"\bnow", r"\basap", r"\bcritical", r"\bfailed", r"\bpayment failed", r"\bblank screen"],
    "high": [r"\burgent", r"\bplease", r"\bhelp", r"\bright away", r"\block(ed)?", r"\bcharged", r"\brefund", r"\bunlock", r"\bdid not"],
    "medium": [r"\bissue", r"\bproblem", r"\bcan you", r"\bneed to", r"\bcannot", r"\bcan't"],
    "low": [r"\bwant to know", r"\bwhen will", r"\bwhat is", r"\binquiry", r"\bhow do i", r"\breturn policy", r"\bpromotions", r"\bphone number"],
}


class HeuristicResult:
    def __init__(self, predicted: Dict[str, str], scores: Dict[str, int]):
        self.predicted = predicted
        self.scores = scores

    def confidence(self) -> str:
        # simple mapping based on max score
        max_score = max(self.scores.values()) if self.scores else 0
        if max_score >= 3:
            return "high"
        if max_score == 2:
            return "medium"
        if max_score == 1:
            return "low"
        return "none"


def _match_keywords(text: str, patterns: Dict[str, list]) -> Tuple[str, int]:
    max_label, max_score = None, 0
    for label, regexes in patterns.items():
        score = 0
        for rx in regexes:
            if re.search(rx, text, flags=re.IGNORECASE):
                score += 1
        if score > max_score:
            max_label, max_score = label, score
    return max_label, max_score


def infer_labels(text: str) -> HeuristicResult:
    text = text.lower()
    intent_label, intent_score = _match_keywords(text, INTENT_KEYWORDS)
    urgency_label, urgency_score = _match_keywords(text, URGENCY_KEYWORDS)
    predicted = {}
    scores = {}
    if intent_label:
        predicted["intent"] = intent_label
        scores["intent"] = intent_score
    if urgency_label:
        predicted["urgency"] = urgency_label
        scores["urgency"] = urgency_score
    return HeuristicResult(predicted, scores)


def detect_mixed_aspects(text: str) -> bool:
    # If text contains keywords for two or more intent categories
    matches = []
    for label, regexes in INTENT_KEYWORDS.items():
        if any(re.search(rx, text, flags=re.IGNORECASE) for rx in regexes):
            matches.append(label)
    return len(set(matches)) > 1


def is_ambiguous(text: str) -> bool:
    # Ambiguity if generic terms without strong keyword hits
    generic_words = ["issue", "problem", "error"]
    count_generic = sum(text.lower().count(w) for w in generic_words)
    # No strong matches from intents
    intent_label, intent_score = _match_keywords(text, INTENT_KEYWORDS)
    return count_generic > 0 and (intent_label is None or intent_score <= 1)
