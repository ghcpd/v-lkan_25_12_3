from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from .models import Annotation, InputSample, OutputSample


def load_jsonl(path: str | Path) -> List[InputSample]:
    samples: List[InputSample] = []
    with Path(path).open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            annotations = [Annotation(**ann) for ann in obj.get("annotations", [])]
            samples.append(InputSample(id=obj["id"], text=obj["text"], annotations=annotations))
    return samples


def dump_jsonl(path: str | Path, samples: Iterable[OutputSample]) -> None:
    with Path(path).open("w", encoding="utf-8") as f:
        for s in samples:
            f.write(json.dumps(_outputsample_to_dict(s), ensure_ascii=False) + "\n")


def _outputsample_to_dict(sample: OutputSample) -> dict:
    return {
        "id": sample.id,
        "text": sample.text,
        "labels": [
            {"annotator": lbl.annotator, "label": lbl.label} for lbl in sample.labels
        ],
        "is_conflict": sample.is_conflict,
        "conflict_reason": sample.conflict_reason,
        "conflict_attributes": sample.conflict_attributes,
        "unique_labels": sample.unique_labels,
        "suggested_label": {
            "intent": sample.suggested_label.intent,
            "urgency": sample.suggested_label.urgency,
            "majority_label": sample.suggested_label.majority_label,
            "confidence": sample.suggested_label.confidence,
            "confidence_reasoning": sample.suggested_label.confidence_reasoning,
            "explanation": sample.suggested_label.explanation,
        },
    }
