"""
Label Resolution System

This module provides intelligent label suggestion based on reasoning,
not just majority voting. Includes confidence scoring and explanations.
"""

from typing import List, Dict, Any, Optional
from conflict_analyzer import ConflictAnalyzer


class LabelResolver:
    """Resolves annotation conflicts with intelligent suggestions."""
    
    def __init__(self):
        self.analyzer = ConflictAnalyzer()
    
    def suggest_label(
        self,
        text: str,
        annotations: List[Dict[str, str]],
        distributions: Dict[str, Dict[str, int]],
        conflicts_by_field: Dict[str, bool]
    ) -> Dict[str, Any]:
        """
        Suggest final label with reasoning and confidence.
        
        Args:
            text: The text being annotated
            annotations: List of annotations
            distributions: Label distributions by field
            conflicts_by_field: Dictionary of fields with conflicts
            
        Returns:
            Dictionary with suggested label, confidence, and reasoning
        """
        suggested = {}
        reasoning_parts = []
        overall_confidence = 100.0
        
        for field in ['intent', 'urgency']:
            field_suggestion = self._suggest_field_label(
                text, field, annotations, distributions.get(field, {}),
                conflicts_by_field.get(field, False)
            )
            
            suggested[field] = field_suggestion['label']
            reasoning_parts.append(field_suggestion['reasoning'])
            overall_confidence = min(overall_confidence, field_suggestion['confidence'])
        
        # Format final label
        final_label = f"intent:{suggested['intent']} | urgency:{suggested['urgency']}"
        
        return {
            'label': final_label,
            'confidence': overall_confidence,
            'reasoning': ' '.join(reasoning_parts),
            'breakdown': suggested
        }
    
    def _suggest_field_label(
        self,
        text: str,
        field: str,
        annotations: List[Dict[str, str]],
        distribution: Dict[str, int],
        has_conflict: bool
    ) -> Dict[str, Any]:
        """
        Suggest label for a specific field with reasoning.
        
        Args:
            text: The text being annotated
            field: Field name (intent or urgency)
            annotations: List of annotations
            distribution: Label distribution for this field
            has_conflict: Whether this field has conflicts
            
        Returns:
            Dictionary with label, confidence, and reasoning
        """
        if not distribution:
            return {
                'label': 'unknown',
                'confidence': 0,
                'reasoning': f'No {field} annotations available.'
            }
        
        total = sum(distribution.values())
        most_common = max(distribution.items(), key=lambda x: x[1])
        majority_label = most_common[0]
        majority_count = most_common[1]
        majority_pct = (majority_count / total) * 100
        
        if not has_conflict:
            # Unanimous decision
            return {
                'label': majority_label,
                'confidence': 100,
                'reasoning': f'{field.capitalize()} unanimously labeled as "{majority_label}" by all annotators.'
            }
        
        # Has conflict - apply reasoning
        text_lower = text.lower()
        
        if field == 'intent':
            return self._resolve_intent_conflict(
                text, text_lower, distribution, majority_label, majority_count, total
            )
        else:  # urgency
            return self._resolve_urgency_conflict(
                text, text_lower, distribution, majority_label, majority_count, total
            )
    
    def _resolve_intent_conflict(
        self,
        text: str,
        text_lower: str,
        distribution: Dict[str, int],
        majority_label: str,
        majority_count: int,
        total: int
    ) -> Dict[str, Any]:
        """Resolve intent conflicts with contextual reasoning."""
        
        majority_pct = (majority_count / total) * 100
        labels = list(distribution.keys())
        
        # Apply contextual rules
        reasoning_parts = []
        confidence = majority_pct
        suggested_label = majority_label
        
        # Rule 1: Check for explicit bug indicators
        bug_keywords = ['crash', 'error', 'bug', 'broken', 'not working', 'won\'t open', 'failed', 'blank']
        if any(keyword in text_lower for keyword in bug_keywords):
            if 'bug_report' in distribution:
                suggested_label = 'bug_report'
                confidence = 85
                reasoning_parts.append(
                    f'Text contains explicit bug indicators ("{", ".join([k for k in bug_keywords if k in text_lower])}"), '
                    f'suggesting "bug_report" despite {majority_label} having {majority_count}/{total} votes.'
                )
        
        # Rule 2: Check for billing/payment indicators
        billing_keywords = ['refund', 'payment', 'charged', 'billing', 'subscription', 'paid']
        if any(keyword in text_lower for keyword in billing_keywords):
            # If both bug and billing mentioned, consider which is primary
            if 'bug_report' in distribution and 'billing_issue' in distribution:
                if 'refund' in text_lower or 'charged' in text_lower:
                    suggested_label = 'billing_issue'
                    confidence = 75
                    reasoning_parts.append(
                        f'Text mentions both technical issues and billing concerns. '
                        f'Primary intent appears to be "billing_issue" based on focus on financial transaction.'
                    )
                else:
                    suggested_label = 'bug_report'
                    confidence = 75
                    reasoning_parts.append(
                        f'Text mentions billing context but primary issue is technical failure, '
                        f'suggesting "bug_report" as primary intent.'
                    )
        
        # Rule 3: Account vs subscription distinction
        if 'account_issue' in distribution and 'subscription_issue' in distribution:
            if 'subscription' in text_lower or 'renewal' in text_lower:
                suggested_label = 'subscription_issue'
                confidence = 80
                reasoning_parts.append(
                    f'Text explicitly mentions subscription-related terms, '
                    f'classifying as "subscription_issue" rather than general account issue.'
                )
        
        # Default to majority if no rules applied
        if not reasoning_parts:
            reasoning_parts.append(
                f'{majority_label.capitalize()} selected based on majority vote '
                f'({majority_count}/{total} = {majority_pct:.1f}%). '
                f'Other labels: {", ".join([f"{k} ({v})" for k, v in distribution.items() if k != majority_label])}.'
            )
            confidence = majority_pct
        
        return {
            'label': suggested_label,
            'confidence': confidence,
            'reasoning': ' '.join(reasoning_parts)
        }
    
    def _resolve_urgency_conflict(
        self,
        text: str,
        text_lower: str,
        distribution: Dict[str, int],
        majority_label: str,
        majority_count: int,
        total: int
    ) -> Dict[str, Any]:
        """Resolve urgency conflicts with contextual reasoning."""
        
        majority_pct = (majority_count / total) * 100
        reasoning_parts = []
        confidence = majority_pct
        suggested_label = majority_label
        
        # Rule 1: Critical indicators
        critical_keywords = ['crash', 'critical', 'cannot', 'won\'t open', 'blank screen', 'locked']
        if any(keyword in text_lower for keyword in critical_keywords):
            if 'critical' in distribution or 'high' in distribution:
                suggested_label = 'critical' if 'critical' in distribution else 'high'
                confidence = 90
                reasoning_parts.append(
                    f'Text contains critical/blocking issue indicators ("{", ".join([k for k in critical_keywords if k in text_lower])}"), '
                    f'warranting "{suggested_label}" urgency.'
                )
        
        # Rule 2: High urgency indicators
        high_keywords = ['need', 'please help', 'assist', 'urgent', 'immediately']
        if any(keyword in text_lower for keyword in high_keywords) and not reasoning_parts:
            if 'high' in distribution:
                suggested_label = 'high'
                confidence = 80
                reasoning_parts.append(
                    f'Text expresses urgent need for assistance, suggesting "high" urgency level.'
                )
        
        # Rule 3: Low urgency indicators
        low_keywords = ['want to know', 'inquire', 'what is', 'how can', 'information']
        if any(keyword in text_lower for keyword in low_keywords) and not reasoning_parts:
            if 'low' in distribution or 'medium' in distribution:
                suggested_label = 'low' if 'low' in distribution else 'medium'
                confidence = 85
                reasoning_parts.append(
                    f'Text is informational or inquiry-based, suggesting "{suggested_label}" urgency.'
                )
        
        # Default to majority if no rules applied
        if not reasoning_parts:
            reasoning_parts.append(
                f'{majority_label.capitalize()} urgency selected based on majority vote '
                f'({majority_count}/{total} = {majority_pct:.1f}%). '
                f'Distribution: {", ".join([f"{k} ({v})" for k, v in distribution.items()])}.'
            )
            confidence = majority_pct
        
        return {
            'label': suggested_label,
            'confidence': confidence,
            'reasoning': ' '.join(reasoning_parts)
        }
