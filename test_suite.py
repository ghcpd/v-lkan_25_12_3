"""
Comprehensive Test Suite for Multi-Annotator Conflict Detection System

Tests all components: conflict detection, analysis, and resolution.
"""

import unittest
import json
import os
from pathlib import Path
import tempfile

from conflict_detector import ConflictDetector
from conflict_analyzer import ConflictAnalyzer
from label_resolver import LabelResolver
from main import AnnotationProcessor


class TestConflictDetector(unittest.TestCase):
    """Test suite for ConflictDetector class."""
    
    def setUp(self):
        self.detector = ConflictDetector()
    
    def test_no_conflict_unanimous(self):
        """Test detection when all annotators agree."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'high'}
        ]
        self.assertFalse(self.detector.has_conflict(annotations))
    
    def test_conflict_intent_only(self):
        """Test detection of intent-only conflicts."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'high'}
        ]
        self.assertTrue(self.detector.has_conflict(annotations))
        conflicts = self.detector.get_conflicts_by_field(annotations)
        self.assertTrue(conflicts['intent'])
        self.assertFalse(conflicts['urgency'])
    
    def test_conflict_urgency_only(self):
        """Test detection of urgency-only conflicts."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'high'}
        ]
        self.assertTrue(self.detector.has_conflict(annotations))
        conflicts = self.detector.get_conflicts_by_field(annotations)
        self.assertFalse(conflicts['intent'])
        self.assertTrue(conflicts['urgency'])
    
    def test_conflict_both_fields(self):
        """Test detection of conflicts in both fields."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'critical'}
        ]
        self.assertTrue(self.detector.has_conflict(annotations))
        conflicts = self.detector.get_conflicts_by_field(annotations)
        self.assertTrue(conflicts['intent'])
        self.assertTrue(conflicts['urgency'])
    
    def test_label_distribution(self):
        """Test label distribution calculation."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'medium'}
        ]
        dist = self.detector.get_label_distribution(annotations)
        
        self.assertEqual(dist['intent']['bug_report'], 2)
        self.assertEqual(dist['intent']['billing_issue'], 1)
        self.assertEqual(dist['urgency']['high'], 2)
        self.assertEqual(dist['urgency']['medium'], 1)
    
    def test_majority_label(self):
        """Test majority label calculation."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'high'}
        ]
        majority = self.detector.get_majority_label(annotations)
        
        self.assertEqual(majority['intent']['label'], 'bug_report')
        self.assertEqual(majority['intent']['count'], 2)
        self.assertEqual(majority['urgency']['label'], 'high')
        self.assertTrue(majority['urgency']['is_unanimous'])
    
    def test_format_labels_for_output(self):
        """Test label formatting for output."""
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'medium'}
        ]
        formatted = self.detector.format_labels_for_output(annotations)
        
        self.assertEqual(len(formatted), 2)
        self.assertEqual(formatted[0]['annotator'], 'A1')
        self.assertIn('intent:bug_report', formatted[0]['label'])
        self.assertIn('urgency:high', formatted[0]['label'])


class TestConflictAnalyzer(unittest.TestCase):
    """Test suite for ConflictAnalyzer class."""
    
    def setUp(self):
        self.analyzer = ConflictAnalyzer()
    
    def test_ambiguous_text_detection(self):
        """Test detection of ambiguous text patterns."""
        text = "I want a refund but the app says payment failed."
        annotations = [
            {'annotator': 'A1', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'}
        ]
        conflicts = {'intent': True, 'urgency': False}
        distributions = {'intent': {'billing_issue': 1, 'bug_report': 1}}
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, conflicts, distributions)
        
        self.assertIsNotNone(reason)
        # Check for conflict-related keywords in the reason
        self.assertTrue(
            any(keyword in reason.lower() for keyword in ['overlap', 'ambiguous', 'unclear', 'boundary'])
        )
    
    def test_multi_aspect_text_detection(self):
        """Test detection of multi-aspect text."""
        text = "The app crashes and payment didn't go through."
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'}
        ]
        conflicts = {'intent': True, 'urgency': False}
        distributions = {'intent': {'bug_report': 1, 'billing_issue': 1}}
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, conflicts, distributions)
        
        self.assertIsNotNone(reason)
        self.assertTrue(
            'multiple' in reason.lower() or 'and' in reason.lower()
        )
    
    def test_no_conflict_returns_none(self):
        """Test that no conflict returns None reason."""
        text = "The app crashes every time."
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'critical'}
        ]
        conflicts = {'intent': False, 'urgency': False}
        distributions = {'intent': {'bug_report': 2}}
        
        reason = self.analyzer.analyze_conflict_reason(text, annotations, conflicts, distributions)
        
        self.assertIsNone(reason)
    
    def test_conflict_severity_calculation(self):
        """Test conflict severity levels."""
        # High severity: both fields in conflict
        conflicts_high = {'intent': True, 'urgency': True}
        distributions_high = {
            'intent': {'bug_report': 1, 'billing_issue': 1},
            'urgency': {'high': 1, 'critical': 1}
        }
        severity = self.analyzer.calculate_conflict_severity(conflicts_high, distributions_high)
        self.assertEqual(severity, 'high')
        
        # Low severity: one field in conflict with clear majority
        conflicts_low = {'intent': True, 'urgency': False}
        distributions_low = {
            'intent': {'bug_report': 2, 'billing_issue': 1},
            'urgency': {'high': 3}
        }
        severity = self.analyzer.calculate_conflict_severity(conflicts_low, distributions_low)
        self.assertIn(severity, ['low', 'medium'])


class TestLabelResolver(unittest.TestCase):
    """Test suite for LabelResolver class."""
    
    def setUp(self):
        self.resolver = LabelResolver()
    
    def test_unanimous_decision(self):
        """Test resolution with unanimous annotations."""
        text = "The app crashes."
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'critical'}
        ]
        distributions = {
            'intent': {'bug_report': 3},
            'urgency': {'critical': 3}
        }
        conflicts = {'intent': False, 'urgency': False}
        
        suggestion = self.resolver.suggest_label(text, annotations, distributions, conflicts)
        
        self.assertIn('bug_report', suggestion['label'])
        self.assertIn('critical', suggestion['label'])
        self.assertEqual(suggestion['confidence'], 100.0)
    
    def test_bug_keyword_resolution(self):
        """Test resolution using bug keywords."""
        text = "The app crashes during payment."
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'critical'}
        ]
        distributions = {
            'intent': {'bug_report': 2, 'billing_issue': 1},
            'urgency': {'critical': 2, 'high': 1}
        }
        conflicts = {'intent': True, 'urgency': True}
        
        suggestion = self.resolver.suggest_label(text, annotations, distributions, conflicts)
        
        self.assertIn('bug_report', suggestion['label'])
        self.assertGreater(suggestion['confidence'], 0)
    
    def test_billing_context_resolution(self):
        """Test resolution with billing context."""
        text = "I want a refund but payment failed."
        annotations = [
            {'annotator': 'A1', 'intent': 'billing_issue', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'},
            {'annotator': 'A3', 'intent': 'billing_issue', 'urgency': 'high'}
        ]
        distributions = {
            'intent': {'billing_issue': 2, 'bug_report': 1},
            'urgency': {'high': 2, 'medium': 1}
        }
        conflicts = {'intent': True, 'urgency': True}
        
        suggestion = self.resolver.suggest_label(text, annotations, distributions, conflicts)
        
        # Should recognize refund as primary billing concern
        self.assertGreater(suggestion['confidence'], 0)
        self.assertIsNotNone(suggestion['reasoning'])
    
    def test_confidence_range(self):
        """Test that confidence is within valid range."""
        text = "Sample text"
        annotations = [
            {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'high'},
            {'annotator': 'A2', 'intent': 'billing_issue', 'urgency': 'medium'}
        ]
        distributions = {
            'intent': {'bug_report': 1, 'billing_issue': 1},
            'urgency': {'high': 1, 'medium': 1}
        }
        conflicts = {'intent': True, 'urgency': True}
        
        suggestion = self.resolver.suggest_label(text, annotations, distributions, conflicts)
        
        self.assertGreaterEqual(suggestion['confidence'], 0)
        self.assertLessEqual(suggestion['confidence'], 100)


class TestAnnotationProcessor(unittest.TestCase):
    """Test suite for AnnotationProcessor (integration tests)."""
    
    def setUp(self):
        self.processor = AnnotationProcessor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        # Cleanup temp files
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_process_sample_no_conflict(self):
        """Test processing a sample without conflicts."""
        sample = {
            'id': 'TEST-001',
            'text': 'The app crashes.',
            'annotations': [
                {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
                {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'critical'},
                {'annotator': 'A3', 'intent': 'bug_report', 'urgency': 'critical'}
            ]
        }
        
        result = self.processor.process_sample(sample)
        
        self.assertEqual(result['id'], 'TEST-001')
        self.assertFalse(result['is_conflict'])
        self.assertIsNone(result['conflict_reason'])
        self.assertIn('bug_report', result['suggested_label'])
        self.assertEqual(result['confidence'], 100.0)
    
    def test_process_sample_with_conflict(self):
        """Test processing a sample with conflicts."""
        sample = {
            'id': 'TEST-002',
            'text': 'I want a refund but payment failed.',
            'annotations': [
                {'annotator': 'A1', 'intent': 'billing_issue', 'urgency': 'high'},
                {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'},
                {'annotator': 'A3', 'intent': 'billing_issue', 'urgency': 'high'}
            ]
        }
        
        result = self.processor.process_sample(sample)
        
        self.assertEqual(result['id'], 'TEST-002')
        self.assertTrue(result['is_conflict'])
        self.assertIsNotNone(result['conflict_reason'])
        self.assertIsNotNone(result['suggested_label'])
        self.assertGreater(result['confidence'], 0)
    
    def test_process_dataset(self):
        """Test processing entire dataset."""
        # Create test input file
        input_path = os.path.join(self.temp_dir, 'test_input.jsonl')
        output_path = os.path.join(self.temp_dir, 'test_output.jsonl')
        
        test_data = [
            {
                'id': 'TEST-001',
                'text': 'The app crashes.',
                'annotations': [
                    {'annotator': 'A1', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'critical'}
                ]
            },
            {
                'id': 'TEST-002',
                'text': 'I want a refund.',
                'annotations': [
                    {'annotator': 'A1', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'A2', 'intent': 'bug_report', 'urgency': 'medium'}
                ]
            }
        ]
        
        with open(input_path, 'w', encoding='utf-8') as f:
            for sample in test_data:
                f.write(json.dumps(sample) + '\n')
        
        stats = self.processor.process_dataset(input_path, output_path)
        
        self.assertEqual(stats['total_samples'], 2)
        self.assertGreaterEqual(stats['conflict_samples'], 0)
        self.assertTrue(os.path.exists(output_path))
    
    def test_extract_conflicts_only(self):
        """Test extraction of conflict samples."""
        # Create processed output with mixed samples
        processed_path = os.path.join(self.temp_dir, 'processed.jsonl')
        conflicts_path = os.path.join(self.temp_dir, 'conflicts.jsonl')
        
        samples = [
            {'id': 'TEST-001', 'is_conflict': False, 'text': 'No conflict'},
            {'id': 'TEST-002', 'is_conflict': True, 'text': 'Has conflict'},
            {'id': 'TEST-003', 'is_conflict': True, 'text': 'Another conflict'}
        ]
        
        with open(processed_path, 'w', encoding='utf-8') as f:
            for sample in samples:
                f.write(json.dumps(sample) + '\n')
        
        num_conflicts = self.processor.extract_conflicts_only(processed_path, conflicts_path)
        
        self.assertEqual(num_conflicts, 2)
        self.assertTrue(os.path.exists(conflicts_path))


class TestReportGeneration(unittest.TestCase):
    """Test suite for report generation."""
    
    def setUp(self):
        self.processor = AnnotationProcessor()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_generate_summary_report(self):
        """Test summary report generation."""
        stats = {
            'total_samples': 50,
            'conflict_samples': 8,
            'no_conflict_samples': 42,
            'conflict_rate': 16.0,
            'conflict_by_field': {
                'intent': 3,
                'urgency': 2,
                'both': 3
            }
        }
        
        report_path = os.path.join(self.temp_dir, 'report.txt')
        report = self.processor.generate_summary_report(stats, report_path)
        
        self.assertIn('50', report)
        self.assertIn('8', report)
        self.assertTrue(os.path.exists(report_path))


def run_tests_with_report():
    """Run all tests and generate detailed test report."""
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestConflictDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestConflictAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestLabelResolver))
    suite.addTests(loader.loadTestsFromTestCase(TestAnnotationProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestReportGeneration))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Generate test report
    report_lines = [
        "=" * 70,
        "TEST EXECUTION REPORT",
        "=" * 70,
        "",
        f"Tests Run: {result.testsRun}",
        f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}",
        f"Failures: {len(result.failures)}",
        f"Errors: {len(result.errors)}",
        f"Success Rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.2f}%",
        "",
        "=" * 70,
    ]
    
    if result.failures:
        report_lines.append("")
        report_lines.append("FAILURES:")
        for test, traceback in result.failures:
            report_lines.append(f"\n{test}:\n{traceback}")
    
    if result.errors:
        report_lines.append("")
        report_lines.append("ERRORS:")
        for test, traceback in result.errors:
            report_lines.append(f"\n{test}:\n{traceback}")
    
    report = '\n'.join(report_lines)
    
    # Save report
    with open('test_report.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("\n" + report)
    print("\nTest report saved to: test_report.txt")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests_with_report()
    exit(0 if success else 1)
