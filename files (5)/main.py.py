#!/usr/bin/env python3
"""
demo.py - Demonstration Script for JD Skill Extraction Pipeline

Demonstrates:
1. Loading segregated rule files by category
2. Processing single job descriptions
3. Processing multiple job descriptions
4. Adding new rules dynamically
5. Generating analytics with graphs and tables
"""

import sys
import json
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"    
sys.path.insert(0, str(src_path))

from pipeline import SkillExtractionPipeline
from skill_extractor import ExtractionResult, BatchExtractionResult


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70 + "\n")

## ............ Segregating rule files by category ..........##


def demo_segregated_rules(pipeline):
    """Demonstrate segregated rule files."""
    print_section("1: Segregated Rule Files")
    
    print("Rule files loaded by category:")
    print("-" * 50)
    
    categories = pipeline.get_categories()
    for cat in sorted(categories):
        rules_count = len(pipeline.rule_engine.rules_by_file.get(cat, []))
        print(f"  📁 {cat.replace('_', ' ').title():<30} {rules_count} rules")
    
    print(f"\n  Total: {pipeline.rule_engine.get_total_rules()} rules across {len(categories)} files")

##................Single Job Description Extraction.............##


def demo_single_extraction(pipeline):
    """Demonstrate single job description extraction."""
    print_section("2: Single Job Description Extraction")
    
    description = """
    We are looking for a Senior Data Engineer with strong experience in 
    Python, SQL, and cloud platforms. The ideal candidate should have 
    hands-on experience with Apache Spark, Databricks, AWS services 
    (S3, Redshift, Glue), and dbt for data transformation. Knowledge of 
    Docker, Kubernetes, and CI/CD pipelines is a plus.
    """
    
    print("Input Job Description:")
    print("-" * 50)
    print(description.strip())
    print("-" * 50)
    
    result = pipeline.process_single(description, role="Senior Data Engineer")
    
    print(f"\n✅ Extracted {len(result.skills)} skills:")
    print("-" * 50)
    
    for category, skills in sorted(result.skills_by_category.items()):
        print(f"\n  📁 {category.replace('_', ' ').upper()}:")
        for skill in skills:
            print(f"     • {skill}")
    
    return result


## ...................Batch Processing (Multiple Jobs)...........##


def demo_batch_extraction(pipeline):
    """Demonstrate batch processing."""
    print_section("3: Batch Processing (Multiple Jobs)")
    
    data_file = Path(__file__).parent / "data" / "job_descriptions.json"
    
    print(f"Loading job descriptions from: {data_file}")
    
    result = pipeline.process_file(str(data_file))
    
    print(f"\n✅ Processed {result.jobs_processed} job descriptions")
    print(f"✅ Found {len(result.all_skills)} unique skills")
    
    print("\n" + "Skills Found per Job:")
    print("-" * 50)
    
    for job_result in result.results:
        print(f"\n  📋 {job_result.role}:")
        skills_display = ', '.join(job_result.skills[:8])
        print(f"     {skills_display}")
        if len(job_result.skills) > 8:
            print(f"     ... and {len(job_result.skills) - 8} more")
    
    return result

##..................Adding New Rules Dynamically............##


def demo_add_rules(pipeline):
    """Demonstrate adding rules dynamically."""
    print_section("4: Adding New Rules Dynamically")
    
    print(f"Current rule count: {pipeline.rule_engine.get_total_rules()}")
    
    new_rules = [
        ('python_developer', r'\bUvicorn\b', 'Uvicorn'),
        ('machine_learning', r'\bOllama\b', 'Ollama'),
        ('data_engineer', r'\bIceberg\b', 'Apache Iceberg'),
        ('devops_engineer', r'\bFlyway\b', 'Flyway'),
    ]
    
    print("\nAdding new rules:")
    for category, pattern, skill in new_rules:
        success = pipeline.add_rule(category, pattern, skill)
        status = "✅" if success else "❌"
        print(f"  {status} {skill} -> {category}")
    
    print(f"\nNew rule count: {pipeline.rule_engine.get_total_rules()}")
    
    # Test new rules
    test_text = "Looking for developer with Uvicorn, Ollama, and Apache Iceberg experience"
    result = pipeline.process_single(test_text, role="Test Role")
    
    print(f"\nTest extraction with new rules:")
    print(f"  Input: '{test_text}'")
    print(f"  Found: {result.skills}")


##..................Analytics - Tables & Graphs............##


def demo_analytics(pipeline, batch_result):
    """Demonstrate analytics with graphs and tables."""
    print_section("5: Analytics - Tables & Graphs")
    
    analytics = pipeline.analyze(batch_result)
    
    # Show table
    print("Summary Table:")
    print(pipeline.generate_table())
    
    # Create visualizations
    output_dir = Path(__file__).parent / "output"
    output_dir.mkdir(exist_ok=True)
    
    print(f"\nGenerating visualizations to: {output_dir}/")
    
    output_files = pipeline.create_visualizations(
        str(output_dir),
        show_plots=False,
        result=batch_result
    )
    
    print("\nGenerated files:")
    for name, path in output_files.items():
        print(f"  • {name}: {Path(path).name}")

##.................Export Results...............##

def demo_export_results(pipeline, batch_result):
    """Demonstrate exporting results."""
    print_section("6: Export Results")
    
    output_dir = Path(__file__).parent / "output"
    
    # Export full results as JSON
    result_dict = batch_result.to_dict()
    json_path = output_dir / "extraction_results.json"
    
    with open(json_path, 'w') as f:
        json.dump(result_dict, f, indent=2)
    
    print(f"✅ Full results saved to: {json_path}")
    
    # Show structure
    print("\nResult structure:")
    print(f"  jobs_processed: {result_dict['jobs_processed']}")
    print(f"  unique_skills_found: {result_dict['unique_skills_found']}")
    print(f"  skill_frequency: {{{len(result_dict['skill_frequency'])} items}}")
    print(f"  skills_by_role: {{{len(result_dict['skills_by_role'])} roles}}")


def main():
    """Run all demonstrations."""
    print("\n" + "*" * 35)
    print("\n   JD SKILL EXTRACTION PIPELINE - DEMONSTRATION")
    print("\n" + "*" * 35)
    
    # Initialize pipeline with segregated rules
    rules_dir = Path(__file__).parent / "config" / "rules"
    pipeline = SkillExtractionPipeline(str(rules_dir))
    
    # Run demos
    demo_segregated_rules(pipeline)
    single_result = demo_single_extraction(pipeline)
    batch_result = demo_batch_extraction(pipeline)
    demo_add_rules(pipeline)
    demo_analytics(pipeline, batch_result)
    demo_export_results(pipeline, batch_result)
    
    print_section("DEMONSTRATION COMPLETE")
    
'''    print("""
How to use this pipeline in your code:
--------------------------------------

from src.pipeline import SkillExtractionPipeline

# Initialize with segregated rule files
pipeline = SkillExtractionPipeline('config/rules')

# Process single job description
result = pipeline.process_single(
    "Looking for Python developer with AWS experience",
    role="Python Developer"
)
print(result.skills)  # ['AWS', 'Python']

# Process multiple jobs from JSON file
batch_result = pipeline.process_file('data/job_descriptions.json')

# Add new rules to specific category files
pipeline.add_rule('python_developer', r'\\bFastAPI\\b', 'FastAPI')

# Generate analytics with graphs and tables
pipeline.create_visualizations('./output', show_plots=True)

# Get formatted table
print(pipeline.generate_table())

# Get full report
print(pipeline.generate_report())

Rule File Categories:
---------------------
• java_developer.jsonl      - Java ecosystem skills
• python_developer.jsonl    - Python ecosystem skills
• data_scientist.jsonl      - Data science skills
• machine_learning.jsonl    - ML/AI skills
• data_engineer.jsonl       - Data engineering skills
• fullstack_developer.jsonl - Full stack web skills
• devops_engineer.jsonl     - DevOps/Cloud skills
• data_analyst.jsonl        - Data analysis skills
• uiux_designer.jsonl       - UI/UX design skills
• software_tester.jsonl     - Testing/QA skills
• business_analyst.jsonl    - Business analysis skills
• cloud_platforms.jsonl     - AWS/Azure/GCP skills
• databases.jsonl           - Database technologies
• soft_skills.jsonl         - Soft skills & methodologies
""")'''


if __name__ == "__main__":
    main()
