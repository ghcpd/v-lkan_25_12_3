import sys
from pathlib import Path
import json
import tempfile

# Ensure src is importable when pytest runs from repo root
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
sys.path.insert(0, str(SRC))

from conflict_detector.detector import (
    load_jsonl,
    detect_conflict,
    suggest_label,
    process_file,
    transform_sample,
    extract_conflict_samples,
)


def write_jsonl(samples, p: Path):
    with open(p, 'w', encoding='utf-8') as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + '\n')


def test_detect_conflict_simple(tmp_path):
    samples = [
        {
            'id':'1',
            'text':'App crashes when I press Save',
            'annotations':[{'annotator':'A1','intent':'bug','urgency':'high'},{'annotator':'A2','intent':'feature','urgency':'high'}]
        }
    ]
    p = tmp_path / 'in.jsonl'
    write_jsonl(samples, p)

    loaded = load_jsonl(str(p))
    assert len(loaded) == 1

    is_conf, details = detect_conflict(loaded[0])
    assert is_conf is True
    assert details['intent_conflict'] is True
    assert details['urgency_conflict'] is False


def test_suggest_label_tie_break_with_keyword(tmp_path):
    # Two annotators disagree, tie; text contains keyword 'error' (maps to 'bug')
    sample = {
        'id':'tie1',
        'text':'We get an error when attempting to login',
        'annotations':[{'annotator':'A1','intent':'feature','urgency':'low'},{'annotator':'A2','intent':'bug','urgency':'low'}]
    }

    suggestion = suggest_label(sample)
    assert 'suggested_label' in suggestion
    # check that intent chosen is likely 'bug' due to keyword
    assert 'bug' in suggestion['suggested_label'] or suggestion['suggested_label'].startswith('intent=')
    assert suggestion['explanation']['confidence'] >= 0


def test_process_file_outputs_and_conflict_only(tmp_path):
    samples = [
        {
            'id':'1','text':'short','annotations':[{'annotator':'A1','intent':'support','urgency':'low'},{'annotator':'A2','intent':'support','urgency':'low'}]
        },
        {
            'id':'2','text':'error on save','annotations':[{'annotator':'A1','intent':'bug','urgency':'high'},{'annotator':'A2','intent':'feature','urgency':'low'}]
        }
    ]
    p_in = tmp_path / 'in.jsonl'
    p_out = tmp_path / 'out.jsonl'
    write_jsonl(samples, p_in)

    summary = process_file(str(p_in), str(p_out), conflict_only=True)
    assert summary['total_samples'] == 2
    assert summary['conflicts_found'] == 1

    # read output
    out_lines = list(open(p_out, 'r', encoding='utf-8'))
    assert len(out_lines) == 1
    data = json.loads(out_lines[0])
    assert data['is_conflict'] is True
    assert 'suggested_label' in data and data['suggestion_explanation'] is not None


def test_extract_conflicts_from_many(tmp_path):
    samples = [
        {'id':'a','text':'A','annotations':[{'annotator':'A1','intent':'bug','urgency':'low'},{'annotator':'A2','intent':'bug','urgency':'low'}]},
        {'id':'b','text':'B','annotations':[{'annotator':'A1','intent':'bug','urgency':'low'},{'annotator':'A2','intent':'feature','urgency':'low'}]},
        {'id':'c','text':'C','annotations':[{'annotator':'A1','intent':'support','urgency':'low'},{'annotator':'A2','intent':'support','urgency':'high'}]},
    ]
    p = tmp_path/'in.jsonl'
    write_jsonl(samples, p)

    loaded = load_jsonl(str(p))
    conflicts = extract_conflict_samples(loaded)
    assert {s['id'] for s in conflicts} == {'b','c'}
