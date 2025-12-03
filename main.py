"""
Main Processing Pipeline

Orchestrates the conflict detection, analysis, and resolution process
for multi-annotator datasets.
"""

import json
from typing import List, Dict, Any
from pathlib import Path

from conflict_detector import ConflictDetector
from conflict_analyzer import ConflictAnalyzer
from label_resolver import LabelResolver


class AnnotationProcessor:
    """Main processor for multi-annotator conflict detection and resolution."""
    
    def __init__(self):
        self.detector = ConflictDetector()
        self.analyzer = ConflictAnalyzer()
        self.resolver = LabelResolver()
    
    def process_dataset(self, input_path: str, output_path: str) -> Dict[str, Any]:
        """
        Process entire dataset and generate output with conflict analysis.
        
        Args:
            input_path: Path to input JSONL file
            output_path: Path to output JSONL file
            
        Returns:
            Processing statistics
        """
        results = []
        stats = {
            'total_samples': 0,
            'conflict_samples': 0,
            'no_conflict_samples': 0,
            'conflict_by_field': {'intent': 0, 'urgency': 0, 'both': 0}
        }
        
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                
                sample = json.loads(line)
                processed = self.process_sample(sample)
                results.append(processed)
                
                # Update statistics
                stats['total_samples'] += 1
                if processed['is_conflict']:
                    stats['conflict_samples'] += 1
                    
                    # Track conflict types
                    conflicts = self.detector.get_conflicts_by_field(sample['annotations'])
                    if conflicts.get('intent') and conflicts.get('urgency'):
                        stats['conflict_by_field']['both'] += 1
                    elif conflicts.get('intent'):
                        stats['conflict_by_field']['intent'] += 1
                    elif conflicts.get('urgency'):
                        stats['conflict_by_field']['urgency'] += 1
                else:
                    stats['no_conflict_samples'] += 1
        
        # Write output
        with open(output_path, 'w', encoding='utf-8') as f:
            for result in results:
                f.write(json.dumps(result, ensure_ascii=False) + '\n')
        
        stats['conflict_rate'] = (stats['conflict_samples'] / stats['total_samples'] * 100) if stats['total_samples'] > 0 else 0
        
        return stats
    
    def process_sample(self, sample: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single sample.
        
        Args:
            sample: Input sample with id, text, and annotations
            
        Returns:
            Processed sample with conflict detection and resolution
        """
        sample_id = sample.get('id', 'unknown')
        text = sample.get('text', '')
        annotations = sample.get('annotations', [])
        
        # Detect conflicts
        has_conflict = self.detector.has_conflict(annotations)
        conflicts_by_field = self.detector.get_conflicts_by_field(annotations)
        distributions = self.detector.get_label_distribution(annotations)
        
        # Format labels for output
        formatted_labels = self.detector.format_labels_for_output(annotations)
        
        # Analyze conflict reason (only if there's a conflict)
        conflict_reason = None
        if has_conflict:
            conflict_reason = self.analyzer.analyze_conflict_reason(
                text, annotations, conflicts_by_field, distributions
            )
        
        # Suggest final label
        suggestion = self.resolver.suggest_label(
            text, annotations, distributions, conflicts_by_field
        )
        
        # Build output
        output = {
            'id': sample_id,
            'text': text,
            'labels': formatted_labels,
            'is_conflict': has_conflict,
            'conflict_reason': conflict_reason,
            'suggested_label': suggestion['label'],
            'confidence': round(suggestion['confidence'], 2),
            'reasoning': suggestion['reasoning']
        }
        
        return output
    
    def extract_conflicts_only(self, input_path: str, output_path: str) -> int:
        """
        Extract only samples with conflicts to a separate file.
        
        Args:
            input_path: Path to processed output JSONL
            output_path: Path to conflicts-only output
            
        Returns:
            Number of conflict samples extracted
        """
        conflicts = []
        
        with open(input_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                
                sample = json.loads(line)
                if sample.get('is_conflict', False):
                    conflicts.append(sample)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for conflict in conflicts:
                f.write(json.dumps(conflict, ensure_ascii=False) + '\n')
        
        return len(conflicts)
    
    def generate_summary_report(self, stats: Dict[str, Any], output_path: str):
        """
        Generate a summary report of processing results.
        
        Args:
            stats: Processing statistics
            output_path: Path to save report
        """
        report_lines = [
            "=" * 70,
            "MULTI-ANNOTATOR CONFLICT DETECTION SUMMARY REPORT",
            "=" * 70,
            "",
            f"Total Samples Processed: {stats['total_samples']}",
            f"Samples with Conflicts: {stats['conflict_samples']} ({stats['conflict_rate']:.2f}%)",
            f"Samples without Conflicts: {stats['no_conflict_samples']}",
            "",
            "Conflict Breakdown by Field:",
            f"  - Intent conflicts only: {stats['conflict_by_field']['intent']}",
            f"  - Urgency conflicts only: {stats['conflict_by_field']['urgency']}",
            f"  - Both fields in conflict: {stats['conflict_by_field']['both']}",
            "",
            "=" * 70,
            ""
        ]
        
        report = '\n'.join(report_lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return report


def main():
    """Main entry point for the conflict detection system."""
    
    processor = AnnotationProcessor()
    
    # Define paths
    input_file = 'tickets_label.jsonl'
    output_file = 'conflict_analysis_results.jsonl'
    conflicts_file = 'conflicts_only.jsonl'
    summary_file = 'summary_report.txt'
    
    print("Starting multi-annotator conflict detection and resolution...")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print()
    
    # Process dataset
    stats = processor.process_dataset(input_file, output_file)
    
    # Extract conflicts only
    num_conflicts = processor.extract_conflicts_only(output_file, conflicts_file)
    
    # Generate summary report
    report = processor.generate_summary_report(stats, summary_file)
    
    print(report)
    print(f"Detailed results saved to: {output_file}")
    print(f"Conflicts only saved to: {conflicts_file}")
    print(f"Summary report saved to: {summary_file}")
    print()
    print("Processing complete!")


if __name__ == '__main__':
    main()
