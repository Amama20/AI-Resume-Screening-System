from fastapi import APIRouter, HTTPException
from bson import ObjectId
from datetime import datetime
from typing import List, Optional

from database import get_db
from models import AnalysisRequest, ScoreBreakdown, StrengthWeakness, RankingDocument
from services.ai_service import analyze_job_description

router = APIRouter()

@router.post("/run")
async def run_analysis(request: AnalysisRequest):
    """Run AI analysis matching resumes against a job."""
    db = get_db()
    
    # Validate job exists
    try:
        job = await db.jobs.find_one({"_id": ObjectId(request.job_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid job ID")
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Get resumes to analyze
    if request.resume_ids:
        resume_query = {"_id": {"$in": [ObjectId(rid) for rid in request.resume_ids]}}
    else:
        resume_query = {}
    
    resumes = []
    async for doc in db.resumes.find(resume_query):
        resumes.append(doc)
    
    if not resumes:
        raise HTTPException(status_code=404, detail="No resumes found to analyze")
    
    results = []
    errors = []
    
    for resume in resumes:
        resume_id = str(resume["_id"])
        candidate_name = resume.get("candidate_info", {}).get("name", "Unknown")
        
        try:
            # Check if ranking already exists, delete old one
            await db.rankings.delete_one({"job_id": request.job_id, "resume_id": resume_id})
            
            # Run AI matching
            match_result = analyze_job_description(
                resume["candidate_info"],
                job["requirements"],
                job["title"]
            )
            
            # Store ranking
            ranking_doc = {
                "job_id": request.job_id,
                "resume_id": resume_id,
                "candidate_name": candidate_name,
                "overall_score": match_result.get("overall_score", 0),
                "score_breakdown": match_result.get("score_breakdown", {}),
                "matched_skills": match_result.get("matched_skills", []),
                "missing_skills": match_result.get("missing_skills", []),
                "strengths_weaknesses": match_result.get("strengths_weaknesses", {"strengths": [], "weaknesses": []}),
                "recommendation": match_result.get("recommendation", "WEAK_MATCH"),
                "ai_summary": match_result.get("ai_summary", ""),
                "ranked_at": datetime.utcnow()
            }
            
            result = await db.rankings.insert_one(ranking_doc)
            ranking_doc["id"] = str(result.inserted_id)
            ranking_doc.pop("_id", None)
            ranking_doc["ranked_at"] = ranking_doc["ranked_at"].isoformat()
            
            results.append({
                "resume_id": resume_id,
                "candidate_name": candidate_name,
                "overall_score": ranking_doc["overall_score"],
                "recommendation": ranking_doc["recommendation"],
                "status": "success"
            })
            
        except Exception as e:
            errors.append({"resume_id": resume_id, "candidate_name": candidate_name, "error": str(e)})
    
    # Sort by score descending
    results.sort(key=lambda x: x.get("overall_score", 0), reverse=True)
    
    return {
        "job_id": request.job_id,
        "job_title": job["title"],
        "analyzed": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }

@router.get("/results/{job_id}")
async def get_analysis_results(job_id: str):
    """Get all analysis results for a job, sorted by score."""
    db = get_db()
    
    rankings = []
    async for doc in db.rankings.find({"job_id": job_id}).sort("overall_score", -1):
        doc["id"] = str(doc.pop("_id"))
        doc["ranked_at"] = doc["ranked_at"].isoformat() if isinstance(doc.get("ranked_at"), datetime) else doc.get("ranked_at")
        rankings.append(doc)
    
    return {
        "job_id": job_id,
        "total": len(rankings),
        "rankings": rankings
    }

@router.get("/result/{ranking_id}")
async def get_single_result(ranking_id: str):
    """Get a single ranking result."""
    db = get_db()
    try:
        doc = await db.rankings.find_one({"_id": ObjectId(ranking_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid ranking ID")
    
    if not doc:
        raise HTTPException(status_code=404, detail="Ranking not found")
    
    doc["id"] = str(doc.pop("_id"))
    doc["ranked_at"] = doc["ranked_at"].isoformat() if isinstance(doc.get("ranked_at"), datetime) else doc.get("ranked_at")
    return doc

@router.delete("/results/{job_id}")
async def clear_results(job_id: str):
    """Clear all analysis results for a job."""
    db = get_db()
    result = await db.rankings.delete_many({"job_id": job_id})
    return {"deleted": result.deleted_count}
