import re
import spacy

nlp = spacy.load("en_core_web_sm")

EDUCATION_LEVELS = [
    "phd", "ph.d", "doctorate",
    "master", "m.s.", "mba",
    "bachelor", "b.s.", "b.a.",
    "associate",
    "bootcamp", "certificate",
]

# Soft Skills that don't count toward matching
GENERIC_SOFT_SKILLS = {
    "communication", "leadership", "teamwork", "problem solving",
    "critical thinking", "public speaking", "negotiation",
}

# Hard-skill profiles by job title fragment(Adzuna enrichment)
TITLE_SKILL_PROFILES = {
    "marketing manager": [
        "seo", "sem", "google analytics", "a/b testing", "content marketing",
        "email marketing", "hubspot", "salesforce", "brand management",
        "market research", "social media", "copywriting",
    ],
    "marketing": [
        "seo", "google analytics", "content marketing", "social media",
        "email marketing", "brand management", "market research",
    ],
    "software engineer": [
        "python", "javascript", "git", "rest api", "sql", "agile",
        "docker", "unit testing", "ci/cd", "node.js",
    ],
    "software developer": [
        "python", "javascript", "git", "rest api", "sql", "agile", "docker",
    ],
    "machine learning engineer": [
        "python", "pytorch", "tensorflow", "scikit-learn", "machine learning",
        "mlops", "model deployment", "feature engineering", "sql", "docker",
    ],
    "data scientist": [
        "python", "machine learning", "pandas", "numpy", "scikit-learn",
        "statistical analysis", "sql", "data visualization", "tableau",
    ],
    "data analyst": [
        "sql", "excel", "tableau", "power bi", "data visualization",
        "statistical analysis", "python", "google analytics",
    ],
    "financial analyst": [
        "financial modeling", "forecasting", "budgeting", "excel",
        "bloomberg", "gaap", "financial reporting", "risk management", "sql",
    ],
    "accountant": [
        "accounting", "gaap", "quickbooks", "excel", "financial reporting", "budgeting",
    ],
    "product manager": [
        "agile", "scrum", "project management", "sql", "a/b testing", "jira",
    ],
    "project manager": [
        "project management", "agile", "scrum", "jira", "budgeting", "risk management",
    ],
}

SKILL_BANK = {
    # Tech - Languages & Frameworks
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust", "swift", "kotlin",
    "react", "next.js", "vue", "angular", "svelte",
    "node.js", "fastapi", "django", "flask", "express", "spring boot",
    "graphql", "rest api", "grpc", "websocket",

    # Tech - Databases
    "sql", "postgresql", "mysql", "mongodb", "redis", "sqlite",
    "elasticsearch", "cassandra", "dynamodb", "firebase",

    # Tech - DevOps & Cloud
    "docker", "kubernetes", "aws", "azure", "google cloud", "gcp",
    "git", "github", "gitlab", "ci/cd", "github actions", "jenkins",
    "terraform", "ansible", "linux", "bash", "nginx",

    # Tech - Testing & Other
    "unit testing", "integration testing", "selenium", "jest", "pytest",
    "microservices", "system design", "debugging", "code review",

    # Data & Analytics
    "tableau", "power bi", "excel", "r", "matlab",
    "data analysis", "data visualization", "statistics",
    "spark", "hadoop", "kafka", "airflow",
    "looker", "databricks", "snowflake", "dbt",
    "etl", "data pipeline", "data warehouse", "data lake",
    "google analytics", "mixpanel", "amplitude",

    # AI & Machine Learning
    "machine learning", "deep learning", "artificial intelligence",
    "ai", "ml", "nlp", "computer vision", "neural network",
    "large language model", "llm", "generative ai", "prompt engineering",
    "mlops", "llmops", "model deployment", "feature engineering",
    "data science", "data engineering", "predictive modeling",
    "tensorflow", "pytorch", "keras", "scikit-learn",
    "xgboost", "pandas", "numpy", "spacy", "hugging face",
    "statistical analysis", "a/b testing", "reinforcement learning",

    # Finance
    "financial modeling", "budgeting", "forecasting", "accounting",
    "quickbooks", "bloomberg", "risk management", "valuation",
    "financial reporting", "gaap", "cfa", "cpa",
    "dcf analysis", "equity research", "pitch book", "capital markets",
    "investment banking", "mergers and acquisitions", "private equity",
    "hedge fund", "asset management", "portfolio management",
    "financial planning", "tax", "auditing", "compliance",
    "excel vba", "financial statements", "variance analysis",
    "fixed income", "derivatives", "trading",

    # Marketing
    "seo", "sem", "google analytics", "copywriting",
    "content marketing", "social media", "email marketing",
    "hubspot", "salesforce", "a/b testing",
    "brand management", "market research", "paid media",
    "google ads", "facebook ads", "instagram", "tiktok",
    "campaign management", "lead generation", "conversion rate optimization",
    "content strategy", "influencer marketing", "affiliate marketing",
    "marketing automation", "crm", "adobe analytics",

    # Sales
    "sales", "b2b sales", "b2c sales", "account management",
    "business development", "cold calling", "lead qualification",
    "pipeline management", "salesforce", "hubspot",
    "contract negotiation", "quota attainment", "revenue growth",
    "customer success", "upselling", "cross selling",

    # Product & Design
    "product management", "product roadmap", "user research",
    "wireframing", "prototyping", "figma", "sketch", "adobe xd",
    "ux design", "ui design", "user testing", "design thinking",
    "jira", "confluence", "notion", "asana", "trello",
    "stakeholder management", "requirements gathering",

    # HR & People
    "recruiting", "talent acquisition", "onboarding",
    "performance management", "employee relations",
    "hris", "workday", "bamboohr", "adp",
    "compensation analysis", "benefits administration",
    "diversity and inclusion", "training and development",
    "workforce planning", "succession planning",

    # Healthcare
    "epic", "ehr", "emr", "hipaa", "icd-10",
    "clinical documentation", "patient care", "medical coding",
    "cpt coding", "healthcare analytics", "clinical trials",
    "fda compliance", "nursing", "case management",
    "pharmacy", "radiology", "medical billing",

    # Legal
    "legal research", "contract drafting", "litigation",
    "westlaw", "lexisnexis", "legal writing",
    "compliance", "regulatory affairs", "intellectual property",
    "corporate law", "employment law", "mergers and acquisitions",

    # Project & Operations Management
    "project management", "agile", "scrum", "kanban", "waterfall",
    "pmp", "six sigma", "lean", "process improvement",
    "operations management", "vendor management", "budget management",
    "risk assessment", "change management",

    # Soft Skills
    "leadership", "communication", "teamwork",
    "problem solving", "critical thinking",
    "public speaking", "negotiation", "time management",
    "collaboration", "mentoring", "cross functional",

    # Transportation & Logistics
    "cdl", "class a", "class b", "dot compliance", "hazmat",
    "flatbed", "dry van", "reefer", "ltl", "ftl", "freight",
    "route planning", "dispatching", "load securement",
    "pre trip inspection", "hours of service",
    "transportation", "logistics", "supply chain",
    "forklift", "warehouse", "shipping", "receiving",
    "inventory management", "erp", "sap",

    # Education
    "curriculum development", "lesson planning", "classroom management",
    "student assessment", "differentiated instruction",
    "parent communication", "lms", "canvas", "blackboard",
    "special education", "iep", "pbis",
}

def _find_title_profile(job_title: str) -> list:
    """Return best matching skill profile for a job title, or []."""
    title_lower = job_title.lower().strip()
    best_key, best_skills = "", []
    for profile_key, skills in TITLE_SKILL_PROFILES.items():
        if profile_key in title_lower and len(profile_key) > len(best_key):
            best_key, best_skills = profile_key, skills
    return best_skills


def _is_thin_description(text: str, extracted_skills: list) -> bool:
    """True when description is too vague to score reliably."""
    word_count = len(text.split())
    non_generic = [s for s in extracted_skills if s not in GENERIC_SOFT_SKILLS]
    return word_count < 80 or len(non_generic) < 3


def enrich_job_description(job_title: str, raw_text: str, extracted_skills: list) -> tuple:
    """
    If description is thin, inject role-specific hard skills
    so downstream scoring has real keywords to work with.
    Returns (enriched_text, enrichment_was_applied).
    """
    if not _is_thin_description(raw_text, extracted_skills):
        return raw_text, False

    profile_skills = _find_title_profile(job_title)
    if not profile_skills:
        return raw_text, False

    skills_str = ", ".join(profile_skills)
    enriched = raw_text + f"\n[Role context: {skills_str}]"
    return enriched, True

def extract_skills(text):
    text_lower = text.lower()
    found = []
    for skill in SKILL_BANK:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(found)

def extract_experience_years(text):
    patterns = [
        r"(\d+)\+?\s*years?\s+of\s+experience",
        r"(\d+)\+?\s*years?\s+experience",
        r"(\d+)\+?\s*yrs?\s+experience",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return float(match.group(1))
    
    # Fallback: sum date ranges
    date_ranges = re.findall(
        r"(20\d\d|19\d\d)[^\d]+(20\d\d|present|current)",
        text,
        re.IGNORECASE
    )

    years_per_range = []
    for start, end in date_ranges:
        s = int(start)
        e = 2026 if end.lower() in ("present", "current") else int(end)
        duration = max(0, e - s)
        # Count same year ranges as 0.5 (a few months)
        if duration == 0:
            duration = 0.5
        if duration <= 20:
            years_per_range.append(duration)
    
    return round(max(years_per_range), 1) if years_per_range else 0.0


def extract_education(text):
    text_lower = text.lower()
    for level in EDUCATION_LEVELS:
        if level in text_lower:
            return level
    return "not specified"

def parse_resume(text):
    skills = extract_skills(text)
    years = extract_experience_years(text)
    education = extract_education(text)
    
    return {
        "skills": skills,
        "experience_years": years,
        "education": education,
        "raw_text": text
    }

def parse_job_description(text, job_title: str = None):
    # Initial skill extraction on raw text
    raw_skills = extract_skills(text)

    # Infer title from first line if not supplied
    first_line = [l.strip() for l in text.split("\n") if l.strip()]
    title = job_title or (first_line[0] if first_line else "Unknown")

    # Enrich thin descriptions before final extraction
    '''Note: Limitation created to compendate for Adunza API supplying short/cut off job postings'''
    enriched_text, enrichment_applied = enrich_job_description(title, text, raw_skills)
    is_thin = _is_thin_description(text, raw_skills)

    # Re-extract skills from enriched text
    skills = extract_skills(enriched_text)

    min_experience = extract_experience_years(text)
    education = extract_education(text)

    # Split into required vs preferred
    required, preferred = [], []
    text_lower = enriched_text.lower()

    preferred_idx = -1
    for marker in ["preferred:", "nice to have:", "bonus:"]:
        idx = text_lower.find(marker)
        if idx != -1:
            preferred_idx = idx
            break

    for skill in skills:
        skill_idx = text_lower.find(skill)
        if preferred_idx != -1 and skill_idx > preferred_idx:
            preferred.append(skill)
        else:
            required.append(skill)

    return {
        "title": title,
        "required_skills": required,
        "preferred_skills": preferred,
        "min_experience": min_experience,
        "education_required": education,
        "raw_text": enriched_text,
        "original_raw_text": text,
        "is_thin": is_thin,
        "enrichment_applied": enrichment_applied,
    }