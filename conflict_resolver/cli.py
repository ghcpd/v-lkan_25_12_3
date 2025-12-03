from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List

from .io_utils import load_jsonl, dump_jsonl
from .detector import detect_conflicts
from .analyzer import analyze_conflict
from .suggester import suggest_label
from .models import OutputSample, OutputLabel
from . import report as report_module


def process_samples(samples) -> List[OutputSample]:
    outputs: List[OutputSample] = []
    for sample in samples:
        is_conflict, conflict_attrs, unique = detect_conflicts(sample)
        conflict_reason = analyze_conflict(sample, conflict_attrs, unique) if is_conflict else None
        suggested = suggest_label(sample)
        labels = [OutputLabel(annotator=a.annotator, label={"intent": a.intent, "urgency": a.urgency}) for a in sample.annotations]
        outputs.append(
            OutputSample(
                id=sample.id,
                text=sample.text,
                labels=labels,
                is_conflict=is_conflict,
                conflict_reason=conflict_reason,
                conflict_attributes=conflict_attrs,
                unique_labels=unique,
                suggested_label=suggested,
            )
        )
    return outputs


def write_report(report_path: Path, outputs: List[OutputSample]):
    summary = report_module.summarize(outputs)
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Detect and resolve label conflicts in JSONL dataset")
    parser.add_argument("--input", required=True, help="Input JSONL file or directory of JSONL files")
    parser.add_argument("--output", required=True, help="Output JSONL file with processed samples")
    parser.add_argument("--conflicts-output", help="Output JSONL file containing only conflicts")
    parser.add_argument("--report", help="Path to write JSON summary report")

    args = parser.parse_args()

    input_path = Path(args.input)
    files: List[Path] = []
    if input_path.is_dir():
        files = sorted(input_path.glob("*.jsonl"))
    else:
        files = [input_path]

    all_outputs: List[OutputSample] = []
    for f in files:
        samples = load_jsonl(f)
        outputs = process_samples(samples)
        all_outputs.extend(outputs)

    dump_jsonl(args.output, all_outputs)

    if args.conflicts_output:
        conflicts_only = [s for s in all_outputs if s.is_conflict]
        dump_jsonl(args.conflicts_output, conflicts_only)

    if args.report:
        write_report(Path(args.report), all_outputs)


if __name__ == "__main__":
    main()
