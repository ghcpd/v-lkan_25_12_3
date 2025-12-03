from __future__ import annotations

from typing import Iterable, Dict
from .models import OutputSample


def summarize(samples: Iterable[OutputSample]) -> Dict:
    samples = list(samples)
    total = len(samples)
    conflicts = [s for s in samples if s.is_conflict]
    conflict_count = len(conflicts)

    intent_conflicts = sum(1 for s in conflicts if "intent" in s.conflict_attributes)
    urgency_conflicts = sum(1 for s in conflicts if "urgency" in s.conflict_attributes)

    return {
        "total": total,
        "conflicts": conflict_count,
        "conflict_rate": round(conflict_count / total, 3) if total else 0,
        "intent_conflicts": intent_conflicts,
        "urgency_conflicts": urgency_conflicts,
    }
