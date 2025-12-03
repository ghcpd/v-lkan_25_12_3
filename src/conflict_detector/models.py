from dataclasses import dataclass, field
from typing import Dict, List, Any


@dataclass
class Annotation:
    annotator: str
    # label_fields contains all fields excluding the annotator id (e.g., intent, urgency)
    label_fields: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_raw(cls, raw: Dict[str, Any]) -> "Annotation":
        raw = dict(raw)
        annotator = raw.pop("annotator")
        return cls(annotator=annotator, label_fields=raw)

    def label_signature(self) -> str:
        """Return a canonical string representation of the label fields for comparisons."""
        parts = [f"{k}={self.label_fields.get(k)}" for k in sorted(self.label_fields.keys())]
        return "|".join(parts)


@dataclass
class Record:
    id: str
    text: str
    annotations: List[Annotation]

    @classmethod
    def from_raw(cls, raw: Dict[str, Any]) -> "Record":
        anns = [Annotation.from_raw(a) for a in raw.get("annotations", [])]
        return cls(id=raw["id"], text=raw["text"], annotations=anns)
