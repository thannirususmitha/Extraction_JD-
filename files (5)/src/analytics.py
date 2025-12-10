"""
analytics.py - Analytics and Visualization Module

Handles:
- Generating statistics from extraction results
- Creating visualizations (bar charts, tables)
- Exporting analytics reports
"""

import json
from typing import Dict, List, Optional, Union, Tuple
from collections import defaultdict
from pathlib import Path

# Check for matplotlib availability
try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: matplotlib not available. Install with: pip install matplotlib")

from skill_extractor import ExtractionResult, BatchExtractionResult


class SkillAnalytics:
    """Analytics engine for skill extraction results."""
    
    def __init__(self, result: Union[ExtractionResult, BatchExtractionResult, None] = None):
        """
        Initialize analytics with optional result data.
        
        Args:
            result: Extraction result to analyze
        """
        self.result = result
        self.stats: Dict = {}
        
        if result:
            self.compute_stats()
    
    def set_result(self, result: Union[ExtractionResult, BatchExtractionResult]) -> None:
        """Set or update the result to analyze."""
        self.result = result
        self.compute_stats()
    
    def compute_stats(self) -> Dict:
        """Compute comprehensive statistics from the result."""
        if not self.result:
            return {}
        
        if isinstance(self.result, ExtractionResult):
            self.stats = self._compute_single_stats(self.result)
        else:
            self.stats = self._compute_batch_stats(self.result)
        
        return self.stats
    
    def _compute_single_stats(self, result: ExtractionResult) -> Dict:
        """Compute stats for a single job extraction."""
        return {
            'type': 'single',
            'job_id': result.job_id,
            'role': result.role,
            'total_skills': len(result.skills),
            'skills': result.skills,
            'category_breakdown': {
                cat: len(skills) for cat, skills in result.skills_by_category.items()
            },
            'skills_by_category': result.skills_by_category
        }
    
    def _compute_batch_stats(self, result: BatchExtractionResult) -> Dict:
        """Compute stats for batch extraction."""
        role_skills: Dict[str, List[str]] = defaultdict(list)
        for r in result.results:
            role_skills[r.role].extend(r.skills)
        
        avg_skills = (
            sum(len(r.skills) for r in result.results) / len(result.results)
            if result.results else 0
        )
        
        sorted_by_skills = sorted(result.results, key=lambda x: len(x.skills), reverse=True)
        
        return {
            'type': 'batch',
            'jobs_processed': result.jobs_processed,
            'unique_skills': len(result.all_skills),
            'total_skill_mentions': sum(result.skill_frequency.values()),
            'average_skills_per_job': round(avg_skills, 2),
            'skill_frequency': result.skill_frequency,
            'category_frequency': result.category_frequency,
            'top_10_skills': dict(sorted(
                result.skill_frequency.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]),
            'role_skill_counts': {
                role: len(set(skills)) for role, skills in role_skills.items()
            },
            'skills_by_role': {
                role: sorted(list(set(skills))) for role, skills in role_skills.items()
            },
            'most_skill_heavy_job': {
                'role': sorted_by_skills[0].role if sorted_by_skills else None,
                'skill_count': len(sorted_by_skills[0].skills) if sorted_by_skills else 0
            }
        }
    
    def get_skill_frequency_data(self) -> Tuple[List[str], List[int]]:
        """Get skill frequency data for plotting."""
        if not self.result:
            return [], []
        
        if isinstance(self.result, ExtractionResult):
            return self.result.skills, [1] * len(self.result.skills)
        else:
            freq = self.result.skill_frequency
            sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)
            return [x[0] for x in sorted_items], [x[1] for x in sorted_items]
    
    def get_category_frequency_data(self) -> Tuple[List[str], List[int]]:
        """Get category frequency data for plotting."""
        if not self.result:
            return [], []
        
        if isinstance(self.result, ExtractionResult):
            cats = self.result.skills_by_category
            return list(cats.keys()), [len(v) for v in cats.values()]
        else:
            freq = self.result.category_frequency
            sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)
            return [x[0] for x in sorted_items], [x[1] for x in sorted_items]
    
    def plot_skill_frequency(
        self,
        top_n: int = 15,
        figsize: Tuple[int, int] = (12, 8),
        title: str = "Skill Frequency Distribution",
        color: str = "#4C72B0",
        save_path: Optional[str] = None,
        show: bool = True
    ) -> Optional[str]:
        """Create a horizontal bar chart of skill frequencies."""
        if not MATPLOTLIB_AVAILABLE:
            print("Error: matplotlib is required for plotting")
            return None
        
        skills, frequencies = self.get_skill_frequency_data()
        
        if not skills:
            print("No data to plot")
            return None
        
        # Limit to top N
        skills = skills[:top_n]
        frequencies = frequencies[:top_n]
        
        # Reverse for horizontal bar chart
        skills = skills[::-1]
        frequencies = frequencies[::-1]
        
        fig, ax = plt.subplots(figsize=figsize)
        bars = ax.barh(skills, frequencies, color=color, edgecolor='white', linewidth=0.5)
        
        # Add value labels
        for bar, freq in zip(bars, frequencies):
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2,
                   f'{freq}', ha='left', va='center', fontsize=10, fontweight='bold')
        
        ax.set_xlabel('Frequency (Number of Job Descriptions)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Skills', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.xaxis.grid(True, linestyle='--', alpha=0.7)
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
            print(f"Chart saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
        
        return save_path
    
    def plot_category_distribution(
        self,
        figsize: Tuple[int, int] = (12, 6),
        title: str = "Skills by Category",
        save_path: Optional[str] = None,
        show: bool = True
    ) -> Optional[str]:
        """Create a bar chart of category distribution."""
        if not MATPLOTLIB_AVAILABLE:
            print("Error: matplotlib is required for plotting")
            return None
        
        categories, frequencies = self.get_category_frequency_data()
        
        if not categories:
            print("No data to plot")
            return None
        
        # Format category names
        formatted_cats = [cat.replace('_', ' ').title() for cat in categories]
        
        colors = plt.cm.Set3(range(len(categories)))
        
        fig, ax = plt.subplots(figsize=figsize)
        x_pos = range(len(formatted_cats))
        bars = ax.bar(x_pos, frequencies, color=colors, edgecolor='white', linewidth=0.5)
        
        # Add value labels
        for bar, freq in zip(bars, frequencies):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, height + 0.1,
                   f'{freq}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_xlabel('Category', fontsize=12, fontweight='bold')
        ax.set_ylabel('Count', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(formatted_cats, rotation=45, ha='right')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.yaxis.grid(True, linestyle='--', alpha=0.7)
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
            print(f"Chart saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
        
        return save_path
    
    def plot_skills_by_role(
        self,
        figsize: Tuple[int, int] = (14, 8),
        title: str = "Skills Count by Job Role",
        color: str = "#55A868",
        save_path: Optional[str] = None,
        show: bool = True
    ) -> Optional[str]:
        """Create a bar chart comparing skill counts across job roles."""
        if not MATPLOTLIB_AVAILABLE:
            print("Error: matplotlib is required for plotting")
            return None
        
        if not isinstance(self.result, BatchExtractionResult):
            print("This chart requires batch extraction results")
            return None
        
        roles = [r.role for r in self.result.results]
        skill_counts = [len(r.skills) for r in self.result.results]
        
        fig, ax = plt.subplots(figsize=figsize)
        x_pos = range(len(roles))
        bars = ax.bar(x_pos, skill_counts, color=color, edgecolor='white', linewidth=0.5)
        
        for bar, count in zip(bars, skill_counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, height + 0.2,
                   f'{count}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_xlabel('Job Role', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Skills', fontsize=12, fontweight='bold')
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(roles, rotation=45, ha='right')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.yaxis.grid(True, linestyle='--', alpha=0.7)
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
            print(f"Chart saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
        
        return save_path
    
    def generate_table(self) -> str:
        """Generate a formatted table of results."""
        if not self.stats:
            self.compute_stats()
        
        lines = []
        
        if self.stats.get('type') == 'single':
            lines.extend([
                "┌" + "─" * 58 + "┐",
                "│" + " SINGLE JOB EXTRACTION RESULTS ".center(58) + "│",
                "├" + "─" * 58 + "┤",
                f"│ Job ID: {str(self.stats['job_id']):<48} │",
                f"│ Role: {self.stats['role']:<50} │",
                f"│ Total Skills: {self.stats['total_skills']:<43} │",
                "├" + "─" * 58 + "┤",
                "│" + " SKILLS BY CATEGORY ".center(58) + "│",
                "├" + "─" * 30 + "┬" + "─" * 27 + "┤",
                "│" + " Category".ljust(30) + "│" + " Skills".ljust(27) + "│",
                "├" + "─" * 30 + "┼" + "─" * 27 + "┤",
            ])
            
            for cat, skills in self.stats['skills_by_category'].items():
                cat_name = cat.replace('_', ' ').title()[:28]
                skills_str = ', '.join(skills)[:25]
                lines.append(f"│ {cat_name:<28} │ {skills_str:<25} │")
            
            lines.append("└" + "─" * 30 + "┴" + "─" * 27 + "┘")
        
        else:  # batch
            lines.extend([
                "┌" + "─" * 68 + "┐",
                "│" + " BATCH EXTRACTION RESULTS ".center(68) + "│",
                "├" + "─" * 68 + "┤",
                f"│ Jobs Processed: {self.stats['jobs_processed']:<50} │",
                f"│ Unique Skills Found: {self.stats['unique_skills']:<45} │",
                f"│ Total Skill Mentions: {self.stats['total_skill_mentions']:<44} │",
                f"│ Average Skills per Job: {self.stats['average_skills_per_job']:<42} │",
                "├" + "─" * 68 + "┤",
                "│" + " TOP 10 SKILLS ".center(68) + "│",
                "├" + "─" * 35 + "┬" + "─" * 32 + "┤",
                "│" + " Skill".ljust(35) + "│" + " Frequency".ljust(32) + "│",
                "├" + "─" * 35 + "┼" + "─" * 32 + "┤",
            ])
            
            for skill, freq in list(self.stats['top_10_skills'].items())[:10]:
                bar = "█" * min(freq * 3, 20)
                lines.append(f"│ {skill:<33} │ {bar} ({freq})".ljust(68) + " │")
            
            lines.extend([
                "├" + "─" * 35 + "┴" + "─" * 32 + "┤",
                "│" + " SKILLS BY ROLE ".center(68) + "│",
                "├" + "─" * 25 + "┬" + "─" * 42 + "┤",
                "│" + " Role".ljust(25) + "│" + " Skills".ljust(42) + "│",
                "├" + "─" * 25 + "┼" + "─" * 42 + "┤",
            ])
            
            for role, skills in self.stats.get('skills_by_role', {}).items():
                role_str = role[:23]
                skills_str = ', '.join(skills[:5])[:40]
                lines.append(f"│ {role_str:<23} │ {skills_str:<40} │")
            
            lines.append("└" + "─" * 25 + "┴" + "─" * 42 + "┘")
        
        return "\n".join(lines)
    
    def generate_report(self) -> str:
        """Generate a comprehensive text report."""
        if not self.stats:
            self.compute_stats()
        
        lines = [
            "=" * 70,
            "SKILL EXTRACTION ANALYTICS REPORT",
            "=" * 70,
            ""
        ]
        
        if self.stats.get('type') == 'single':
            lines.extend([
                f"Job ID: {self.stats['job_id']}",
                f"Role: {self.stats['role']}",
                f"Total Skills Found: {self.stats['total_skills']}",
                "",
                "Skills by Category:",
                "-" * 40
            ])
            
            for cat, skills in self.stats.get('skills_by_category', {}).items():
                lines.append(f"\n{cat.upper().replace('_', ' ')}:")
                for skill in skills:
                    lines.append(f"  • {skill}")
        
        else:
            lines.extend([
                f"Jobs Processed: {self.stats['jobs_processed']}",
                f"Unique Skills Found: {self.stats['unique_skills']}",
                f"Total Skill Mentions: {self.stats['total_skill_mentions']}",
                f"Average Skills per Job: {self.stats['average_skills_per_job']}",
                "",
                "Top 10 Skills:",
                "-" * 40
            ])
            
            for skill, count in self.stats.get('top_10_skills', {}).items():
                bar = "█" * min(count * 3, 25)
                lines.append(f"  {skill:<25} {bar} ({count})")
            
            lines.extend([
                "",
                "Skills by Role:",
                "-" * 40
            ])
            
            for role, skills in self.stats.get('skills_by_role', {}).items():
                lines.append(f"\n{role}:")
                lines.append(f"  {', '.join(skills)}")
        
        return "\n".join(lines)
    
    def export_to_json(self, output_path: str) -> None:
        """Export analytics to JSON file."""
        if not self.stats:
            self.compute_stats()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, ensure_ascii=False)
        
        print(f"Analytics exported to: {output_path}")


def create_analytics_dashboard(
    result: Union[ExtractionResult, BatchExtractionResult],
    output_dir: str = ".",
    show_plots: bool = True
) -> Dict[str, str]:
    """Create a complete analytics dashboard with multiple charts."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    analytics = SkillAnalytics(result)
    outputs = {}
    
    # Skill frequency chart
    skill_chart = analytics.plot_skill_frequency(
        save_path=str(output_path / "skill_frequency.png"),
        show=show_plots
    )
    if skill_chart:
        outputs['skill_frequency'] = skill_chart
    
    # Category distribution chart
    cat_chart = analytics.plot_category_distribution(
        save_path=str(output_path / "category_distribution.png"),
        show=show_plots
    )
    if cat_chart:
        outputs['category_distribution'] = cat_chart
    
    # Skills by role chart (batch only)
    if isinstance(result, BatchExtractionResult):
        role_chart = analytics.plot_skills_by_role(
            save_path=str(output_path / "skills_by_role.png"),
            show=show_plots
        )
        if role_chart:
            outputs['skills_by_role'] = role_chart
    
    # Export reports
    report_path = output_path / "analytics_report.txt"
    with open(report_path, 'w',encoding = 'utf-8') as f:
        f.write(analytics.generate_report())
    outputs['report'] = str(report_path)
    
    table_path = output_path / "analytics_table.txt"
    with open(table_path, 'w', encoding = 'utf-8') as f:
        f.write(analytics.generate_table())
    outputs['table'] = str(table_path)
    
    # Export JSON
    json_path = output_path / "analytics_data.json"
    analytics.export_to_json(str(json_path))
    outputs['json_data'] = str(json_path)
    
    return outputs


if __name__ == "__main__":
    print("Analytics module loaded successfully!")
    print(f"Matplotlib available: {MATPLOTLIB_AVAILABLE}")
