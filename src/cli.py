import json
from typing import List
from pathlib import Path
from .conflict_detector import detect_conflict, extract_labels
from .reasoner import analyze_disagreement


def load_jsonl(path: str) -> List[dict]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                out.append(json.loads(line))
    return out


def process_dataset(input_path: str, output_path: str):
    data = load_jsonl(input_path)
    out = []
    for s in data:
        det = detect_conflict(s)
        if det["is_conflict"]:
            analysis = analyze_disagreement(det)
            det["conflict_reason"] = analysis["conflict_reason"]
            det["suggested_label"] = {
                "label": analysis["suggested_label"],
                "confidence": analysis["confidence"],
                "explanation": analysis["explanation"],
            }
            out.append(det)

    Path(output_path).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()
    res = process_dataset(args.input, args.output)
    print(f"Wrote {len(res)} conflict items to {args.output}")
