# JD Skill Extractor - Rule-Based NER Pipeline

A comprehensive Python pipeline for extracting skills and technologies from job descriptions using configurable rule-based Named Entity Recognition (NER) with **segregated rule files by job role/category**.

## 📁 Project Structure

```
jd_extractor/
├── config/
│   └── rules/                    # Segregated rule files by category
│       ├── java_developer.jsonl      # Java ecosystem skills
│       ├── python_developer.jsonl    # Python ecosystem skills
│       ├── data_scientist.jsonl      # Data science skills
│       ├── machine_learning.jsonl    # ML/AI skills
│       ├── data_engineer.jsonl       # Data engineering skills
│       ├── data_analyst.jsonl        # Data analysis skills
│       ├── fullstack_developer.jsonl # Full stack web skills
│       ├── devops_engineer.jsonl     # DevOps/Cloud skills
│       ├── uiux_designer.jsonl       # UI/UX design skills
│       ├── software_tester.jsonl     # Testing/QA skills
│       ├── business_analyst.jsonl    # Business analysis skills
│       ├── cloud_platforms.jsonl     # AWS/Azure/GCP skills
│       ├── databases.jsonl           # Database technologies
│       └── soft_skills.jsonl         # Soft skills & methodologies
├── data/
│   └── job_descriptions.json     # Sample job descriptions
├── src/
│   ├── __init__.py
│   ├── data_cleaner.py           # Text preprocessing
│   ├── rule_engine.py            # Rule management (multi-file)
│   ├── skill_extractor.py        # Core extraction logic
│   ├── analytics.py              # Stats, graphs, tables
│   └── pipeline.py               # Main orchestration
├── output/                       # Generated charts & reports
├── demo.py                       # Demonstration script
└── README.md
```

## 🚀 Quick Start

### Basic Usage

```python
from src.pipeline import SkillExtractionPipeline

# Initialize with segregated rule files
pipeline = SkillExtractionPipeline('config/rules')

# Process single job description
result = pipeline.process_single(
    "Looking for Python developer with AWS, Docker experience",
    role="Python Developer"
)
print(result.skills)  # ['AWS', 'Docker', 'Python']

# Process multiple jobs from JSON file
batch_result = pipeline.process_file('data/job_descriptions.json')
print(f"Found {len(batch_result.all_skills)} unique skills")
```

### Run the Demo

```bash
python demo.py
```

## 📋 Segregated Rule Files (14 Categories, 529+ Rules)

| Rule File | Description | Example Skills |
|-----------|-------------|----------------|
| java_developer.jsonl | Java ecosystem | Spring Boot, Maven, JUnit, Hibernate |
| python_developer.jsonl | Python ecosystem | Django, FastAPI, Pandas, Pytest |
| data_scientist.jsonl | Data science | Statistics, R, Tableau, A/B Testing |
| machine_learning.jsonl | ML/AI | TensorFlow, PyTorch, NLP, MLOps |
| data_engineer.jsonl | Data engineering | Spark, Kafka, Airflow, dbt |
| data_analyst.jsonl | Data analysis | SQL, Power BI, Excel, Tableau |
| fullstack_developer.jsonl | Full stack web | React, Node.js, MongoDB, GraphQL |
| devops_engineer.jsonl | DevOps/Cloud | Docker, Kubernetes, Terraform, Jenkins |
| uiux_designer.jsonl | UI/UX design | Figma, Adobe XD, Wireframing |
| software_tester.jsonl | Testing/QA | Selenium, Cypress, JUnit, TestNG |
| business_analyst.jsonl | Business analysis | Requirements, Agile, JIRA |
| cloud_platforms.jsonl | Cloud services | AWS, Azure, GCP services |
| databases.jsonl | Databases | MySQL, PostgreSQL, MongoDB, Redis |
| soft_skills.jsonl | Soft skills | Communication, Leadership, Agile |

## ➕ Adding New Rules

### Method 1: Edit JSONL files directly

```json
{"pattern": "\\bStreamlit\\b", "skill": "Streamlit", "case_sensitive": false}
```

### Method 2: Add programmatically

```python
pipeline.add_rule(
    category='python_developer',
    pattern=r'\bStreamlit\b',
    skill='Streamlit'
)
```

## 📊 Analytics Output

- **skill_frequency.png** - Bar chart of most common skills
- **category_distribution.png** - Skills by category
- **skills_by_role.png** - Skill count per job role
- **analytics_table.txt** - Formatted summary table
- **analytics_report.txt** - Full text report
- **analytics_data.json** - JSON export

## 📜 License

MIT License
