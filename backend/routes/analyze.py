import json
from fastapi import APIRouter, File, Form, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import get_db, Analysis
from agents.parser_agent import parse_resume, parse_job_description
from agents.analyzer_agent import analyze_alignment
from agents.strategy_agent import recommend_strategy
from utils.pdf_extractor import extract_text_from_pdf

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze")
async def analyze(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    job_title: str = Form(default=""),
    db: Session = Depends(get_db),
):
    # PDF Validation
    if not resume.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

    # Text Extraction
    pdf_bytes = await resume.read()
    try:
        resume_text = extract_text_from_pdf(pdf_bytes)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Could not read PDF: {str(e)}")

    if len(resume_text.strip()) < 50:
        raise HTTPException(status_code=422, detail="PDF appears to be empty or unreadable.")

    # Analyze and Perform commendation
    parsed_resume = parse_resume(resume_text)
    parsed_job = parse_job_description(job_description, job_title=job_title or None)
    alignment = analyze_alignment(parsed_resume, parsed_job)
    strategy = recommend_strategy(alignment, parsed_job)

    # Save to DB
    record = Analysis(
        resume_text=resume_text,
        job_description_text=job_description,
        resume_skills=json.dumps(parsed_resume["skills"]),
        resume_experience_years=parsed_resume["experience_years"],
        resume_education=parsed_resume["education"],
        job_title=parsed_job["title"],
        job_required_skills=json.dumps(parsed_job["required_skills"]),
        job_preferred_skills=json.dumps(parsed_job["preferred_skills"]),
        job_min_experience=parsed_job["min_experience"],
        skill_match_score=alignment["skill_match_score"],
        experience_gap=alignment["experience_gap"],
        cosine_similarity=alignment["cosine_similarity"],
        missing_required_skills=json.dumps(alignment["missing_required_skills"]),
        missing_preferred_skills=json.dumps(alignment["missing_preferred_skills"]),
        recommendation=strategy["recommendation"],
        explanation=strategy["explanation"],
        action_items=json.dumps(strategy["action_items"]),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "parsed_resume": parsed_resume,
        "parsed_job": parsed_job,
        "alignment": alignment,
        "strategy": strategy,
        "confidence_warning": strategy.get("confidence_warning"),
        "debug": strategy.get("debug"),
    }


@router.get("/analyses")
def list_analyses(db: Session = Depends(get_db)):
    records = db.query(Analysis).order_by(Analysis.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "created_at": r.created_at,
            "job_title": r.job_title,
            "recommendation": r.recommendation,
            "skill_match_score": r.skill_match_score,
        }
        for r in records
    ]