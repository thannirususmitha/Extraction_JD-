"""
Skill Extractor - Rule-based NER for Job Descriptions

A complete pipeline for extracting skills and technologies from job descriptions
using configurable rule-based pattern matching.

Modules:
    - data_cleaner: Text preprocessing and cleaning
    - rule_engine: Rule management and regex compilation
    - skill_extractor: Core extraction logic
    - analytics: Statistics and visualization
    - pipeline: High-level orchestration
"""

from pathlib import Path
import sys

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Version
__version__ = "1.0.0"
__author__ = "Skill Extractor"
