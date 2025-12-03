from conflict_resolver.io_utils import load_jsonl
from conflict_resolver.suggester import suggest_label


def test_suggest_label_conflict():
    samples = load_jsonl("tests/fixtures/sample.jsonl")
    s2 = samples[1]
    suggested = suggest_label(s2)

    assert suggested.intent == "billing_issue"  # majority and text mention payment
    assert suggested.urgency in {"high", "medium"}
    assert 0 <= suggested.confidence <= 1
    assert "Intent majority" in suggested.confidence_reasoning
    assert "Text hints" in suggested.confidence_reasoning
