from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.database import init_db
from routes.analyze import router
from routes.jobs import router as jobs_router

app = FastAPI(
    title="Job Application Strategy Agent",
    description="3-agent system that analyzes resumes vs job descriptions.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

app.include_router(router)
app.include_router(jobs_router)

@app.get("/health")
def health():
    return {"status": "ok", "agents": ["parser", "analyzer", "strategy"]}