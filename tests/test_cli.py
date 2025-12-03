import json
import subprocess
import sys
from pathlib import Path


def read_lines(path: Path):
    return path.read_text(encoding="utf-8").strip().splitlines()


def test_cli_end_to_end(tmp_path):
    output = tmp_path / "out.jsonl"
    conflicts_output = tmp_path / "conflicts.jsonl"
    report = tmp_path / "report.json"

    cmd = [
        sys.executable,
        "-m",
        "conflict_resolver.cli",
        "--input",
        "tests/fixtures/sample.jsonl",
        "--output",
        str(output),
        "--conflicts-output",
        str(conflicts_output),
        "--report",
        str(report),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr

    out_lines = read_lines(output)
    conf_lines = read_lines(conflicts_output)

    assert len(out_lines) == 3
    assert len(conf_lines) == 1

    report_obj = json.loads(report.read_text(encoding="utf-8"))
    assert report_obj["total"] == 3
    assert report_obj["conflicts"] == 1
    assert "intent_conflicts" in report_obj
    assert "urgency_conflicts" in report_obj
