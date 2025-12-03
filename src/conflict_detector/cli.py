import argparse
from pathlib import Path

from .logic import process_jsonl_file
from .reports import generate_report
from .utils import read_jsonl


def main():
    parser = argparse.ArgumentParser(
        description="Detect conflicts in multi-annotator JSONL datasets and suggest resolutions."
    )
    parser.add_argument("--input", required=True, help="Path to input JSONL file")
    parser.add_argument("--output", required=True, help="Path to output JSONL file")
    parser.add_argument(
        "--conflicts-only", action="store_true", help="Only include records with conflicts in the output"
    )
    parser.add_argument(
        "--report", help="Optional path to write a markdown summary report of the output", default=None
    )

    args = parser.parse_args()
    process_jsonl_file(args.input, args.output, conflicts_only=args.conflicts_only)

    if args.report:
        # read generated output and produce a report
        from .utils import read_jsonl
        outputs = list(read_jsonl(args.output))
        generate_report(outputs, args.report)


if __name__ == "__main__":
    main()
