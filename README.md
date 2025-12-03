# v-lkan_25_12_3 — Multi-Annotator Conflict Detection

This project contains a small tool for detecting label disagreements in a multi-annotator dataset (JSONL). It extracts samples where annotators disagree, analyzes reasons for conflicts, and suggests a final resolved label with reasoning.

Quick start
1. Create a Python 3.11+ virtualenv (or use Docker)
2. Install requirements: `pip install -r requirements.txt`
3. Run the CLI against your JSONL dataset (example below)

Example (root of repo):

```
python scripts/run_detector.py v-lkan_25_12_3/tickets_label.jsonl -o conflicts.jsonl
```

Outputs: a JSONL file where each entry contains:
- `id`, `text`
- `labels` (annotator -> reported label)
- `is_conflict` boolean
- `conflict_reason` (human readable)
- `suggested_label` and `suggestion_explanation`

Development & Testing
 - `setup.sh` helps create a venv and install requirements (Windows cmd)
 - `pytest` will run the unit tests in `tests/`
