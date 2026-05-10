from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from agents.parser_agent import GENERIC_SOFT_SKILLS

def compute_cosine_similarity(resume_text, job_text):
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1,2))
    tfidf_matrix = vectorizer.fit_transform([resume_text, job_text])
    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return round(float(score), 4)

def compute_skill_match(resume_skills, required_skills, preferred_skills):
    resume_set = set(s.lower() for s in resume_skills)
    required_set = set(s.lower() for s in required_skills)
    preferred_set = set(s.lower() for s in preferred_skills)

    missing_required = sorted(required_set - resume_set)
    missing_preferred = sorted(preferred_set - resume_set)

    if required_set:
        required_score = len(required_set - set(missing_required)) / len(required_set)
    else:
        required_score = 1.0

    if preferred_set:
        preferred_score = len(preferred_set - set(missing_preferred)) / len(preferred_set)
    else:
        preferred_score = 1.0

    final_score = (required_score * 0.8) + (preferred_score * 0.2)
    return round(final_score * 100, 1), missing_required, missing_preferred

def compute_experience_gap(resume_years, required_years):
    if required_years == 0:
        return 0.0
    return round(resume_years - required_years, 1)

def _generic_skill_penalty(required_skills: list) -> float:
    """
    Penalize scores when required skills are mostly generic soft skills.
    Scale: >60% generic applies a penalty down to 0.55x at 100% generic.
    """
    if not required_skills:
        return 1.0
    generic_count = sum(1 for s in required_skills if s in GENERIC_SOFT_SKILLS)
    generic_ratio = generic_count / len(required_skills)
    if generic_ratio <= 0.6:
        return 1.0
    return round(1.0 - (0.75 * (generic_ratio - 0.6) / 0.4) * (1.0 - 0.55), 4)

def analyze_alignment(parsed_resume, parsed_job):
    cosine = compute_cosine_similarity(
        parsed_resume["raw_text"],
        parsed_job["raw_text"],
    )

    skill_score, missing_req, missing_pref = compute_skill_match(
        parsed_resume["skills"],
        parsed_job["required_skills"],
        parsed_job["preferred_skills"],
    )

    exp_gap = compute_experience_gap(
        parsed_resume["experience_years"],
        parsed_job["min_experience"],
    )

    # Blend cosine into final score — cosine was computed but never used before
    cosine_pct = round(cosine * 100, 1)
    blended_score = round(0.6 * skill_score + 0.4 * cosine_pct, 1)

    # Apply generic skill penalty if required skills are mostly soft skills
    penalty = _generic_skill_penalty(parsed_job["required_skills"])
    final_score = round(blended_score * penalty, 1)

    return {
        "skill_match_score": final_score,
        "skill_match_raw": skill_score,
        "cosine_similarity": cosine,
        "cosine_pct": cosine_pct,
        "generic_penalty": penalty,
        "experience_gap": exp_gap,
        "missing_required_skills": missing_req,
        "missing_preferred_skills": missing_pref,
    }