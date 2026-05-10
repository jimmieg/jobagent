THRESHOLDS = {
    "apply": 85.0,
    "revise": 60.0,
    "acquire": 30.0,
}

def recommend_strategy(alignment, parsed_job):
    score = alignment["skill_match_score"]
    gap = alignment["experience_gap"]
    missing_req = alignment["missing_required_skills"]
    missing_pref = alignment["missing_preferred_skills"]

    is_thin = parsed_job.get("is_thin", False)
    enrichment_applied = parsed_job.get("enrichment_applied", False)

    # Primary decision based on skill score
    if score >= THRESHOLDS["apply"]:
        if gap >= -1.5:
            recommendation = "Apply Immediately"
        else:
            recommendation = "Revise Resume"
    elif score >= THRESHOLDS["revise"]:
        recommendation = "Revise Resume"
    elif score >= THRESHOLDS["acquire"]:
        recommendation = "Acquire Skills"
    else:
        recommendation = "Skip Application"

    # Trust strong skill matches over weak cosine from thin descriptions
    skill_match_raw = alignment.get("skill_match_raw", 0)
    if (skill_match_raw >= 95 and
        recommendation == "Revise Resume" and
        parsed_job.get("enrichment_applied", False)):
        recommendation = "Apply Immediately"

    # Safety cap
    confidence_warning = None
    if is_thin and not enrichment_applied and recommendation == "Apply Immediately":
        recommendation = "Revise Resume"
        confidence_warning = (
            "Limited job description available — this score may not fully "
            "reflect the role's requirements. Review the full listing on "
            "the employer's site before applying."
        )

    explanation = build_explanation(
        recommendation, score, gap, missing_req, missing_pref, parsed_job
    )
    action_items = build_action_items(recommendation, missing_req, missing_pref)

    return {
        "recommendation": recommendation,
        "score": score,
        "explanation": explanation,
        "action_items": action_items,
        "confidence_warning": confidence_warning,
        "debug": {
            "skill_match_raw": alignment.get("skill_match_raw"),
            "cosine_pct": alignment.get("cosine_pct"),
            "generic_penalty": alignment.get("generic_penalty"),
            "is_thin": is_thin,
            "enrichment_applied": enrichment_applied,
        },
    }

def build_explanation(recommendation, score, gap, missing_req, missing_pref, parsed_job):
    skill_pct = int(score)
    job_title = parsed_job["title"]
    
    if recommendation == "Apply Immediately":
        explanation = (
            f"You are a strong match for {job_title} with a {skill_pct}% skill alignment. "
            f"Your profile closely meets the job requirements. Apply with confidence."
        )
    
    elif recommendation == "Revise Resume":
        missing = ", ".join(missing_req[:3]) if missing_req else "no critical gaps detected"
        explanation = (
            f"You have a solid foundation for {job_title} with a {skill_pct}% skill match. "
            f"However your resume could better highlight your experience. "
            f"Key gaps to address: {missing}."
        )
    
    elif recommendation == "Acquire Skills":
        missing = ", ".join(missing_req[:3]) if missing_req else "several required skills"
        explanation = (
            f"You currently match {skill_pct}% of the requirements for {job_title}. "
            f"There are specific skill gaps to address before applying: {missing}. "
            f"Closing these gaps will significantly improve your chances."
        )
    
    else:  # Skip Application
        explanation = (
            f"With a {skill_pct}% match, there is a significant mismatch between "
            f"your current profile and {job_title}. "
            f"Your time is better spent on roles that closer match your skills "
            f"or building the required experience first."
        )
    
    if gap < -1.5:
        explanation += f" Note: you are {abs(gap)} years short of the experience requirement."
    elif gap >= 0:
        explanation += f" You meet the experience requirement."
    
    return explanation

def build_action_items(recommendation, missing_req, missing_pref):
    actions = []
    
    if recommendation == "Apply Immediately":
        actions = [
            "Tailor your resume summary to mirror the job description language.",
            "Prepare 2-3 examples that demonstrate your most relevant skills.",
            "Research the company before your interview.",
        ]
        if missing_pref:
            sample = ", ".join(missing_pref[:2])
            actions.append(f"Mention any exposure you have to: {sample}.")

    elif recommendation == "Revise Resume":
        actions = [
            "Rewrite your bullet points using keywords from the job description.",
            "Quantify your impact where possible (e.g. 'reduced load time by 40%').",
            "Update your summary section to target this specific role.",
        ]
        if missing_req:
            for skill in missing_req[:3]:
                actions.append(f"Add any experience you have with {skill}, even side projects count.")

    elif recommendation == "Acquire Skills":
        actions = [
            "Focus on closing skill gaps before applying.",
            "Revisit this role in 4-8 weeks after building the missing skills.",
            "Apply to similar but less demanding roles to build experience.",
        ]
        if missing_req:
            for skill in missing_req[:3]:
                actions.append(f"Build '{skill}' skills via a project, course, or tutorial.")

    else:  # Skip Application
        actions = [
            "Focus on roles that match your current experience level.",
            "Use this job description as a roadmap for skills to develop.",
            "Set a 6-12 month goal to build toward this type of role.",
        ]
        if missing_req:
            actions.append(f"Priority skills to develop: {', '.join(missing_req[:4])}.")
    
    return actions