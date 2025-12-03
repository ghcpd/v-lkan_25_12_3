# Quick Reference Guide

## 🚀 Running the System

### Using Virtual Environment (Current Setup)
```cmd
# Run tests
venv\Scripts\python.exe test_suite.py

# Process dataset
venv\Scripts\python.exe main.py

# View demo
venv\Scripts\python.exe demo.py
```

### Using Your Python
```cmd
# Replace with your Python path
D:\package\venv310\Scripts\python.exe test_suite.py
D:\package\venv310\Scripts\python.exe main.py
D:\package\venv310\Scripts\python.exe demo.py
```

## 📊 Output Files

| File | Description | Sample Count |
|------|-------------|--------------|
| `conflict_analysis_results.jsonl` | All processed samples | 50 |
| `conflicts_only.jsonl` | Only conflict samples | 7 |
| `summary_report.txt` | Statistics summary | - |
| `test_report.txt` | Test execution report | - |

## 📋 Input/Output Format

### Input Format
```json
{
  "id": "TICK-0001",
  "text": "Sample text",
  "annotations": [
    {"annotator": "ann_01", "intent": "...", "urgency": "..."},
    {"annotator": "ann_02", "intent": "...", "urgency": "..."},
    {"annotator": "ann_03", "intent": "...", "urgency": "..."}
  ]
}
```

### Output Format
```json
{
  "id": "TICK-0001",
  "text": "Sample text",
  "labels": [
    {"annotator": "ann_01", "label": "intent:... | urgency:..."},
    {"annotator": "ann_02", "label": "intent:... | urgency:..."}
  ],
  "is_conflict": true/false,
  "conflict_reason": "Explanation or null",
  "suggested_label": "intent:... | urgency:...",
  "confidence": 85.5,
  "reasoning": "Detailed explanation"
}
```

## 🎯 Key Metrics

### Current Dataset Results
- **Total Samples**: 50
- **Conflicts**: 7 (14%)
- **No Conflicts**: 43 (86%)
- **Test Pass Rate**: 100% (20/20)

### Conflict Types
- Intent only: 1
- Urgency only: 0
- Both fields: 6

## 🔧 Troubleshooting

### Python not found
```cmd
# Use full path to Python
D:\package\venv310\Scripts\python.exe <script.py>

# Or activate venv first
venv\Scripts\activate
python <script.py>
```

### Import errors
```cmd
# Ensure you're in the correct directory
cd d:\Downloads\2\Claude-Sonnet-4.5\v-lkan_25_12_3
```

### File not found
```cmd
# Check current directory
dir

# Should see: tickets_label.jsonl, main.py, etc.
```

## 📚 Module Usage

### Process Single Sample
```python
from main import AnnotationProcessor

processor = AnnotationProcessor()
sample = {
    'id': 'TEST-001',
    'text': 'Your text here',
    'annotations': [...]
}
result = processor.process_sample(sample)
print(result['suggested_label'])
```

### Process Dataset
```python
from main import AnnotationProcessor

processor = AnnotationProcessor()
stats = processor.process_dataset(
    'input.jsonl',
    'output.jsonl'
)
print(f"Conflicts: {stats['conflict_samples']}")
```

### Detect Conflicts Only
```python
from conflict_detector import ConflictDetector

detector = ConflictDetector()
annotations = [...]
has_conflict = detector.has_conflict(annotations)
```

## 🎓 Understanding the Output

### Confidence Levels
- **100%**: Unanimous decision
- **75-99%**: Strong contextual evidence
- **50-74%**: Majority vote with some ambiguity
- **< 50%**: Split decision, low confidence

### Conflict Reasons
- **Ambiguous text**: Contains "but", "however", etc.
- **Multi-aspect**: Multiple issues in one text
- **Overlapping intents**: Similar categories
- **Short text**: Limited context
- **Long text**: Multiple details

## ✅ Validation Checklist

- [x] Virtual environment created
- [x] All tests passing (20/20)
- [x] Dataset processed successfully
- [x] Output files generated
- [x] Demo runs without errors
- [x] Documentation complete

## 🎉 Success Indicators

✅ Test report shows: "Success Rate: 100.00%"
✅ Summary report shows: "Total Samples Processed: 50"
✅ Conflicts file contains: 7 samples
✅ Demo runs and displays results

---

**System Status: READY FOR PRODUCTION** ✅
