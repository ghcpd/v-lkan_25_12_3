from collections import Counter
from typing import Dict, Iterable, List, Any

from .models import Record
from .heuristics import infer_labels, detect_mixed_aspects, is_ambiguous
from .utils import write_jsonl


def detect_conflict(record: Record) -> bool:
    signatures = {ann.label_signature() for ann in record.annotations}
    return len(signatures) > 1


def majority_label(record: Record) -> str:
    counts = Counter([ann.label_signature() for ann in record.annotations])
    if not counts:
        return ""
    max_count = max(counts.values()) if counts else 0
    # If tie, return empty string
    winners = [sig for sig, c in counts.items() if c == max_count]
    if len(winners) > 1:
        return ""
    return winners[0]


def conflict_reason(record: Record) -> str:
    if not detect_conflict(record):
        return None
    text = record.text
    if detect_mixed_aspects(text):
        return "Mixed aspects detected in text (multiple intent cues), leading to disagreement."
    if is_ambiguous(text):
        return "Ambiguous phrasing (generic issue terms) without clear intent cues."
    return "Possible inconsistent annotation guidelines or subjective judgment."


def resolve_label(record: Record) -> Dict[str, Any]:
    maj = majority_label(record)
    heuristic = infer_labels(record.text)
    suggested = maj or heuristic.predicted and label_dict_to_signature(heuristic.predicted) or ""
    explanation_parts = []

    if maj:
        explanation_parts.append(f"Majority label: {maj}")
    if heuristic.predicted:
        explanation_parts.append(
            f"Heuristic prediction: {label_dict_to_signature(heuristic.predicted)} (confidence={heuristic.confidence()})"
        )
    # If heuristic disagrees with majority but has higher confidence (>=medium), prefer heuristic even without annotator conflict
    if heuristic.predicted:
        heuristic_sig = label_dict_to_signature(heuristic.predicted)
        if maj and heuristic_sig != maj and heuristic.confidence() in {"high", "medium"}:
            suggested = heuristic_sig
            explanation_parts.append("Heuristic overrides majority due to stronger text cues.")
        elif not maj and detect_conflict(record):
            suggested = heuristic_sig
            explanation_parts.append("No clear majority; using heuristic cues.")
    # fallback
    if not suggested and heuristic.predicted:
        suggested = label_dict_to_signature(heuristic.predicted)
    if not suggested and maj:
        suggested = maj

    explanation = " ".join(explanation_parts).strip() or None

    return {
        "suggested_label": suggested or None,
        "explanation": explanation,
        "majority_label": maj or None,
        "confidence": heuristic.confidence(),
    }


def label_dict_to_signature(label_fields: Dict[str, Any]) -> str:
    parts = [f"{k}={label_fields.get(k)}" for k in sorted(label_fields.keys())]
    return "|".join(parts)


def render_output_record(record: Record) -> Dict[str, Any]:
    conflict = detect_conflict(record)
    resolution = resolve_label(record)
    return {
        "id": record.id,
        "text": record.text,
        "labels": [
            {"annotator": ann.annotator, "label": ann.label_signature()} for ann in record.annotations
        ],
        "is_conflict": conflict,
        "conflict_reason": conflict_reason(record),
        "suggested_label": resolution.get("suggested_label"),
        "suggested_label_explanation": resolution.get("explanation"),
        "majority_label": resolution.get("majority_label"),
        "confidence": resolution.get("confidence"),
    }


def process_records(records: Iterable[Record], conflicts_only: bool = False) -> List[Dict[str, Any]]:
    outputs = []
    for rec in records:
        out = render_output_record(rec)
        if not conflicts_only or out["is_conflict"]:
            outputs.append(out)
    return outputs


def process_jsonl_file(input_path: str, output_path: str, conflicts_only: bool = False) -> None:
    from .utils import load_records

    records = load_records(input_path)
    outputs = process_records(records, conflicts_only=conflicts_only)
    write_jsonl(output_path, outputs)
