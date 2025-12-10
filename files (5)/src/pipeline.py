"""
pipeline.py - Complete Skill Extraction Pipeline

Main entry point that orchestrates:
- Data cleaning
- Rule loading from segregated files
- Skill extraction
- Analytics and visualization

Usage:
    # Single job description
    python pipeline.py --text "Looking for Python developer with AWS experience"
    
    # JSON file with multiple jobs
    python pipeline.py --file data/job_descriptions.json
    
    # With custom rules directory
    python pipeline.py --file data/jobs.json --rules-dir config/rules
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Union

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from data_cleaner import DataCleaner
from rule_engine import RuleEngine
from skill_extractor import SkillExtractor, ExtractionResult, BatchExtractionResult
from analytics import SkillAnalytics, create_analytics_dashboard


class SkillExtractionPipeline:
    """
    Complete pipeline for skill extraction from job descriptions.
    
    Combines all components:
    - DataCleaner: For preprocessing text
    - RuleEngine: For managing extraction rules from multiple files
    - SkillExtractor: For extracting skills
    - SkillAnalytics: For analysis and visualization
    """
    
    def __init__(self, rules_dir: Optional[str] = None):
        """
        Initialize the pipeline.
        
        Args:
            rules_dir: Path to directory containing rule JSONL files
        """
        self.cleaner = DataCleaner()
        self.rule_engine = RuleEngine()
        self.extractor = None
        self.analytics = None
        self.last_result = None
        
        # Default rules directory
        default_rules = Path(__file__).parent.parent / "config" / "rules"
        
        if rules_dir:
            self.load_rules(rules_dir)
        elif default_rules.exists():
            self.load_rules(str(default_rules))
        else:
            print("Warning: No rules directory found. Use load_rules() to load rules.")
    
    def load_rules(self, rules_dir: str) -> None:
        """
        Load extraction rules from a directory containing JSONL files.
        
        Args:
            rules_dir: Path to rules directory
        """
        self.rule_engine.load_rules_from_directory(rules_dir)
        self.extractor = SkillExtractor(rule_engine=self.rule_engine)
    
    def add_rule(
        self,
        category: str,
        pattern: str,
        skill: str,
        case_sensitive: bool = False
    ) -> bool:
        """
        Add a new extraction rule dynamically.
        
        Args:
            category: Category/file name for the rule
            pattern: Regex pattern to match
            skill: Skill name to extract
            case_sensitive: Case sensitivity flag
            
        Returns:
            True if rule was added successfully
        """
        success = self.rule_engine.add_rule(category, pattern, skill, case_sensitive)
        if success:
            self.extractor = SkillExtractor(rule_engine=self.rule_engine)
            print(f"Added rule: {skill} -> {category}")
        return success
    
    def remove_rule(self, category: str, skill: str) -> bool:
        """Remove an extraction rule."""
        success = self.rule_engine.remove_rule(category, skill)
        if success:
            self.extractor = SkillExtractor(rule_engine=self.rule_engine)
            print(f"Removed rule: {skill} from {category}")
        return success
    
    def process(
        self,
        input_data: Union[str, Dict, List[Dict]]
    ) -> Union[ExtractionResult, BatchExtractionResult]:
        """
        Process input data and extract skills.
        
        Args:
            input_data: File path, raw text, single job dict, or list of jobs
            
        Returns:
            ExtractionResult for single job, BatchExtractionResult for multiple
        """
        if not self.extractor:
            raise RuntimeError("No rules loaded. Call load_rules() first.")
        
        self.last_result = self.extractor.extract(input_data)
        return self.last_result
    
    def process_single(self, description: str, role: str = "Unknown") -> ExtractionResult:
        """Process a single job description string."""
        job = {'id': 1, 'role': role, 'description': description}
        return self.process(job)
    
    def process_file(self, file_path: str) -> Union[ExtractionResult, BatchExtractionResult]:
        """Process job descriptions from a JSON file."""
        return self.process(file_path)
    
    def analyze(
        self,
        result: Optional[Union[ExtractionResult, BatchExtractionResult]] = None
    ) -> SkillAnalytics:
        """Create analytics for extraction results."""
        result = result or self.last_result
        if not result:
            raise ValueError("No result to analyze. Run process() first.")
        
        self.analytics = SkillAnalytics(result)
        return self.analytics
    
    def generate_report(
        self,
        result: Optional[Union[ExtractionResult, BatchExtractionResult]] = None
    ) -> str:
        """Generate a text report of extraction results."""
        analytics = self.analyze(result)
        return analytics.generate_report()
    
    def generate_table(
        self,
        result: Optional[Union[ExtractionResult, BatchExtractionResult]] = None
    ) -> str:
        """Generate a formatted table of results."""
        analytics = self.analyze(result)
        return analytics.generate_table()
    
    def create_visualizations(
        self,
        output_dir: str = "./output",
        show_plots: bool = False,
        result: Optional[Union[ExtractionResult, BatchExtractionResult]] = None
    ) -> Dict[str, str]:
        """Create visualization charts and save them."""
        result = result or self.last_result
        if not result:
            raise ValueError("No result to visualize. Run process() first.")
        
        return create_analytics_dashboard(result, output_dir, show_plots)
    
    def run_full_pipeline(
        self,
        input_data: Union[str, Dict, List[Dict]],
        output_dir: str = "./output",
        show_plots: bool = False
    ) -> Dict:
        """
        Run the complete pipeline: process, analyze, visualize.
        
        Args:
            input_data: Input data to process
            output_dir: Directory for output files
            show_plots: Whether to display plots
            
        Returns:
            Dictionary with results, analytics, and file paths
        """
        print("=" * 60)
        print("SKILL EXTRACTION PIPELINE")
        print("=" * 60)
        
        # Step 1: Process
        print("\n[1/4] Cleaning and processing job descriptions...")
        result = self.process(input_data)
        
        if isinstance(result, BatchExtractionResult):
            print(f"      ✓ Processed {result.jobs_processed} jobs")
            print(f"      ✓ Found {len(result.all_skills)} unique skills")
        else:
            print(f"      ✓ Processed job: {result.role}")
            print(f"      ✓ Found {len(result.skills)} skills")
        
        # Step 2: Analyze
        print("\n[2/4] Computing analytics...")
        analytics = self.analyze(result)
        print("      ✓ Statistics computed")
        
        # Step 3: Generate Table
        print("\n[3/4] Generating summary table...")
        table = self.generate_table()
        print(table)
        
        # Step 4: Visualize
        print("\n[4/4] Creating visualizations...")
        output_files = self.create_visualizations(output_dir, show_plots, result)
        
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)
        print(f"\nOutput files saved to: {output_dir}/")
        for name, path in output_files.items():
            print(f"  • {name}: {Path(path).name}")
        
        return {
            'result': result,
            'analytics': analytics.stats,
            'output_files': output_files
        }
    
    def get_rules_summary(self) -> str:
        """Get summary of loaded rules."""
        return self.rule_engine.export_summary()
    
    def get_categories(self) -> List[str]:
        """Get list of rule categories."""
        return self.rule_engine.get_categories()


def main():
    """Command-line interface for the pipeline."""
    parser = argparse.ArgumentParser(
        description="Extract skills from job descriptions using rule-based NER"
    )
    
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--file', '-f', help='Path to JSON file containing job descriptions')
    input_group.add_argument('--text', '-t', help='Single job description text')
    
    parser.add_argument('--rules-dir', '-r', help='Path to rules directory')
    parser.add_argument('--output', '-o', default='./output', help='Output directory')
    parser.add_argument('--show-plots', action='store_true', help='Display plots')
    parser.add_argument('--json-output', action='store_true', help='Output results as JSON')
    parser.add_argument('--role', default='Unknown', help='Job role (used with --text)')
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = SkillExtractionPipeline(rules_dir=args.rules_dir)
    
    # Process input
    if args.file:
        result = pipeline.run_full_pipeline(
            args.file,
            output_dir=args.output,
            show_plots=args.show_plots
        )
    else:
        result = pipeline.run_full_pipeline(
            {'id': 1, 'role': args.role, 'description': args.text},
            output_dir=args.output,
            show_plots=args.show_plots
        )
    
    # Output results
    if args.json_output:
        if isinstance(result['result'], BatchExtractionResult):
            print(json.dumps(result['result'].to_dict(), indent=2))
        else:
            print(json.dumps(result['result'].to_dict(), indent=2))
    else:
        print("\n" + pipeline.generate_report())


if __name__ == "__main__":
    main()
