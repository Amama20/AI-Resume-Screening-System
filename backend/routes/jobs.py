from fastapi import APIRouter, HTTPException
from typing import List
from bson import ObjectId
from datetime import datetime

from database import get_db
from models import JobCreate
from services.ai_service import extract_job_requirements

router = APIRouter()

@router.post("/")
async def create_job(job: JobCreate):
    db = get_db()

    # Extract structured requirements from the job description
    requirements = extract_job_requirements(job.description)

    doc = {
        "title": job.title,
        "company": job.company,
        "description": job.description,
        "requirements": requirements,
        "created_at": datetime.utcnow()
    }

    result = await db.jobs.insert_one(doc)

    doc["id"] = str(result.inserted_id)
    doc["created_at"] = doc["created_at"].isoformat()

    return doc

@router.get("/")
async def list_jobs():
    """List all job postings."""
    db = get_db()
    jobs = []
    async for doc in db.jobs.find({}).sort("created_at", -1):
        doc["id"] = str(doc.pop("_id"))
        doc["created_at"] = doc["created_at"].isoformat() if isinstance(doc.get("created_at"), datetime) else doc.get("created_at")
        jobs.append(doc)
    return jobs

@router.get("/{job_id}")
async def get_job(job_id: str):
    """Get a specific job by ID."""
    db = get_db()
    try:
        doc = await db.jobs.find_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid job ID")
    
    if not doc:
        raise HTTPException(status_code=404, detail="Job not found")
    
    doc["id"] = str(doc.pop("_id"))
    doc["created_at"] = doc["created_at"].isoformat() if isinstance(doc.get("created_at"), datetime) else doc.get("created_at")
    return doc

@router.delete("/{job_id}")
async def delete_job(job_id: str):
    """Delete a job posting."""
    db = get_db()
    try:
        result = await db.jobs.delete_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid job ID")
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    
    await db.rankings.delete_many({"job_id": job_id})
    return {"message": "Job deleted successfully"}
