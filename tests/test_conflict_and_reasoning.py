import json
from src.conflict_detector import detect_conflict, extract_conflicts
from src.reasoner import analyze_disagreement


def sample(id="1", text="t", ann=None):
    if ann is None:
        ann = [
            {"annotator": "A1", "intent": "billing", "urgency": "low"},
            {"annotator": "A2", "intent": "billing", "urgency": "low"},
            {"annotator": "A3", "intent": "billing", "urgency": "low"},
        ]
    return {"id": id, "text": text, "annotations": ann}


def test_no_conflict():
    s = sample()
    det = detect_conflict(s)
    assert det["is_conflict"] is False


def test_intent_conflict():
    ann = [
        {"annotator": "A1", "intent": "billing", "urgency": "low"},
        {"annotator": "A2", "intent": "technical", "urgency": "low"},
        {"annotator": "A3", "intent": "billing", "urgency": "low"},
    ]
    s = sample(id="2", ann=ann)
    det = detect_conflict(s)
    assert det["is_conflict"] is True
    assert det["conflict_details"]["intent_conflict"] is True
    assert det["conflict_details"]["urgency_conflict"] is False

    analysis = analyze_disagreement(det)
    assert analysis["per_field"]["intent"]["choice"] in ("billing", "technical")
    assert analysis["per_field"]["urgency"]["choice"] == "low"


def test_urgency_conflict():
    ann = [
        {"annotator": "A1", "intent": "billing", "urgency": "low"},
        {"annotator": "A2", "intent": "billing", "urgency": "high"},
        {"annotator": "A3", "intent": "billing", "urgency": "high"},
    ]
    s = sample(id="3", ann=ann)
    det = detect_conflict(s)
    assert det["is_conflict"] is True
    assert det["conflict_details"]["intent_conflict"] is False
    assert det["conflict_details"]["urgency_conflict"] is True

    analysis = analyze_disagreement(det)
    assert analysis["per_field"]["intent"]["choice"] == "billing"
    assert analysis["per_field"]["urgency"]["choice"] in ("low", "high")


def test_extract_conflicts():
    ds = [sample(), sample(id="2", ann=[
        {"annotator": "A1", "intent": "X", "urgency": "low"},
        {"annotator": "A2", "intent": "Y", "urgency": "high"},
    ])]
    out = extract_conflicts(ds)
    assert len(out) >= 1


def test_analyze_structure():
    ann = [
        {"annotator": "A1", "intent": "billing", "urgency": "low"},
        {"annotator": "A2", "intent": "technical", "urgency": "high"},
    ]
    s = sample(id="t4", ann=ann)
    det = detect_conflict(s)
    analysis = analyze_disagreement(det)
    assert "suggested_label" in analysis
    assert isinstance(analysis["confidence"], float)
    assert "explanation" in analysis
