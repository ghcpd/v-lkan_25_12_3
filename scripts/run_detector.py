#!/usr/bin/env python
import argparse
from pathlib import Path
from conflict_detector.detector import process_file


def main():
    p = argparse.ArgumentParser(description='Multi-Annotator Conflict Detector')
    p.add_argument('input', help='Input JSONL file (samples)')
    p.add_argument('-o','--output', default='conflicts_output.jsonl', help='Output JSONL file (default: conflicts_output.jsonl)')
    p.add_argument('--all', action='store_true', help='Output all transformed samples (including non-conflicts)')
    args = p.parse_args()

    infile = Path(args.input)
    if not infile.exists():
        print(f"Input file not found: {infile}")
        raise SystemExit(1)

    result = process_file(str(infile), str(args.output), conflict_only=not args.all)
    print('Done. Summary:')
    print(result)


if __name__ == '__main__':
    main()
