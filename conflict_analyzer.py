"""
Conflict Analysis Engine

This module analyzes the causes of disagreements between annotators
and provides detailed reasoning for conflicts.
"""

from typing import List, Dict, Any, Optional
import re


class ConflictAnalyzer:
    """Analyzes causes of annotation disagreements."""
    
    # Keywords that indicate ambiguity or complexity
    AMBIGUITY_KEYWORDS = [
        'but', 'however', 'although', 'while', 'yet', 'except',
        'despite', 'nevertheless', 'though', 'still'
    ]
    
    MULTI_ASPECT_KEYWORDS = [
        'and', 'also', 'additionally', 'plus', 'as well as',
        'both', 'either', 'or', 'neither'
    ]
    
    def __init__(self):
        pass
    
    def analyze_conflict_reason(
        self,
        text: str,
        annotations: List[Dict[str, str]],
        conflicts_by_field: Dict[str, bool],
        distributions: Dict[str, Dict[str, int]]
    ) -> str:
        """
        Analyze and explain the reason for annotation conflicts.
        
        Args:
            text: The text being annotated
            annotations: List of annotations
            conflicts_by_field: Dictionary of fields with conflicts
            distributions: Label distributions by field
            
        Returns:
            Human-readable explanation of the conflict
        """
        reasons = []
        
        # Check text characteristics
        text_lower = text.lower()
        has_ambiguity = any(keyword in text_lower for keyword in self.AMBIGUITY_KEYWORDS)
        has_multi_aspect = any(keyword in text_lower for keyword in self.MULTI_ASPECT_KEYWORDS)
        
        # Analyze which fields have conflicts
        conflicting_fields = [field for field, has_conflict in conflicts_by_field.items() if has_conflict]
        
        if not conflicting_fields:
            return None
        
        # Build explanation based on analysis
        if 'intent' in conflicting_fields and 'urgency' in conflicting_fields:
            # Multiple fields in conflict
            if has_ambiguity:
                reasons.append(
                    "Text contains contradictory or qualifying language (e.g., 'but', 'however') "
                    "that makes both intent and urgency ambiguous"
                )
            elif has_multi_aspect:
                reasons.append(
                    "Text describes multiple distinct issues or aspects, leading to disagreement "
                    "on both primary intent and urgency level"
                )
            else:
                reasons.append(
                    "Complex scenario involving multiple classification dimensions, "
                    "requiring interpretation of both issue type and severity"
                )
        
        elif 'intent' in conflicting_fields:
            # Only intent conflict
            intent_dist = distributions.get('intent', {})
            intent_labels = list(intent_dist.keys())
            
            if has_multi_aspect:
                reasons.append(
                    f"Text exhibits characteristics of multiple intents ({', '.join(intent_labels)}), "
                    "such as describing both a bug and a billing concern"
                )
            elif self._check_intent_overlap(intent_labels):
                reasons.append(
                    f"Intents {', '.join(intent_labels)} have overlapping characteristics, "
                    "making classification boundary unclear"
                )
            else:
                reasons.append(
                    f"Intent classification is ambiguous between {', '.join(intent_labels)} "
                    "due to insufficient context or unclear issue description"
                )
        
        elif 'urgency' in conflicting_fields:
            # Only urgency conflict
            urgency_dist = distributions.get('urgency', {})
            urgency_labels = list(urgency_dist.keys())
            
            if 'critical' in urgency_labels and 'high' in urgency_labels:
                reasons.append(
                    "Urgency assessment varies between 'critical' and 'high' - "
                    "the issue severity may be interpreted differently based on "
                    "whether immediate system impact or user impact is prioritized"
                )
            elif 'high' in urgency_labels and 'medium' in urgency_labels:
                reasons.append(
                    "Borderline urgency case between 'high' and 'medium' - "
                    "subjective interpretation of how quickly the issue needs resolution"
                )
            else:
                reasons.append(
                    f"Urgency level disputed between {', '.join(urgency_labels)} "
                    "due to different interpretations of impact severity"
                )
        
        # Add text complexity assessment
        if len(text.split()) < 8:
            reasons.append("Short text with limited context may lead to varied interpretations")
        elif len(text.split()) > 20:
            reasons.append("Lengthy text with multiple details may emphasize different aspects to different annotators")
        
        return '; '.join(reasons) if reasons else "Annotator disagreement without clear textual indicators"
    
    def _check_intent_overlap(self, intents: List[str]) -> bool:
        """
        Check if intents have known overlapping characteristics.
        
        Args:
            intents: List of intent labels
            
        Returns:
            True if intents are known to overlap
        """
        overlapping_pairs = [
            {'bug_report', 'billing_issue'},
            {'bug_report', 'account_issue'},
            {'account_issue', 'subscription_issue'},
            {'billing_issue', 'subscription_issue'}
        ]
        
        intent_set = set(intents)
        for pair in overlapping_pairs:
            if intent_set == pair or intent_set.issubset(pair):
                return True
        
        return False
    
    def calculate_conflict_severity(
        self,
        conflicts_by_field: Dict[str, bool],
        distributions: Dict[str, Dict[str, int]]
    ) -> str:
        """
        Calculate overall conflict severity level.
        
        Args:
            conflicts_by_field: Dictionary of fields with conflicts
            distributions: Label distributions by field
            
        Returns:
            Severity level: 'low', 'medium', or 'high'
        """
        conflicting_fields = [field for field, has_conflict in conflicts_by_field.items() if has_conflict]
        
        if not conflicting_fields:
            return 'none'
        
        # High severity: conflicts in all fields
        if len(conflicting_fields) == len(self._get_all_fields()):
            return 'high'
        
        # Check distribution entropy
        total_entropy = 0
        for field in conflicting_fields:
            dist = distributions.get(field, {})
            if dist:
                total = sum(dist.values())
                # Calculate if distribution is highly split
                max_count = max(dist.values())
                if max_count / total < 0.5:  # No clear majority
                    total_entropy += 1
        
        if total_entropy >= 1:
            return 'high'
        elif len(conflicting_fields) > 1:
            return 'medium'
        else:
            return 'low'
    
    def _get_all_fields(self) -> List[str]:
        """Get list of all annotation fields."""
        return ['intent', 'urgency']
