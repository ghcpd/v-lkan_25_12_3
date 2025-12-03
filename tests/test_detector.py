from conflict_resolver.io_utils import load_jsonl
from conflict_resolver.detector import detect_conflicts


def test_detect_conflicts():
    samples = load_jsonl("tests/fixtures/sample.jsonl")
    s1, s2, s3 = samples

    is_conflict1, attrs1, unique1 = detect_conflicts(s1)
    assert is_conflict1 is False
    assert attrs1 == []

    is_conflict3, attrs3, unique3 = detect_conflicts(s3)
    assert is_conflict3 is False
    assert attrs3 == []

    is_conflict2, attrs2, unique2 = detect_conflicts(s2)
    assert is_conflict2 is True
    assert "intent" in attrs2
    assert "urgency" in attrs2
    assert set(unique2["intent"]) == {"billing_issue", "bug_report"}
