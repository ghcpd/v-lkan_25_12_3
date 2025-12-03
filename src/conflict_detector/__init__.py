"""Conflict detection and resolution package for multi-annotator datasets."""

from .logic import process_records, process_jsonl_file
__all__ = ["process_records", "process_jsonl_file"]
