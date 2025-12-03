from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class Annotation:
    annotator: str
    intent: str
    urgency: str


@dataclass
class InputSample:
    id: str
    text: str
    annotations: List[Annotation]


@dataclass
class OutputLabel:
    annotator: str
    label: Dict[str, str]


@dataclass
class SuggestedLabel:
    intent: str
    urgency: str
    majority_label: Dict[str, str]
    confidence: float
    confidence_reasoning: str
    explanation: str


@dataclass
class OutputSample:
    id: str
    text: str
    labels: List[OutputLabel]
    is_conflict: bool
    conflict_reason: Optional[str]
    conflict_attributes: List[str]
    unique_labels: Dict[str, List[str]]
    suggested_label: SuggestedLabel


__all__ = [
    "Annotation",
    "InputSample",
    "OutputLabel",
    "SuggestedLabel",
    "OutputSample",
]
