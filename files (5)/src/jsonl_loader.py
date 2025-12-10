"""
jsonl_loader.py - Utility to load rules from JSONL format

JSONL (JSON Lines) format has one JSON object per line, making it:
- Easy to append new rules
- Git-friendly (line-by-line diffs)
- Streamable for large files
"""

import json
from typing import Dict, List, Optional
from pathlib import Path
from collections import defaultdict


def load_rules_from_jsonl(jsonl_path: str) -> Dict:
    """
    Load rules from a JSONL file and convert to the standard rules.json format.
    
    Args:
        jsonl_path: Path to the .jsonl file
        
    Returns:
        Dictionary in the same format as rules.json
        
    Example JSONL line:
        {"category": "programming_languages", "pattern": "\\bPython\\b", "skill": "Python", "case_sensitive": false}
    """
    path = Path(jsonl_path)
    if not path.exists():
        raise FileNotFoundError(f"JSONL file not found: {jsonl_path}")
    
    # Group rules by category
    categories: Dict[str, List[Dict]] = defaultdict(list)
    
    with open(path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):  # Skip empty lines and comments
                continue
            
            try:
                rule = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON on line {line_num}: {e}")
            
            # Validate required fields
            required = ['category', 'pattern', 'skill']
            for field in required:
                if field not in rule:
                    raise ValueError(f"Missing '{field}' on line {line_num}")
            
            category = rule.pop('category')
            categories[category].append(rule)
    
    # Build the standard format
    result = {
        'version': '1.0.0',
        'description': f'Rules loaded from {path.name}',
        'categories': {}
    }
    
    for category, rules in categories.items():
        result['categories'][category] = {
            'description': f'{category.replace("_", " ").title()}',
            'rules': rules
        }
    
    return result


def save_rules_to_jsonl(rules_dict: Dict, output_path: str) -> int:
    """
    Convert rules.json format to JSONL and save.
    
    Args:
        rules_dict: Rules dictionary in standard format
        output_path: Path for output JSONL file
        
    Returns:
        Number of rules written
    """
    count = 0
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for category, category_data in rules_dict.get('categories', {}).items():
            for rule in category_data.get('rules', []):
                jsonl_rule = {
                    'category': category,
                    'pattern': rule['pattern'],
                    'skill': rule['skill'],
                    'case_sensitive': rule.get('case_sensitive', False)
                }
                f.write(json.dumps(jsonl_rule) + '\n')
                count += 1
    
    return count


def append_rule_to_jsonl(
    jsonl_path: str,
    category: str,
    pattern: str,
    skill: str,
    case_sensitive: bool = False
) -> None:
    """
    Append a single rule to a JSONL file.
    
    Args:
        jsonl_path: Path to JSONL file
        category: Rule category
        pattern: Regex pattern
        skill: Skill name
        case_sensitive: Case sensitivity flag
    """
    rule = {
        'category': category,
        'pattern': pattern,
        'skill': skill,
        'case_sensitive': case_sensitive
    }
    
    with open(jsonl_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rule) + '\n')


def get_jsonl_stats(jsonl_path: str) -> Dict:
    """
    Get statistics about a JSONL rules file.
    
    Args:
        jsonl_path: Path to JSONL file
        
    Returns:
        Dictionary with statistics
    """
    categories = defaultdict(int)
    total = 0
    
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            try:
                rule = json.loads(line)
                categories[rule.get('category', 'unknown')] += 1
                total += 1
            except json.JSONDecodeError:
                continue
    
    return {
        'total_rules': total,
        'categories': dict(categories),
        'category_count': len(categories)
    }


# Example usage
if __name__ == "__main__":
    import sys
    
    # Demo: Load JSONL and print stats
    jsonl_file = "config/rules.jsonl"
    
    if Path(jsonl_file).exists():
        print(f"Loading rules from: {jsonl_file}")
        print("-" * 50)
        
        stats = get_jsonl_stats(jsonl_file)
        print(f"Total rules: {stats['total_rules']}")
        print(f"Categories: {stats['category_count']}")
        print("\nRules per category:")
        for cat, count in sorted(stats['categories'].items()):
            print(f"  {cat}: {count}")
        
        print("\n" + "-" * 50)
        print("Converting to standard format...")
        
        rules = load_rules_from_jsonl(jsonl_file)
        print(f"Loaded {sum(len(c['rules']) for c in rules['categories'].values())} rules")
        
        # Show how to use with the pipeline
        print("\n" + "=" * 50)
        print("USAGE WITH PIPELINE:")
        print("=" * 50)
        print("""
from jsonl_loader import load_rules_from_jsonl
from rule_engine import RuleEngine

# Load JSONL rules
rules_dict = load_rules_from_jsonl('config/rules.jsonl')

# Use with RuleEngine
engine = RuleEngine()
engine.load_rules_from_dict(rules_dict)

# Or use with full pipeline
from pipeline import SkillExtractionPipeline

pipeline = SkillExtractionPipeline()
pipeline.rule_engine.load_rules_from_dict(rules_dict)
pipeline.extractor = SkillExtractor(rule_engine=pipeline.rule_engine)

# Now extract as normal
result = pipeline.process_single("Looking for Python developer")
print(result.skills)
""")
    else:
        print(f"File not found: {jsonl_file}")
        print("Run from the skill_extractor directory")
