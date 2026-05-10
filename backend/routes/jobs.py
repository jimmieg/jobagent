import os
import httpx
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv

load_dotenv()

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_API_KEY = os.getenv("ADZUNA_API_KEY")
ADZUNA_BASE_URL = "https://api.adzuna.com/v1/api/jobs/us/search/1"

router = APIRouter(prefix="/api", tags=["jobs"])


@router.get("/jobs")
async def search_jobs(title: str, location: str = ""):
    if not ADZUNA_APP_ID or not ADZUNA_API_KEY:
        raise HTTPException(status_code=500, detail="Adzuna API credentials not configured.")

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_API_KEY,
        "results_per_page": 5,
        "what": title,
        "where": location,
        "content-type": "application/json",
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(ADZUNA_BASE_URL, params=params)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to fetch jobs from Adzuna.")

    data = response.json()
    jobs = []
    for result in data.get("results", []):
        description = result.get("description", "")
        word_count = len(description.split())

        jobs.append({
            "title": result.get("title", ""),
            "company": result.get("company", {}).get("display_name", ""),
            "location": result.get("location", {}).get("display_name", ""),
            "description": description,
            "url": result.get("redirect_url", ""),
            "word_count": word_count,
            "description_quality": "ok" if word_count >= 80 else "thin",
        })

    return {"jobs": jobs}