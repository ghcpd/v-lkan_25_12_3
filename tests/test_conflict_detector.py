import json
from pathlib import Path

import pytest

from conflict_detector.models import Record
from conflict_detector.logic import detect_conflict, process_records, resolve_label, conflict_reason
from conflict_detector.reports import generate_report


def make_record(annotations, text="sample text", rid="RID"):
    raw = {
        "id": rid,
        "text": text,
        "annotations": annotations,
    }
    return Record.from_raw(raw)


def test_detect_conflict_false():
    rec = make_record([
        {"annotator": "a1", "intent": "bug_report", "urgency": "high"},
        {"annotator": "a2", "intent": "bug_report", "urgency": "high"},
    ])
    assert detect_conflict(rec) is False


def test_detect_conflict_true():
    rec = make_record([
        {"annotator": "a1", "intent": "bug_report", "urgency": "high"},
        {"annotator": "a2", "intent": "billing_issue", "urgency": "medium"},
    ])
    assert detect_conflict(rec) is True


def test_process_records_conflicts_only_filters():
    recs = [
        make_record([
            {"annotator": "a1", "intent": "bug_report", "urgency": "high"},
            {"annotator": "a2", "intent": "bug_report", "urgency": "high"},
        ], rid="R1"),
        make_record([
            {"annotator": "a1", "intent": "bug_report", "urgency": "high"},
            {"annotator": "a2", "intent": "billing_issue", "urgency": "medium"},
        ], rid="R2"),
    ]
    outputs = process_records(recs, conflicts_only=True)
    ids = [o["id"] for o in outputs]
    assert ids == ["R2"]


def test_resolve_label_prefers_heuristic_when_crash_over_majority():
    rec = make_record([
        {"annotator": "a1", "intent": "billing_issue", "urgency": "medium"},
        {"annotator": "a2", "intent": "billing_issue", "urgency": "medium"},
        {"annotator": "a3", "intent": "billing_issue", "urgency": "medium"},
    ], text="The app crashes during login and payment.", rid="R3")
    res = resolve_label(rec)
    assert res["suggested_label"].startswith("intent=bug_report")
    assert "Heuristic" in (res.get("explanation") or "")


def test_conflict_reason_provides_explanation():
    rec = make_record([
        {"annotator": "a1", "intent": "billing_issue", "urgency": "medium"},
        {"annotator": "a2", "intent": "bug_report", "urgency": "medium"},
    ], text="Payment failed with error", rid="R4")
    reason = conflict_reason(rec)
    assert reason is not None
    assert any(keyword in reason.lower() for keyword in ["mixed", "ambiguous", "guideline"])


def test_batch_processing_multiple_records(tmp_path: Path):
    # create a temporary jsonl
    records = [
        {"id": "R1", "text": "app crash", "annotations": [
            {"annotator": "a1", "intent": "bug_report", "urgency": "high"},
            {"annotator": "a2", "intent": "bug_report", "urgency": "high"},
        ]},
        {"id": "R2", "text": "refund issue", "annotations": [
            {"annotator": "a1", "intent": "billing_issue", "urgency": "medium"},
            {"annotator": "a2", "intent": "billing_issue", "urgency": "medium"},
        ]},
        {"id": "R3", "text": "crash during payment", "annotations": [
            {"annotator": "a1", "intent": "bug_report", "urgency": "critical"},
            {"annotator": "a2", "intent": "billing_issue", "urgency": "high"},
        ]},
    ]
    in_path = tmp_path / "input.jsonl"
    out_path = tmp_path / "output.jsonl"
    with in_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")

    from conflict_detector.logic import process_jsonl_file

    process_jsonl_file(str(in_path), str(out_path), conflicts_only=True)
    outs = [json.loads(line) for line in out_path.read_text(encoding="utf-8").splitlines()]
    assert len(outs) == 1  # only R3 has conflict
    assert outs[0]["id"] == "R3"


def test_generate_report(tmp_path: Path):
    outputs = [
        {
            "id": "R1",
            "text": "app crash",
            "labels": [],
            "is_conflict": True,
            "suggested_label": "intent=bug_report|urgency=high",
        }
    ]
    report_path = tmp_path / "report.md"
    generate_report(outputs, str(report_path))
    content = report_path.read_text(encoding="utf-8")
    assert "Conflicts detected" in content


def test_template_exists():
    template_path = Path(__file__).resolve().parents[1] / "templates" / "test_report_template.md"
    assert template_path.exists()
    content = template_path.read_text(encoding="utf-8")
    assert "Conflict Detector Test Report Template" in content
