"""
skill_extractor.py - Core Skill Extraction Logic

Handles:
- Applying rules to extract skills from text
- Processing single or multiple job descriptions
- Aggregating and deduplicating results
"""

import re
from typing import Dict, List, Set, Tuple, Optional, Union
from collections import defaultdict
from dataclasses import dataclass, field

from rule_engine import RuleEngine
from data_cleaner import DataCleaner


@dataclass
class ExtractionResult:
    """Container for skill extraction results from a single job description."""
    job_id: Union[int, str]
    role: str
    skills: List[str] = field(default_factory=list)
    skills_by_category: Dict[str, List[str]] = field(default_factory=dict)
    skill_count: int = 0
    original_description: str = ""
    cleaned_description: str = ""
    
    def to_dict(self) -> Dict:
        """Convert to dictionary format."""
        return {
            'job_id': self.job_id,
            'role': self.role,
            'skills': self.skills,
            'skills_by_category': self.skills_by_category,
            'skill_count': len(self.skills),
            'categories_found': list(self.skills_by_category.keys())
        }


@dataclass
class BatchExtractionResult:
    """Container for batch extraction results across multiple job descriptions."""
    results: List[ExtractionResult] = field(default_factory=list)
    all_skills: Set[str] = field(default_factory=set)
    skill_frequency: Dict[str, int] = field(default_factory=dict)
    category_frequency: Dict[str, int] = field(default_factory=dict)
    skill_by_role: Dict[str, List[str]] = field(default_factory=dict)
    jobs_processed: int = 0
    
    def to_dict(self) -> Dict:
        """Convert to dictionary format."""
        return {
            'jobs_processed': self.jobs_processed,
            'unique_skills_found': len(self.all_skills),
            'all_skills': sorted(list(self.all_skills)),
            'skill_frequency': dict(sorted(
                self.skill_frequency.items(),
                key=lambda x: x[1],
                reverse=True
            )),
            'category_frequency': dict(sorted(
                self.category_frequency.items(),
                key=lambda x: x[1],
                reverse=True
            )),
            'skills_by_role': {
                role: sorted(list(set(skills)))
                for role, skills in self.skill_by_role.items()
            },
            'individual_results': [r.to_dict() for r in self.results]
        }
    
    def get_top_skills(self, n: int = 10) -> List[Tuple[str, int]]:
        """Get top N most frequent skills."""
        sorted_skills = sorted(
            self.skill_frequency.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_skills[:n]
    
    def get_skills_for_role(self, role: str) -> List[str]:
        """Get skills found for a specific role."""
        return sorted(list(set(self.skill_by_role.get(role, []))))


class SkillExtractor:
    """
    Main class for extracting skills from job descriptions using rule-based NER.
    """
    
    def __init__(
        self,
        rules_dir: Optional[str] = None,
        rule_engine: Optional[RuleEngine] = None
    ):
        """
        Initialize the SkillExtractor.
        
        Args:
            rules_dir: Path to directory containing rule JSONL files
            rule_engine: Pre-configured RuleEngine instance
        """
        self.cleaner = DataCleaner()
        
        if rule_engine:
            self.rule_engine = rule_engine
        elif rules_dir:
            self.rule_engine = RuleEngine(rules_dir)
        else:
            self.rule_engine = RuleEngine()
    
    def extract_from_text(
        self,
        text: str,
        use_all_rules: bool = True,
        role: Optional[str] = None
    ) -> Tuple[List[str], Dict[str, List[str]]]:
        """
        Extract skills from a raw text string.
        
        Args:
            text: Text to extract skills from
            use_all_rules: Whether to use all rules or role-specific
            role: Job role for role-specific extraction
            
        Returns:
            Tuple of (skills_list, skills_by_category)
        """
        cleaned_text = self.cleaner.clean_text(text)
        
        skills_found: Set[str] = set()
        skills_by_category: Dict[str, Set[str]] = defaultdict(set)
        
        # Get rules based on context
        if use_all_rules or not role:
            rules = self.rule_engine.get_all_compiled_rules()
        else:
            rules = self.rule_engine.get_rules_for_role(role)
        
        # Apply rules
        for pattern, skill_name, category in rules:
            if pattern.search(cleaned_text):
                skills_found.add(skill_name)
                skills_by_category[category].add(skill_name)
        
        # Convert to sorted lists
        skills_list = sorted(list(skills_found))
        category_dict = {k: sorted(list(v)) for k, v in skills_by_category.items()}
        
        return skills_list, category_dict
    
    def extract_from_job(self, job: Dict) -> ExtractionResult:
        """
        Extract skills from a single job description dictionary.
        
        Args:
            job: Job dictionary with at least 'description' key
            
        Returns:
            ExtractionResult object
        """
        cleaned_job = self.cleaner.clean_job_description(job)
        description = cleaned_job.get('cleaned_description', cleaned_job.get('description', ''))
        role = cleaned_job.get('role', cleaned_job.get('title', 'Unknown'))
        
        skills, by_category = self.extract_from_text(description, role=role)
        
        return ExtractionResult(
            job_id=cleaned_job.get('id', 'unknown'),
            role=role,
            skills=skills,
            skills_by_category=by_category,
            skill_count=len(skills),
            original_description=cleaned_job.get('original_description', description),
            cleaned_description=description
        )
    
    def extract_from_jobs(self, jobs: List[Dict]) -> BatchExtractionResult:
        """
        Extract skills from multiple job descriptions.
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            BatchExtractionResult with aggregated results
        """
        batch_result = BatchExtractionResult()
        skill_counter: Dict[str, int] = defaultdict(int)
        category_counter: Dict[str, int] = defaultdict(int)
        
        for job in jobs:
            result = self.extract_from_job(job)
            batch_result.results.append(result)
            
            # Aggregate skills
            for skill in result.skills:
                batch_result.all_skills.add(skill)
                skill_counter[skill] += 1
            
            # Aggregate categories
            for category in result.skills_by_category.keys():
                category_counter[category] += 1
            
            # Track skills by role
            role = result.role
            if role not in batch_result.skill_by_role:
                batch_result.skill_by_role[role] = []
            batch_result.skill_by_role[role].extend(result.skills)
        
        batch_result.skill_frequency = dict(skill_counter)
        batch_result.category_frequency = dict(category_counter)
        batch_result.jobs_processed = len(jobs)
        
        return batch_result
    
    def extract(
        self,
        input_data: Union[str, Dict, List[Dict]]
    ) -> Union[ExtractionResult, BatchExtractionResult]:
        """
        Universal extraction method - handles any input format.
        
        Args:
            input_data: Can be:
                - str: File path OR raw text
                - Dict: Single job or JSON structure
                - List[Dict]: List of job dictionaries
                
        Returns:
            ExtractionResult for single job, BatchExtractionResult for multiple
        """
        cleaned_jobs = self.cleaner.process_input(input_data)
        
        if len(cleaned_jobs) == 1:
            return self.extract_from_job(cleaned_jobs[0])
        else:
            return self.extract_from_jobs(cleaned_jobs)
    
    def get_summary(self, result: Union[ExtractionResult, BatchExtractionResult]) -> str:
        """Generate a human-readable summary of extraction results."""
        lines = ["=" * 60, "SKILL EXTRACTION SUMMARY", "=" * 60, ""]
        
        if isinstance(result, ExtractionResult):
            lines.extend([
                f"Job ID: {result.job_id}",
                f"Role: {result.role}",
                f"Skills Found: {len(result.skills)}",
                "",
                "Skills by Category:",
                "-" * 40
            ])
            
            for category, skills in sorted(result.skills_by_category.items()):
                lines.append(f"\n  📁 {category.upper().replace('_', ' ')}:")
                for skill in skills:
                    lines.append(f"     • {skill}")
        
        else:  # BatchExtractionResult
            lines.extend([
                f"Jobs Processed: {result.jobs_processed}",
                f"Unique Skills Found: {len(result.all_skills)}",
                "",
                "Top 15 Skills by Frequency:",
                "-" * 40
            ])
            
            for skill, count in result.get_top_skills(15):
                bar = "█" * min(count, 20)
                lines.append(f"  {skill:<25} {bar} ({count})")
            
            lines.extend([
                "",
                "Skills by Role:",
                "-" * 40
            ])
            
            for role, skills in result.skill_by_role.items():
                unique_skills = sorted(list(set(skills)))
                lines.append(f"\n  📋 {role}:")
                lines.append(f"     {', '.join(unique_skills[:10])}")
                if len(unique_skills) > 10:
                    lines.append(f"     ... and {len(unique_skills) - 10} more")
        
        return "\n".join(lines)


# Convenience functions
def extract_skills(
    input_data: Union[str, Dict, List[Dict]],
    rules_dir: Optional[str] = None
) -> Union[ExtractionResult, BatchExtractionResult]:
    """Quick function to extract skills from any input."""
    extractor = SkillExtractor(rules_dir=rules_dir)
    return extractor.extract(input_data)


def extract_skills_simple(text: str, rules_dir: Optional[str] = None) -> List[str]:
    """Simplest extraction - returns just a list of skills."""
    extractor = SkillExtractor(rules_dir=rules_dir)
    skills, _ = extractor.extract_from_text(text)
    return skills


if __name__ == "__main__":
    print("Skill Extractor module loaded successfully!")
