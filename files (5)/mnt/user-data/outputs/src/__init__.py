"""
JD Skill Extractor - Rule-based NER for Job Descriptions

A complete pipeline for extracting skills from job descriptions
using configurable rule-based pattern matching with segregated rule files.
"""

from .data_cleaner import DataCleaner, clean_single_description, load_and_clean
from .rule_engine import RuleEngine, load_rules
from .skill_extractor import SkillExtractor, ExtractionResult, BatchExtractionResult
from .analytics import SkillAnalytics, create_analytics_dashboard
from .pipeline import SkillExtractionPipeline

__all__ = [
    'DataCleaner',
    'RuleEngine',
    'SkillExtractor',
    'ExtractionResult',
    'BatchExtractionResult',
    'SkillAnalytics',
    'SkillExtractionPipeline',
    'clean_single_description',
    'load_and_clean',
    'load_rules',
    'create_analytics_dashboard',
]

__version__ = "1.0.0"
