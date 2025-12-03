# Multi-Annotator Dataset Conflict Detection

## Overview
This project detects label conflicts in multi-annotator JSONL datasets, explains disagreement causes, and suggests resolved labels using lightweight heuristics beyond simple majority vote.

## Quickstart
```bash
# Windows (optionally pin interpreter)
set PYTHON="D:\package\venv310\Scripts\python.exe"
setup.bat

# macOS/Linux
chmod +x setup.sh && ./setup.sh
```

Run conflict detection:
```bash
python -m conflict_detector.cli --input tickets_label.jsonl --output conflicts.jsonl --conflicts-only --report report.md
```

## Output Schema
Each record in the output JSONL contains:

- `id`, `text`
- `labels`: list of `{annotator, label}` (label canonical string like `intent=bug_report|urgency=high`)
- `is_conflict`: boolean
- `conflict_reason`: explanation when a conflict exists
- `suggested_label`: resolved label suggestion (canonical string)
- `suggested_label_explanation`: reasoning with majority vs heuristic cues
- `majority_label`: canonical majority label when unique
- `confidence`: heuristic confidence (`high|medium|low|none`)

## Tests
```bash
pytest -q
```
Generates reports via `conflict_detector.reports.generate_report`. A manual QA template lives at `templates/test_report_template.md`.

## Docker
```bash
docker build -t conflict-detector .
docker run --rm -v %cd%:/app conflict-detector --input tickets_label.jsonl --output conflicts.jsonl --conflicts-only --report report.md
```

## Package Layout
- `src/conflict_detector`: core logic, heuristics, CLI, reporting
- `tests/`: pytest suite
- `templates/test_report_template.md`: report template for manual analysis

## Notes
- Heuristics consider keywords to infer `intent` and `urgency`, preferring text cues when conflicts arise.
- Extend `/src/conflict_detector/heuristics.py` to refine rules or plug in ML models.

## Reproducibility
- `pyproject.toml` defines the package; install with `pip install -e .` after creating a venv.
- `Dockerfile` builds a slim image ready to run the CLI.
- `setup.sh` / `setup.bat` automate environment creation and installation.