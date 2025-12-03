"""
Main processing script for conflict detection and analysis

Usage:
    python process_dataset.py --input tickets_label.jsonl --output results/
"""

import argparse
import json
import os
from pathlib import Path
from datetime import datetime
from conflict_detector import ConflictDetector, DatasetProcessor


def ensure_output_dir(output_dir):
    """Create output directory if it doesn't exist"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)


def generate_report(analyses, output_path, detector):
    """Generate a detailed analysis report"""
    stats = detector.get_statistics(analyses)
    conflicts = detector.get_conflict_samples(analyses)
    
    report = {
        'timestamp': datetime.now().isoformat(),
        'summary': {
            'total_samples': stats['total_samples'],
            'conflict_samples': stats['conflict_samples'],
            'conflict_ratio': stats['conflict_ratio'],
            'average_confidence': stats['average_confidence']
        },
        'confidence_distribution': stats['confidence_distribution'],
        'conflict_reasons': stats['conflict_reasons'],
        'sample_conflicts': []
    }
    
    # Add detailed conflict samples
    for conflict in conflicts[:10]:  # Show first 10 conflicts
        report['sample_conflicts'].append({
            'id': conflict.id,
            'text': conflict.text[:100] + '...' if len(conflict.text) > 100 else conflict.text,
            'conflict_reason': conflict.conflict_reason,
            'suggested_label': conflict.suggested_label,
            'confidence': conflict.confidence,
            'annotator_labels': {
                label['annotator']: label.get('intent', label.get('urgency', ''))
                for label in conflict.labels
            }
        })
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(
        description='Multi-annotator conflict detection and resolution'
    )
    parser.add_argument(
        '--input', 
        default='tickets_label.jsonl',
        help='Input JSONL file path'
    )
    parser.add_argument(
        '--output',
        default='conflict_results/',
        help='Output directory for results'
    )
    parser.add_argument(
        '--fields',
        default='intent,urgency',
        help='Label fields to analyze (comma-separated)'
    )
    
    args = parser.parse_args()
    
    # Ensure output directory
    ensure_output_dir(args.output)
    
    # Parse label fields
    label_fields = [f.strip() for f in args.fields.split(',')]
    
    print(f"Loading dataset from: {args.input}")
    samples = DatasetProcessor.load_jsonl(args.input)
    print(f"Loaded {len(samples)} samples")
    
    print(f"Analyzing conflicts with fields: {label_fields}")
    detector = ConflictDetector(label_fields=label_fields)
    analyses = detector.process_dataset(samples)
    
    # Generate statistics
    stats = detector.get_statistics(analyses)
    print("\n" + "="*60)
    print("CONFLICT ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total samples: {stats['total_samples']}")
    print(f"Conflict samples: {stats['conflict_samples']}")
    print(f"Conflict ratio: {stats['conflict_ratio']}")
    print(f"Average confidence: {stats['average_confidence']:.3f}")
    print("\nConflict Reasons:")
    for reason, count in stats['conflict_reasons'].items():
        print(f"  - {reason}: {count}")
    print("\nConfidence Distribution:")
    for level, count in stats['confidence_distribution'].items():
        print(f"  - {level}: {count}")
    print("="*60 + "\n")
    
    # Save results
    output_full = os.path.join(args.output, 'conflict_analysis_full.jsonl')
    output_conflicts = os.path.join(args.output, 'conflict_analysis_conflicts_only.jsonl')
    output_report = os.path.join(args.output, 'conflict_analysis_report.json')
    output_stats = os.path.join(args.output, 'conflict_analysis_stats.json')
    
    print(f"Saving full analysis to: {output_full}")
    DatasetProcessor.save_jsonl(output_full, analyses)
    
    print(f"Saving conflict samples to: {output_conflicts}")
    DatasetProcessor.save_conflicts_jsonl(output_conflicts, analyses)
    
    print(f"Saving report to: {output_report}")
    generate_report(analyses, output_report, detector)
    
    print(f"Saving statistics to: {output_stats}")
    with open(output_stats, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    
    print("\nProcessing complete!")
    return 0


if __name__ == '__main__':
    exit(main())
