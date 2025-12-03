"""
Multi-Annotator Dataset Conflict Detection and Resolution System

This module provides functionality to:
1. Identify samples with label conflicts among annotators
2. Analyze causes of disagreement
3. Suggest resolved labels with confidence reasoning
"""

import json
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
from dataclasses import dataclass, asdict
from enum import Enum


class ConflictReason(Enum):
    """Enumeration of possible conflict reasons"""
    NO_CONFLICT = "no_conflict"
    AMBIGUOUS_TEXT = "ambiguous_text"
    MIXED_SENTIMENT = "mixed_sentiment"
    MULTIPLE_ASPECTS = "multiple_aspects"
    UNCLEAR_GUIDELINES = "unclear_guidelines"
    CATEGORIZATION_AMBIGUITY = "categorization_ambiguity"
    URGENCY_PERCEPTION_DIFF = "urgency_perception_difference"


@dataclass
class AnnotatorLabel:
    """Represents a single annotator's label"""
    annotator: str
    label: str
    
    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class ConflictAnalysis:
    """Represents the analysis of conflicts in a sample"""
    id: str
    text: str
    labels: List[Dict[str, str]]
    is_conflict: bool
    conflict_reason: Optional[str]
    suggested_label: str
    confidence: float
    reasoning: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ConflictDetector:
    """
    Detects conflicts in multi-annotator datasets and provides resolution suggestions.
    """
    
    def __init__(self, label_fields: List[str] = None):
        """
        Initialize the conflict detector.
        
        Args:
            label_fields: List of field names to check for conflicts (e.g., ['intent', 'urgency'])
        """
        self.label_fields = label_fields or ['intent', 'urgency']
    
    def extract_labels(self, annotation: Dict[str, Any], field: str) -> Dict[str, str]:
        """
        Extract labels from annotation for a specific field.
        
        Returns:
            Dict mapping annotator to label
        """
        result = {}
        for annotator_data in annotation.get('annotations', []):
            annotator = annotator_data.get('annotator')
            label = annotator_data.get(field)
            if annotator and label:
                result[annotator] = label
        return result
    
    def detect_conflict(self, labels_dict: Dict[str, str]) -> bool:
        """
        Check if there's a conflict in the given labels.
        
        Args:
            labels_dict: Dict mapping annotator to label
            
        Returns:
            True if conflict exists (not all labels are the same)
        """
        if not labels_dict:
            return False
        unique_labels = set(labels_dict.values())
        return len(unique_labels) > 1
    
    def analyze_single_field(self, text: str, labels_dict: Dict[str, str], 
                           field: str) -> Tuple[bool, Optional[str]]:
        """
        Analyze conflict for a single field and provide reasoning.
        
        Args:
            text: The text content being annotated
            labels_dict: Dict mapping annotator to label
            field: The field name (intent, urgency, etc.)
            
        Returns:
            Tuple of (has_conflict, reason_explanation)
        """
        has_conflict = self.detect_conflict(labels_dict)
        
        if not has_conflict:
            return False, None
        
        # Analyze the conflict reason
        reason = self._determine_conflict_reason(text, labels_dict, field)
        return True, reason
    
    def _determine_conflict_reason(self, text: str, labels_dict: Dict[str, str], 
                                  field: str) -> str:
        """
        Determine the likely reason for conflict.
        
        Args:
            text: The annotated text
            labels_dict: Dict mapping annotator to label
            field: The field name being analyzed
            
        Returns:
            Description of the conflict reason
        """
        reasons = []
        
        if field == 'intent':
            # Check for multiple aspects
            if len(labels_dict.values()) > 2:
                reasons.append("Multiple different interpretations of intent")
            
            # Check for billing vs bug vs account issues
            unique_intents = set(labels_dict.values())
            if 'billing_issue' in unique_intents and 'bug_report' in unique_intents:
                reasons.append("Mixed billing and technical issues - text contains both payment and app problems")
            if 'account_issue' in unique_intents and 'subscription_issue' in unique_intents:
                reasons.append("Ambiguity between account and subscription concerns")
            
            # Analyze text characteristics
            if any(word in text.lower() for word in ['error', 'crash', 'failed', 'blank']):
                if 'billing_issue' in unique_intents and 'bug_report' in unique_intents:
                    reasons.append("Text mentions both payment failure and system error")
        
        elif field == 'urgency':
            unique_urgencies = set(labels_dict.values())
            if len(unique_urgencies) > 1:
                reasons.append("Different urgency perception among annotators")
                if 'critical' in unique_urgencies and 'high' in unique_urgencies:
                    reasons.append("Disagreement on whether issue is critical vs high priority")
        
        # If no specific reason found
        if not reasons:
            reasons.append("Ambiguous categorization - text could fit multiple categories")
        
        return " | ".join(reasons) if reasons else "Unclear annotation disagreement"
    
    def suggest_final_label(self, labels_dict: Dict[str, str], 
                           field: str, text: str = "") -> Tuple[str, float, str]:
        """
        Suggest a final resolved label based on reasoning.
        
        Args:
            labels_dict: Dict mapping annotator to label
            field: The field name (intent, urgency, etc.)
            text: Optional text content for context-based reasoning
            
        Returns:
            Tuple of (suggested_label, confidence, reasoning)
        """
        if not labels_dict:
            return None, 0.0, "No labels available"
        
        # Count occurrences
        label_counts = Counter(labels_dict.values())
        most_common_label, count = label_counts.most_common(1)[0]
        total_annotators = len(labels_dict)
        
        # Calculate base confidence (majority ratio)
        majority_ratio = count / total_annotators
        
        # Confidence thresholds
        if majority_ratio == 1.0:
            confidence = 1.0
            reasoning = "Perfect agreement among all annotators"
        elif majority_ratio >= 2/3:
            confidence = 0.85
            reasoning = f"Strong agreement: {count}/{total_annotators} annotators selected '{most_common_label}'"
        elif majority_ratio >= 0.5:
            confidence = 0.6
            reasoning = f"Slight majority: {count}/{total_annotators} annotators selected '{most_common_label}', but consider the minority view"
        else:
            # When no clear majority (tie situation with 3 annotators)
            confidence = 0.5
            reasoning = "No clear majority - conflicting opinions among annotators"
        
        # Context-based adjustment for intent
        if field == 'intent' and text:
            reasoning = self._enhance_reasoning_with_context(
                text, most_common_label, labels_dict, reasoning
            )
        
        return most_common_label, confidence, reasoning
    
    def _enhance_reasoning_with_context(self, text: str, suggested_label: str,
                                       labels_dict: Dict[str, str], 
                                       base_reasoning: str) -> str:
        """
        Enhance reasoning by considering text context.
        """
        enhancements = []
        
        # Check for billing keywords
        billing_keywords = ['payment', 'refund', 'charged', 'billing', 'invoice', 'price']
        if any(kw in text.lower() for kw in billing_keywords):
            if suggested_label == 'billing_issue':
                enhancements.append("(Confirmed by text: contains payment/billing keywords)")
            elif suggested_label != 'billing_issue':
                enhancements.append("(Note: text contains billing keywords despite non-billing classification)")
        
        # Check for bug/crash keywords
        bug_keywords = ['crash', 'error', 'blank', 'won\'t open', 'bug', 'fails', 'failed']
        if any(kw in text.lower() for kw in bug_keywords):
            if suggested_label == 'bug_report':
                enhancements.append("(Confirmed by text: contains error/crash keywords)")
        
        # Check for account keywords
        account_keywords = ['account', 'password', 'login', 'email', 'locked']
        if any(kw in text.lower() for kw in account_keywords):
            if suggested_label == 'account_issue':
                enhancements.append("(Confirmed by text: contains account-related keywords)")
        
        if enhancements:
            return base_reasoning + " " + " ".join(enhancements)
        return base_reasoning
    
    def process_sample(self, sample: Dict[str, Any]) -> ConflictAnalysis:
        """
        Process a single sample and detect conflicts.
        
        Args:
            sample: A sample from the dataset with structure:
                   {"id": "...", "text": "...", "annotations": [...]}
        
        Returns:
            ConflictAnalysis object with detailed conflict information
        """
        sample_id = sample.get('id', 'unknown')
        text = sample.get('text', '')
        annotations = sample.get('annotations', [])
        
        # Convert annotations to labels dict
        labels_list = []
        labels_by_field = {}
        
        for ann in annotations:
            annotator = ann.get('annotator')
            label_entry = {'annotator': annotator}
            
            for field in self.label_fields:
                label_value = ann.get(field)
                label_entry[field] = label_value
                
                if field not in labels_by_field:
                    labels_by_field[field] = {}
                labels_by_field[field][annotator] = label_value
            
            labels_list.append(label_entry)
        
        # Check for conflicts and analyze
        has_conflict = False
        conflict_reasons = []
        
        for field in self.label_fields:
            field_labels = labels_by_field.get(field, {})
            conflict_detected, reason = self.analyze_single_field(
                text, field_labels, field
            )
            if conflict_detected:
                has_conflict = True
                if reason:
                    conflict_reasons.append(f"{field}: {reason}")
        
        # Suggest final labels
        suggested_labels = {}
        reasoning_parts = []
        
        for field in self.label_fields:
            field_labels = labels_by_field.get(field, {})
            suggested, confidence, reasoning = self.suggest_final_label(
                field_labels, field, text
            )
            suggested_labels[field] = {
                'label': suggested,
                'confidence': confidence,
                'reasoning': reasoning
            }
            reasoning_parts.append(f"{field}: {reasoning}")
        
        # Combine conflict reasons
        final_conflict_reason = " | ".join(conflict_reasons) if conflict_reasons else None
        
        # Suggest primary label (intent is primary)
        primary_field = 'intent' if 'intent' in self.label_fields else self.label_fields[0]
        final_suggested_label = suggested_labels[primary_field]['label']
        final_reasoning = " | ".join([
            suggested_labels[field]['reasoning'] for field in self.label_fields
        ])
        
        return ConflictAnalysis(
            id=sample_id,
            text=text,
            labels=labels_list,
            is_conflict=has_conflict,
            conflict_reason=final_conflict_reason,
            suggested_label=final_suggested_label,
            confidence=suggested_labels[primary_field]['confidence'],
            reasoning=final_reasoning
        )
    
    def process_dataset(self, samples: List[Dict[str, Any]]) -> List[ConflictAnalysis]:
        """
        Process multiple samples and return analysis for all.
        
        Args:
            samples: List of samples
            
        Returns:
            List of ConflictAnalysis objects
        """
        return [self.process_sample(sample) for sample in samples]
    
    def get_conflict_samples(self, analyses: List[ConflictAnalysis]) -> List[ConflictAnalysis]:
        """
        Filter and return only samples with conflicts.
        
        Args:
            analyses: List of ConflictAnalysis objects
            
        Returns:
            List of ConflictAnalysis objects with is_conflict=True
        """
        return [a for a in analyses if a.is_conflict]
    
    def get_statistics(self, analyses: List[ConflictAnalysis]) -> Dict[str, Any]:
        """
        Generate statistics about conflicts in the dataset.
        
        Args:
            analyses: List of ConflictAnalysis objects
            
        Returns:
            Dictionary with conflict statistics
        """
        total_samples = len(analyses)
        conflict_samples = [a for a in analyses if a.is_conflict]
        num_conflicts = len(conflict_samples)
        
        # Group conflicts by reason
        reason_counts = Counter()
        for sample in conflict_samples:
            if sample.conflict_reason:
                # Extract primary reason
                primary_reason = sample.conflict_reason.split('|')[0].strip()
                reason_counts[primary_reason] += 1
        
        # Confidence distribution
        confidences = [a.confidence for a in analyses]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return {
            'total_samples': total_samples,
            'conflict_samples': num_conflicts,
            'conflict_ratio': f"{num_conflicts}/{total_samples} ({100*num_conflicts/total_samples:.1f}%)",
            'average_confidence': round(avg_confidence, 3),
            'conflict_reasons': dict(reason_counts),
            'confidence_distribution': {
                'perfect': len([c for c in confidences if c == 1.0]),
                'high': len([c for c in confidences if 0.8 <= c < 1.0]),
                'medium': len([c for c in confidences if 0.5 <= c < 0.8]),
                'low': len([c for c in confidences if c < 0.5])
            }
        }


class DatasetProcessor:
    """Handles loading and saving datasets"""
    
    @staticmethod
    def load_jsonl(file_path: str) -> List[Dict[str, Any]]:
        """Load JSONL file"""
        samples = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    samples.append(json.loads(line))
        return samples
    
    @staticmethod
    def save_jsonl(file_path: str, analyses: List[ConflictAnalysis]) -> None:
        """Save analyses to JSONL file"""
        with open(file_path, 'w', encoding='utf-8') as f:
            for analysis in analyses:
                f.write(json.dumps(analysis.to_dict()) + '\n')
    
    @staticmethod
    def save_conflicts_jsonl(file_path: str, analyses: List[ConflictAnalysis]) -> None:
        """Save only conflict samples to JSONL file"""
        conflict_samples = [a for a in analyses if a.is_conflict]
        DatasetProcessor.save_jsonl(file_path, conflict_samples)


if __name__ == "__main__":
    # Example usage
    detector = ConflictDetector(label_fields=['intent', 'urgency'])
    
    # Load dataset
    samples = DatasetProcessor.load_jsonl('tickets_label.jsonl')
    
    # Process all samples
    analyses = detector.process_dataset(samples)
    
    # Get statistics
    stats = detector.get_statistics(analyses)
    print("Dataset Statistics:")
    print(json.dumps(stats, indent=2))
    
    # Save all analyses
    DatasetProcessor.save_jsonl('tickets_conflict_analysis.jsonl', analyses)
    print(f"\nFull analysis saved to tickets_conflict_analysis.jsonl")
    
    # Save only conflicts
    DatasetProcessor.save_conflicts_jsonl('tickets_conflicts.jsonl', analyses)
    print(f"Conflicts saved to tickets_conflicts.jsonl")
