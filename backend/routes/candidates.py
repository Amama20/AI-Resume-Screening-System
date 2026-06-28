from fastapi import APIRouter, HTTPException
from bson import ObjectId
from datetime import datetime

from database import get_db
from services.ai_service import generate_interview_questions, generate_skill_gap_analysis, generate_resume_improvement_suggestions

router = APIRouter()

@router.get("/rankings/{job_id}")
async def get_rankings_for_job(job_id: str):
    """Get ranked candidates for a specific job."""
    db = get_db()
    
    rankings = []
    async for doc in db.rankings.find({"job_id": job_id}).sort("overall_score", -1):
        doc["id"] = str(doc.pop("_id"))
        doc["ranked_at"] = doc["ranked_at"].isoformat() if isinstance(doc.get("ranked_at"), datetime) else doc.get("ranked_at")
        rankings.append(doc)
    
    return rankings

@router.get("/compare")
async def compare_candidates(resume_ids: str, job_id: str):
    """Compare multiple candidates for a job."""
    db = get_db()
    ids = resume_ids.split(",")
    
    candidates = []
    for rid in ids:
        rid = rid.strip()
        try:
            ranking = await db.rankings.find_one({"resume_id": rid, "job_id": job_id})
            if ranking:
                ranking["id"] = str(ranking.pop("_id"))
                ranking["ranked_at"] = ranking["ranked_at"].isoformat() if isinstance(ranking.get("ranked_at"), datetime) else ranking.get("ranked_at")
                candidates.append(ranking)
        except Exception:
            pass
    
    candidates.sort(key=lambda x: x.get("overall_score", 0), reverse=True)
    return candidates

@router.get("/{resume_id}/interview-questions/{job_id}")
async def get_interview_questions(resume_id: str, job_id: str):
    """Generate interview questions for a candidate."""
    db = get_db()
    
    try:
        resume = await db.resumes.find_one({"_id": ObjectId(resume_id)})
        job = await db.jobs.find_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job not found")
    
    try:
        questions = generate_interview_questions(
            resume["candidate_info"],
            job["requirements"],
            job["title"]
        )
        return {"questions": questions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{resume_id}/skill-gap/{job_id}")
async def get_skill_gap(resume_id: str, job_id: str):
    """Get skill gap analysis for a candidate."""
    db = get_db()
    
    try:
        resume = await db.resumes.find_one({"_id": ObjectId(resume_id)})
        job = await db.jobs.find_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job not found")
    
    try:
        analysis = generate_skill_gap_analysis(
            resume["candidate_info"],
            job["requirements"]
        )
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{resume_id}/improvement-suggestions/{job_id}")
async def get_improvement_suggestions(resume_id: str, job_id: str):
    """Get resume improvement suggestions."""
    db = get_db()
    
    try:
        resume = await db.resumes.find_one({"_id": ObjectId(resume_id)})
        job = await db.jobs.find_one({"_id": ObjectId(job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ID")
    
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job not found")
    
    try:
        suggestions = generate_resume_improvement_suggestions(
            resume.get("raw_text", ""),
            job["description"]
        )
        return suggestions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
