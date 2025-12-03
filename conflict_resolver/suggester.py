from __future__ import annotations

from collections import Counter
from typing import Dict, Tuple

from .models import InputSample, SuggestedLabel
from .analyzer import find_intent_candidates, find_urgency_candidates


def _majority_with_confidence(values) -> Tuple[str, float, Counter]:
    counter = Counter(values)
    most_common = counter.most_common()
    top_label, top_count = most_common[0]
    total = sum(counter.values())
    conf = top_count / total if total else 0.0
    tie = len(most_common) > 1 and most_common[1][1] == top_count
    if tie:
        conf -= 0.2  # penalize tie
    return top_label, max(conf, 0.0), counter


def suggest_label(sample: InputSample) -> SuggestedLabel:
    intents = [a.intent for a in sample.annotations]
    urgencies = [a.urgency for a in sample.annotations]

    intent_label, intent_conf, intent_counts = _majority_with_confidence(intents)
    urgency_label, urgency_conf, urgency_counts = _majority_with_confidence(urgencies)

    text_intents = find_intent_candidates(sample.text)
    text_urgencies = find_urgency_candidates(sample.text)

    # Adjust confidence based on text evidence
    if text_intents and intent_label in text_intents:
        intent_conf = min(intent_conf + 0.1, 1.0)
    elif text_intents and intent_label not in text_intents:
        intent_conf = max(intent_conf - 0.15, 0.0)

    if text_urgencies and urgency_label in text_urgencies:
        urgency_conf = min(urgency_conf + 0.1, 1.0)
    elif text_urgencies and urgency_label not in text_urgencies:
        urgency_conf = max(urgency_conf - 0.15, 0.0)

    confidence = round((intent_conf + urgency_conf) / 2, 3)

    confidence_reasoning = (
        f"Intent majority {intent_label} ({intent_counts[intent_label]}/{len(intents)}), "
        f"Urgency majority {urgency_label} ({urgency_counts[urgency_label]}/{len(urgencies)}). "
        f"Text hints: intents={text_intents or 'none'}, urgencies={text_urgencies or 'none'}."
    )

    explanation = (
        f"Selected intent '{intent_label}' and urgency '{urgency_label}' using majority voting "
        f"with adjustments from text cues."
    )

    return SuggestedLabel(
        intent=intent_label,
        urgency=urgency_label,
        majority_label={"intent": intent_label, "urgency": urgency_label},
        confidence=confidence,
        confidence_reasoning=confidence_reasoning,
        explanation=explanation,
    )


__all__ = ["suggest_label"]
