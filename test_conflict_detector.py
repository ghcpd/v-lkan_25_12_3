"""
Comprehensive test suite for Multi-Annotator Conflict Detection System

Tests include:
- Correct conflict detection
- Accurate conflict extraction
- Reliable label suggestion
- Quality of reasoning and explanations
"""

import unittest
import json
import os
import tempfile
from conflict_detector import (
    ConflictDetector, ConflictAnalysis, DatasetProcessor, AnnotatorLabel
)


class TestConflictDetection(unittest.TestCase):
    """Test conflict detection functionality"""
    
    def setUp(self):
        """Initialize detector for each test"""
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_no_conflict_perfect_agreement(self):
        """Test that perfect agreement is not marked as conflict"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'billing_issue',
            'ann_03': 'billing_issue'
        }
        is_conflict = self.detector.detect_conflict(labels)
        self.assertFalse(is_conflict, "Perfect agreement should not be a conflict")
    
    def test_conflict_different_labels(self):
        """Test that different labels are detected as conflict"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'bug_report',
            'ann_03': 'billing_issue'
        }
        is_conflict = self.detector.detect_conflict(labels)
        self.assertTrue(is_conflict, "Different labels should be detected as conflict")
    
    def test_conflict_complete_disagreement(self):
        """Test detection when all annotators disagree"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'bug_report',
            'ann_03': 'account_issue'
        }
        is_conflict = self.detector.detect_conflict(labels)
        self.assertTrue(is_conflict, "Complete disagreement should be a conflict")
    
    def test_empty_labels(self):
        """Test handling of empty labels"""
        labels = {}
        is_conflict = self.detector.detect_conflict(labels)
        self.assertFalse(is_conflict, "Empty labels should not be a conflict")


class TestLabelSuggestion(unittest.TestCase):
    """Test label suggestion and confidence scoring"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_majority_vote_2_to_1(self):
        """Test majority voting with 2-1 split"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'bug_report',
            'ann_03': 'billing_issue'
        }
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'intent'
        )
        self.assertEqual(suggested, 'billing_issue', "Should suggest majority label")
        self.assertGreaterEqual(confidence, 0.8, "Confidence should be high for 2/3")
    
    def test_perfect_agreement(self):
        """Test perfect agreement has maximum confidence"""
        labels = {
            'ann_01': 'critical',
            'ann_02': 'critical',
            'ann_03': 'critical'
        }
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'urgency'
        )
        self.assertEqual(confidence, 1.0, "Perfect agreement should have confidence 1.0")
        self.assertEqual(suggested, 'critical')
    
    def test_three_way_tie(self):
        """Test handling of three-way disagreement"""
        labels = {
            'ann_01': 'high',
            'ann_02': 'critical',
            'ann_03': 'medium'
        }
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'urgency'
        )
        # Should pick any valid option but with lower confidence
        self.assertIn(suggested, ['high', 'critical', 'medium'])
        self.assertLess(confidence, 0.7, "Three-way tie should have lower confidence")
    
    def test_empty_labels(self):
        """Test handling of no labels"""
        labels = {}
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'intent'
        )
        self.assertIsNone(suggested)
        self.assertEqual(confidence, 0.0)


class TestSampleProcessing(unittest.TestCase):
    """Test processing of individual samples"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_process_sample_with_conflict(self):
        """Test processing a sample with annotator disagreement"""
        sample = {
            'id': 'TEST-001',
            'text': 'I want a refund but the app crashed during payment.',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
            ]
        }
        
        analysis = self.detector.process_sample(sample)
        
        self.assertEqual(analysis.id, 'TEST-001')
        self.assertEqual(analysis.text, 'I want a refund but the app crashed during payment.')
        self.assertTrue(analysis.is_conflict, "Should detect conflict")
        self.assertIsNotNone(analysis.conflict_reason, "Should provide conflict reason")
        self.assertIsNotNone(analysis.suggested_label, "Should suggest label")
        self.assertGreater(len(analysis.labels), 0, "Should have labels")
    
    def test_process_sample_without_conflict(self):
        """Test processing a sample with full agreement"""
        sample = {
            'id': 'TEST-002',
            'text': 'The app crashes every time I try to log in.',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'critical'},
                {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'critical'}
            ]
        }
        
        analysis = self.detector.process_sample(sample)
        
        self.assertFalse(analysis.is_conflict, "Should not detect conflict")
        self.assertIsNone(analysis.conflict_reason, "No reason when no conflict")
        self.assertEqual(analysis.confidence, 1.0, "Perfect agreement should have max confidence")
        self.assertEqual(analysis.suggested_label, 'bug_report')
    
    def test_labels_extraction(self):
        """Test that labels are correctly extracted"""
        sample = {
            'id': 'TEST-003',
            'text': 'Test text',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'account_issue', 'urgency': 'low'},
                {'annotator': 'ann_02', 'intent': 'account_issue', 'urgency': 'medium'},
                {'annotator': 'ann_03', 'intent': 'account_issue', 'urgency': 'low'}
            ]
        }
        
        analysis = self.detector.process_sample(sample)
        
        # Check that all labels are present
        self.assertEqual(len(analysis.labels), 3)
        annotators = [label['annotator'] for label in analysis.labels]
        self.assertIn('ann_01', annotators)
        self.assertIn('ann_02', annotators)
        self.assertIn('ann_03', annotators)


class TestDatasetProcessing(unittest.TestCase):
    """Test dataset-level operations"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
        
        # Create sample dataset
        self.sample_dataset = [
            {
                'id': 'TICK-001',
                'text': 'Simple text',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
                ]
            },
            {
                'id': 'TICK-002',
                'text': 'Conflicted text with issues',
                'annotations': [
                    {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                    {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'critical'},
                    {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
                ]
            }
        ]
    
    def test_process_multiple_samples(self):
        """Test processing multiple samples"""
        analyses = self.detector.process_dataset(self.sample_dataset)
        
        self.assertEqual(len(analyses), 2, "Should process both samples")
        self.assertFalse(analyses[0].is_conflict, "First sample has no conflict")
        self.assertTrue(analyses[1].is_conflict, "Second sample has conflict")
    
    def test_conflict_extraction(self):
        """Test extraction of conflict samples"""
        analyses = self.detector.process_dataset(self.sample_dataset)
        conflicts = self.detector.get_conflict_samples(analyses)
        
        self.assertEqual(len(conflicts), 1, "Should extract 1 conflict")
        self.assertEqual(conflicts[0].id, 'TICK-002')
    
    def test_statistics_generation(self):
        """Test statistics calculation"""
        analyses = self.detector.process_dataset(self.sample_dataset)
        stats = self.detector.get_statistics(analyses)
        
        self.assertEqual(stats['total_samples'], 2)
        self.assertEqual(stats['conflict_samples'], 1)
        self.assertIn('average_confidence', stats)
        self.assertIn('conflict_reasons', stats)
        self.assertIn('confidence_distribution', stats)
    
    def test_jsonl_save_load(self):
        """Test saving and loading JSONL files"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'test.jsonl')
            
            analyses = self.detector.process_dataset(self.sample_dataset)
            DatasetProcessor.save_jsonl(filepath, analyses)
            
            # Verify file was created
            self.assertTrue(os.path.exists(filepath))
            
            # Verify content
            with open(filepath, 'r') as f:
                lines = f.readlines()
                self.assertEqual(len(lines), 2)
                
                # Verify JSON format
                for line in lines:
                    data = json.loads(line)
                    self.assertIn('id', data)
                    self.assertIn('text', data)
                    self.assertIn('is_conflict', data)
    
    def test_conflicts_only_save(self):
        """Test saving only conflict samples"""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, 'conflicts.jsonl')
            
            analyses = self.detector.process_dataset(self.sample_dataset)
            DatasetProcessor.save_conflicts_jsonl(filepath, analyses)
            
            # Load and verify
            with open(filepath, 'r') as f:
                lines = f.readlines()
                self.assertEqual(len(lines), 1, "Should only save conflict samples")
                data = json.loads(lines[0])
                self.assertTrue(data['is_conflict'])


class TestConflictReasonAnalysis(unittest.TestCase):
    """Test the quality of conflict reason analysis"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_mixed_billing_bug_conflict(self):
        """Test detection of mixed billing and bug conflicts"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'bug_report',
            'ann_03': 'billing_issue'
        }
        text = 'I want a refund but the app crashed during payment.'
        
        has_conflict, reason = self.detector.analyze_single_field(text, labels, 'intent')
        
        self.assertTrue(has_conflict)
        self.assertIsNotNone(reason)
        self.assertTrue(len(reason) > 0, "Reason should be provided")
    
    def test_urgency_conflict_reason(self):
        """Test urgency conflict reason generation"""
        labels = {
            'ann_01': 'critical',
            'ann_02': 'high',
            'ann_03': 'critical'
        }
        
        has_conflict, reason = self.detector.analyze_single_field(
            'Test text', labels, 'urgency'
        )
        
        self.assertTrue(has_conflict)
        self.assertIn('urgency', reason.lower())


class TestReasoningQuality(unittest.TestCase):
    """Test the quality of reasoning provided"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_reasoning_completeness(self):
        """Test that reasoning is complete and informative"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'bug_report',
            'ann_03': 'billing_issue'
        }
        text = 'App crashed but payment went through anyway'
        
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'intent', text
        )
        
        self.assertGreater(len(reasoning), 10, "Reasoning should be detailed")
        self.assertIn(suggested, labels.values())
    
    def test_context_aware_reasoning(self):
        """Test that reasoning incorporates text context"""
        labels = {
            'ann_01': 'billing_issue',
            'ann_02': 'billing_issue',
            'ann_03': 'billing_issue'
        }
        text = 'Payment failed due to network error'
        
        suggested, confidence, reasoning = self.detector.suggest_final_label(
            labels, 'intent', text
        )
        
        # Should mention keywords from text
        self.assertIn('payment', reasoning.lower())


class TestEndToEnd(unittest.TestCase):
    """End-to-end integration tests"""
    
    def setUp(self):
        self.detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    def test_real_world_sample(self):
        """Test with a realistic sample from the dataset"""
        sample = {
            'id': 'TICK-0026',
            'text': 'I want a refund but the app says payment failed.',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'billing_issue', 'urgency': 'high'},
                {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'medium'},
                {'annotator': 'ann_03', 'intent': 'billing_issue', 'urgency': 'high'}
            ]
        }
        
        analysis = self.detector.process_sample(sample)
        
        # Verify all required fields
        self.assertEqual(analysis.id, 'TICK-0026')
        self.assertTrue(analysis.is_conflict)
        self.assertIsNotNone(analysis.conflict_reason)
        self.assertIsNotNone(analysis.suggested_label)
        self.assertGreater(analysis.confidence, 0)
        self.assertGreater(len(analysis.reasoning), 0)
        self.assertEqual(len(analysis.labels), 3)
    
    def test_output_format_compliance(self):
        """Verify output matches required format"""
        sample = {
            'id': 'TEST-001',
            'text': 'Test',
            'annotations': [
                {'annotator': 'ann_01', 'intent': 'bug_report', 'urgency': 'high'},
                {'annotator': 'ann_02', 'intent': 'bug_report', 'urgency': 'high'},
                {'annotator': 'ann_03', 'intent': 'bug_report', 'urgency': 'high'}
            ]
        }
        
        analysis = self.detector.process_sample(sample)
        output_dict = analysis.to_dict()
        
        # Verify required fields
        required_fields = ['id', 'text', 'labels', 'is_conflict', 
                         'conflict_reason', 'suggested_label', 'confidence', 'reasoning']
        for field in required_fields:
            self.assertIn(field, output_dict, f"Missing required field: {field}")


def run_tests_with_report():
    """Run tests and generate a detailed report"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestConflictDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestLabelSuggestion))
    suite.addTests(loader.loadTestsFromTestCase(TestSampleProcessing))
    suite.addTests(loader.loadTestsFromTestCase(TestDatasetProcessing))
    suite.addTests(loader.loadTestsFromTestCase(TestConflictReasonAnalysis))
    suite.addTests(loader.loadTestsFromTestCase(TestReasoningQuality))
    suite.addTests(loader.loadTestsFromTestCase(TestEndToEnd))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == '__main__':
    result = run_tests_with_report()
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
