"""
rule_engine.py - Rule Management Engine

Handles:
- Loading rules from multiple JSONL files (segregated by role/category)
- Validating rule structure
- Adding/removing/updating rules dynamically
- Compiling regex patterns for efficient matching
"""

import json
import re
from typing import Dict, List, Optional, Tuple, Pattern, Set
from pathlib import Path
from datetime import datetime
from collections import defaultdict


class RuleEngine:
    """
    Manages extraction rules from multiple segregated JSONL files.
    
    Each JSONL file represents a category (e.g., java_developer.jsonl, python_developer.jsonl)
    """
    
    def __init__(self, rules_dir: Optional[str] = None):
        """
        Initialize the RuleEngine.
        
        Args:
            rules_dir: Directory containing rule JSONL files
        """
        self.rules_dir: Optional[Path] = None
        self.rules_by_file: Dict[str, List[Dict]] = {}
        self.compiled_rules: Dict[str, List[Tuple[Pattern, str, str]]] = {}
        self.all_compiled_rules: List[Tuple[Pattern, str, str]] = []
        
        if rules_dir:
            self.load_rules_from_directory(rules_dir)
    
    def load_rules_from_directory(self, rules_dir: str) -> None:
        """
        Load all JSONL rule files from a directory.
        
        Args:
            rules_dir: Path to directory containing .jsonl files
        """
        self.rules_dir = Path(rules_dir)
        
        if not self.rules_dir.exists():
            raise FileNotFoundError(f"Rules directory not found: {rules_dir}")
        
        # Find all JSONL files
        jsonl_files = list(self.rules_dir.glob("*.jsonl"))
        
        if not jsonl_files:
            print(f"Warning: No .jsonl files found in {rules_dir}")
            return
        
        for jsonl_file in jsonl_files:
            self._load_single_file(jsonl_file)
        
        self._compile_all_rules()
        
        print(f"Loaded {self.get_total_rules()} rules from {len(self.rules_by_file)} files")
    
    def _load_single_file(self, file_path: Path) -> None:
        """Load rules from a single JSONL file."""
        category_name = file_path.stem  # filename without extension
        rules = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                try:
                    rule = json.loads(line)
                    self._validate_rule(rule, category_name, line_num)
                    rule['source_file'] = category_name
                    rules.append(rule)
                except json.JSONDecodeError as e:
                    print(f"Warning: Invalid JSON on line {line_num} in {file_path.name}: {e}")
                except ValueError as e:
                    print(f"Warning: {e}")
        
        self.rules_by_file[category_name] = rules
    
    def _validate_rule(self, rule: Dict, category: str, line_num: int) -> None:
        """Validate a single rule structure."""
        required_fields = ['pattern', 'skill']
        
        for field in required_fields:
            if field not in rule:
                raise ValueError(
                    f"Rule on line {line_num} in '{category}' missing required field: {field}"
                )
        
        try:
            re.compile(rule['pattern'])
        except re.error as e:
            raise ValueError(
                f"Invalid regex pattern on line {line_num} in '{category}': {e}"
            )
    
    def _compile_all_rules(self) -> None:
        """Compile all regex patterns for efficient matching."""
        self.compiled_rules = {}
        self.all_compiled_rules = []
        seen_patterns: Set[str] = set()  # Track unique patterns
        
        for category_name, rules in self.rules_by_file.items():
            self.compiled_rules[category_name] = []
            
            for rule in rules:
                case_sensitive = rule.get('case_sensitive', False)
                flags = 0 if case_sensitive else re.IGNORECASE
                pattern_key = f"{rule['pattern']}_{case_sensitive}"
                
                try:
                    pattern = re.compile(rule['pattern'], flags)
                    compiled_entry = (pattern, rule['skill'], category_name)
                    self.compiled_rules[category_name].append(compiled_entry)
                    
                    # Add to all_compiled_rules only if unique
                    if pattern_key not in seen_patterns:
                        self.all_compiled_rules.append(compiled_entry)
                        seen_patterns.add(pattern_key)
                        
                except re.error:
                    continue
    
    def load_single_rule_file(self, file_path: str) -> None:
        """
        Load rules from a single JSONL file.
        
        Args:
            file_path: Path to the JSONL file
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Rule file not found: {file_path}")
        
        self._load_single_file(path)
        self._compile_all_rules()
    
    def get_rules_for_category(self, category: str) -> List[Tuple[Pattern, str, str]]:
        """Get compiled rules for a specific category/file."""
        return self.compiled_rules.get(category, [])
    
    def get_all_compiled_rules(self) -> List[Tuple[Pattern, str, str]]:
        """Get all compiled rules as a flat list."""
        return self.all_compiled_rules
    
    def get_categories(self) -> List[str]:
        """Get list of all category names (file names without extension)."""
        return list(self.rules_by_file.keys())
    
    def get_total_rules(self) -> int:
        """Get total number of rules across all files."""
        return sum(len(rules) for rules in self.rules_by_file.values())
    
    def add_rule(
        self, 
        category: str, 
        pattern: str, 
        skill: str, 
        case_sensitive: bool = False,
        save: bool = True
    ) -> bool:
        """
        Add a new rule to a category.
        
        Args:
            category: Category/file name to add the rule to
            pattern: Regex pattern for matching
            skill: Skill name to extract
            case_sensitive: Whether matching should be case sensitive
            save: Whether to save to file immediately
            
        Returns:
            True if rule was added successfully
        """
        try:
            re.compile(pattern)
        except re.error as e:
            raise ValueError(f"Invalid regex pattern: {e}")
        
        # Create category if doesn't exist
        if category not in self.rules_by_file:
            self.rules_by_file[category] = []
        
        # Check for duplicate
        for existing_rule in self.rules_by_file[category]:
            if existing_rule['pattern'] == pattern:
                return False
        
        new_rule = {
            'pattern': pattern,
            'skill': skill,
            'case_sensitive': case_sensitive,
            'source_file': category
        }
        
        self.rules_by_file[category].append(new_rule)
        
        if save and self.rules_dir:
            self._save_category_rules(category)
        
        self._compile_all_rules()
        return True
    
    def remove_rule(self, category: str, skill: str, save: bool = True) -> bool:
        """Remove a rule by skill name from a category."""
        if category not in self.rules_by_file:
            return False
        
        original_length = len(self.rules_by_file[category])
        self.rules_by_file[category] = [
            r for r in self.rules_by_file[category] if r['skill'] != skill
        ]
        
        if len(self.rules_by_file[category]) < original_length:
            if save and self.rules_dir:
                self._save_category_rules(category)
            self._compile_all_rules()
            return True
        
        return False
    
    def _save_category_rules(self, category: str) -> None:
        """Save rules for a category back to its JSONL file."""
        if not self.rules_dir:
            return
        
        file_path = self.rules_dir / f"{category}.jsonl"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            for rule in self.rules_by_file[category]:
                # Remove source_file before saving
                save_rule = {k: v for k, v in rule.items() if k != 'source_file'}
                f.write(json.dumps(save_rule) + '\n')
    
    def get_stats(self) -> Dict:
        """Get statistics about loaded rules."""
        stats = {
            'total_rules': self.get_total_rules(),
            'total_categories': len(self.rules_by_file),
            'rules_by_category': {
                cat: len(rules) for cat, rules in self.rules_by_file.items()
            }
        }
        return stats
    
    def export_summary(self) -> str:
        """Export a human-readable summary of all rules."""
        lines = [
            "=" * 60,
            "RULE ENGINE SUMMARY",
            "=" * 60,
            "",
            f"Total Rules: {self.get_total_rules()}",
            f"Categories: {len(self.rules_by_file)}",
            ""
        ]
        
        for category, rules in sorted(self.rules_by_file.items()):
            lines.append(f"\n📁 {category.upper().replace('_', ' ')}")
            lines.append(f"   Rules: {len(rules)}")
            
            # Show first 5 skills
            skills = [r['skill'] for r in rules[:5]]
            for skill in skills:
                lines.append(f"   - {skill}")
            
            if len(rules) > 5:
                lines.append(f"   ... and {len(rules) - 5} more")
        
        return "\n".join(lines)
    
    def get_rules_for_role(self, role: str) -> List[Tuple[Pattern, str, str]]:
        """
        Get compiled rules relevant to a specific job role.
        
        Args:
            role: Job role name (e.g., "Data Analyst", "Machine Learning Engineer")
            
        Returns:
            List of compiled rules relevant to the role
        """
        role_lower = role.lower()
        
        # Mapping of role keywords to rule categories
        role_mapping = {
            'java': ['java_developer', 'databases', 'soft_skills'],
            'python': ['python_developer', 'databases', 'soft_skills'],
            'data analyst': ['data_analyst', 'databases', 'soft_skills'],
            'data scientist': ['data_scientist', 'python_developer', 'machine_learning', 'databases'],
            'machine learning': ['machine_learning', 'python_developer', 'data_scientist', 'cloud_platforms'],
            'ml engineer': ['machine_learning', 'python_developer', 'devops_engineer', 'cloud_platforms'],
            'data engineer': ['data_engineer', 'python_developer', 'databases', 'cloud_platforms'],
            'full stack': ['fullstack_developer', 'databases', 'devops_engineer'],
            'frontend': ['fullstack_developer', 'soft_skills'],
            'backend': ['java_developer', 'python_developer', 'databases'],
            'devops': ['devops_engineer', 'cloud_platforms'],
            'ui/ux': ['uiux_designer', 'soft_skills'],
            'ux': ['uiux_designer', 'soft_skills'],
            'designer': ['uiux_designer', 'soft_skills'],
            'tester': ['software_tester', 'soft_skills'],
            'qa': ['software_tester', 'soft_skills'],
            'business analyst': ['business_analyst', 'data_analyst', 'soft_skills'],
        }
        
        # Find matching categories
        matched_categories = set()
        for keyword, categories in role_mapping.items():
            if keyword in role_lower:
                matched_categories.update(categories)
        
        # If no specific match, return all rules
        if not matched_categories:
            return self.all_compiled_rules
        
        # Collect rules from matched categories
        relevant_rules = []
        seen_skills = set()
        
        for category in matched_categories:
            if category in self.compiled_rules:
                for rule in self.compiled_rules[category]:
                    if rule[1] not in seen_skills:  # rule[1] is skill name
                        relevant_rules.append(rule)
                        seen_skills.add(rule[1])
        
        return relevant_rules if relevant_rules else self.all_compiled_rules


# Convenience functions
def load_rules(rules_dir: str) -> RuleEngine:
    """Load rules from a directory and return a RuleEngine instance."""
    return RuleEngine(rules_dir)


if __name__ == "__main__":
    # Test
    engine = RuleEngine()
    print("Rule Engine initialized")
    print(engine.export_summary())
