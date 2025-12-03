# Multi-Annotator Dataset Conflict Detection

## Overview
- Detect conflicts among annotator labels in JSONL datasets.
- Analyze disagreement causes using text cues and label divergence.
- Suggest resolved labels with confidence and explanations.
- Output full dataset plus conflicts-only subset and summary report.

## Install
```bash
python -m venv .venv
# Windows
. .venv/Scripts/activate
# Linux/macOS
source .venv/bin/activate
pip install -r requirements.txt
```
Alternatively: `bash setup.sh`

## Usage
```bash
python -m conflict_resolver.cli \
  --input tickets_label.jsonl \
  --output outputs.jsonl \
  --conflicts-output conflicts.jsonl \
  --report report.json
```

### Output schema (`outputs.jsonl`)
```json
{
  "id": "<id>",
  "text": "<text>",
  "labels": [{"annotator": "A1", "label": {"intent": "...", "urgency": "..."}}],
  "is_conflict": true,
  "conflict_reason": "<string or null>",
  "conflict_attributes": ["intent", "urgency"],
  "unique_labels": {"intent": [..], "urgency": [..]},
  "suggested_label": {
    "intent": "...",
    "urgency": "...",
    "majority_label": {"intent": "...", "urgency": "..."},
    "confidence": 0.8,
    "confidence_reasoning": "...",
    "explanation": "..."
  }
}
```

## Tests
```bash
pytest
```

## Docker
```bash
docker build -t conflict-resolver .
docker run --rm -v $PWD:/app conflict-resolver \
  --input tickets_label.jsonl \
  --output /app/outputs.jsonl \
  --conflicts-output /app/conflicts.jsonl \
  --report /app/report.json
```

## Reports
See `reports/test_report_template.md` for a ready-to-fill template.
