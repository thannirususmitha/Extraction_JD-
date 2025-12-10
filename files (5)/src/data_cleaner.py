"""
data_cleaner.py - Data Cleaning and Preprocessing Module

Handles:
- Loading job descriptions from JSON files
- Cleaning and normalizing text
- Preparing data for skill extraction
"""

import json
import re
from typing import Dict, List, Union, Optional
from pathlib import Path


class DataCleaner:
    """Handles cleaning and preprocessing of job description data."""
    
    def __init__(self):
        """Initialize the DataCleaner with default settings."""
        # Patterns to preserve during cleaning
        self.preserve_patterns = {
            'node.js': '{{NODEJS}}',
            'Node.js': '{{NODEJS}}',
            'vue.js': '{{VUEJS}}',
            'Vue.js': '{{VUEJS}}',
            'express.js': '{{EXPRESSJS}}',
            'Express.js': '{{EXPRESSJS}}',
            'next.js': '{{NEXTJS}}',
            'Next.js': '{{NEXTJS}}',
            '.NET': '{{DOTNET}}',
            'C++': '{{CPLUSPLUS}}',
            'C#': '{{CSHARP}}',
            'CI/CD': '{{CICD}}',
            'UI/UX': '{{UIUX}}',
            'A/B': '{{ABTESTING}}',
        }
        
        # Reverse mapping for restoration
        self.restore_patterns = {v: k for k, v in self.preserve_patterns.items()}
    
    def load_from_json(self, file_path: str) -> Dict:
        """
        Load job descriptions from a JSON file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Dictionary containing job descriptions
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize a single text string.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text string
        """
        if not text:
            return ""
        
        text = str(text)
        
        # Preserve technical patterns
        for pattern, placeholder in self.preserve_patterns.items():
            text = text.replace(pattern, placeholder)
        
        # Clean operations
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'[^\w\s\.\+\#\-\/\{\}]', ' ', text)  # Keep essential chars
        text = text.strip()
        
        # Restore preserved patterns
        for placeholder, pattern in self.restore_patterns.items():
            text = text.replace(placeholder, pattern)
        
        return text
    
    def clean_job_description(self, job: Dict) -> Dict:
        """
        Clean a single job description dictionary.
        
        Args:
            job: Dictionary with job data
            
        Returns:
            Dictionary with cleaned description
        """
        cleaned_job = job.copy()
        
        if 'description' in cleaned_job:
            cleaned_job['original_description'] = cleaned_job['description']
            cleaned_job['cleaned_description'] = self.clean_text(cleaned_job['description'])
        
        if 'role' in cleaned_job:
            cleaned_job['role'] = self.clean_text(cleaned_job['role'])
        
        if 'title' in cleaned_job:
            cleaned_job['title'] = self.clean_text(cleaned_job['title'])
        
        return cleaned_job
    
    def clean_job_descriptions(self, jobs: List[Dict]) -> List[Dict]:
        """
        Clean multiple job descriptions.
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            List of cleaned job dictionaries
        """
        return [self.clean_job_description(job) for job in jobs]
    
    def process_input(self, input_data: Union[str, Dict, List[Dict]]) -> List[Dict]:
        """
        Universal input processor - handles various input formats.
        
        Args:
            input_data: Can be:
                - str: Path to JSON file OR raw job description text
                - Dict: Single job description or full JSON structure
                - List[Dict]: List of job descriptions
                
        Returns:
            List of cleaned job dictionaries
        """
        # If string, check if it's a file path or raw text
        if isinstance(input_data, str):
            if Path(input_data).exists():
                data = self.load_from_json(input_data)
                return self._extract_and_clean(data)
            else:
                # Raw text - treat as single job description
                return [self.clean_job_description({
                    'id': 1,
                    'role': 'Unknown',
                    'description': input_data
                })]
        
        # If dict, check structure
        elif isinstance(input_data, dict):
            return self._extract_and_clean(input_data)
        
        # If list, assume list of job dicts
        elif isinstance(input_data, list):
            return self.clean_job_descriptions(input_data)
        
        else:
            raise ValueError(f"Unsupported input type: {type(input_data)}")
    
    def _extract_and_clean(self, data: Dict) -> List[Dict]:
        """Extract job descriptions from various JSON structures and clean them."""
        container_keys = ['job_descriptions', 'jobs', 'data', 'results']
        
        for key in container_keys:
            if key in data and isinstance(data[key], list):
                return self.clean_job_descriptions(data[key])
        
        # If it has 'description' key, it's a single job
        if 'description' in data:
            return [self.clean_job_description(data)]
        
        raise ValueError("Could not extract job descriptions from input data")
    
    def get_summary(self, jobs: List[Dict]) -> Dict:
        """
        Get summary statistics of cleaned job descriptions.
        
        Args:
            jobs: List of cleaned job dictionaries
            
        Returns:
            Summary dictionary
        """
        roles = [job.get('role', 'Unknown') for job in jobs]
        unique_roles = list(set(roles))
        
        return {
            'total_jobs': len(jobs),
            'unique_roles': len(unique_roles),
            'roles': unique_roles,
            'role_counts': {role: roles.count(role) for role in unique_roles}
        }


# Convenience functions
def load_and_clean(source: Union[str, Dict, List]) -> List[Dict]:
    """Load and clean job descriptions from any source."""
    cleaner = DataCleaner()
    return cleaner.process_input(source)


def clean_single_description(description: str) -> str:
    """Clean a single description string."""
    cleaner = DataCleaner()
    return cleaner.clean_text(description)


if __name__ == "__main__":
    # Test
    sample = {
        "id": 1,
        "role": "Python Developer",
        "description": "We need a   Python developer with    Django, Flask, AWS experience."
    }
    
    cleaner = DataCleaner()
    cleaned = cleaner.clean_job_description(sample)
    print("Original:", sample['description'])
    print("Cleaned:", cleaned['cleaned_description'])
