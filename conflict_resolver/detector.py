from __future__ import annotations

from typing import List, Dict, Tuple
from .models import InputSample


ATTRIBUTES = ["intent", "urgency"]


def detect_conflicts(sample: InputSample) -> Tuple[bool, List[str], Dict[str, List[str]]]:
    """
    Return is_conflict flag, list of conflicting attributes, and unique labels per attribute.
    """
    unique = {attr: list({getattr(a, attr) for a in sample.annotations}) for attr in ATTRIBUTES}
    conflict_attrs = [attr for attr, vals in unique.items() if len(vals) > 1]
    is_conflict = len(conflict_attrs) > 0
    return is_conflict, conflict_attrs, unique
