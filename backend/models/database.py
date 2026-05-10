from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./job_agent.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Raw inputs
    resume_text = Column(Text)
    job_description_text = Column(Text)

    # Agent 1 outputs
    resume_skills = Column(Text) 
    resume_experience_years = Column(Float)
    resume_education = Column(Text)
    job_title = Column(String(255))
    job_required_skills = Column(Text)
    job_preferred_skills = Column(Text) 
    job_min_experience = Column(Float)

    # Agent 2 outputs
    skill_match_score = Column(Float)
    experience_gap = Column(Float)
    cosine_similarity = Column(Float)
    missing_required_skills = Column(Text) 
    missing_preferred_skills = Column(Text)

    # Agent 3 outputs
    recommendation = Column(String(50))
    explanation = Column(Text)
    action_items = Column(Text)    


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)