"""
Multi-Annotator Conflict Detection Module

This module provides core functionality for detecting annotation conflicts
across multiple annotators in a labeling dataset.
"""

from typing import List, Dict, Any, Tuple
from collections import Counter
import json


class ConflictDetector:
    """Detects conflicts in multi-annotator datasets."""
    
    def __init__(self):
        self.label_fields = ['intent', 'urgency']
    
    def has_conflict(self, annotations: List[Dict[str, str]]) -> bool:
        """
        Check if there are conflicts in the annotations.
        
        Args:
            annotations: List of annotation dictionaries with annotator and labels
            
        Returns:
            True if there's a conflict, False otherwise
        """
        for field in self.label_fields:
            values = [ann.get(field) for ann in annotations if field in ann]
            if len(set(values)) > 1:
                return True
        return False
    
    def get_conflicts_by_field(self, annotations: List[Dict[str, str]]) -> Dict[str, bool]:
        """
        Identify which fields have conflicts.
        
        Args:
            annotations: List of annotation dictionaries
            
        Returns:
            Dictionary mapping field names to conflict status
        """
        conflicts = {}
        for field in self.label_fields:
            values = [ann.get(field) for ann in annotations if field in ann]
            conflicts[field] = len(set(values)) > 1
        return conflicts
    
    def get_label_distribution(self, annotations: List[Dict[str, str]]) -> Dict[str, Dict[str, int]]:
        """
        Get distribution of labels for each field.
        
        Args:
            annotations: List of annotation dictionaries
            
        Returns:
            Dictionary mapping fields to their label distributions
        """
        distributions = {}
        for field in self.label_fields:
            values = [ann.get(field) for ann in annotations if field in ann]
            distributions[field] = dict(Counter(values))
        return distributions
    
    def get_majority_label(self, annotations: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Get majority label for each field with count and percentage.
        
        Args:
            annotations: List of annotation dictionaries
            
        Returns:
            Dictionary with majority labels and their statistics
        """
        majority_labels = {}
        distributions = self.get_label_distribution(annotations)
        
        for field, dist in distributions.items():
            if dist:
                most_common = max(dist.items(), key=lambda x: x[1])
                total = sum(dist.values())
                majority_labels[field] = {
                    'label': most_common[0],
                    'count': most_common[1],
                    'total': total,
                    'percentage': (most_common[1] / total) * 100 if total > 0 else 0,
                    'is_unanimous': most_common[1] == total
                }
        
        return majority_labels
    
    def format_labels_for_output(self, annotations: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Format annotations for output with combined label.
        
        Args:
            annotations: List of annotation dictionaries
            
        Returns:
            Formatted list with annotator and combined label
        """
        formatted = []
        for ann in annotations:
            label_parts = []
            for field in self.label_fields:
                if field in ann:
                    label_parts.append(f"{field}:{ann[field]}")
            
            formatted.append({
                'annotator': ann.get('annotator', 'unknown'),
                'label': ' | '.join(label_parts) if label_parts else 'no_label'
            })
        
        return formatted
