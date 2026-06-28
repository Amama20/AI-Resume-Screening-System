from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from bson import ObjectId
from datetime import datetime

from database import get_db
from services.pdf_service import extract_text_from_pdf, clean_text
from services.ai_service import extract_candidate_info

router = APIRouter()


# =========================
# SERIALIZER
# =========================
def serialize(doc):
    if not doc:
        return None
    doc["id"] = str(doc["_id"])
    doc.pop("_id", None)
    return doc


# =========================
# UPLOAD RESUMES (FIXED + PIPELINE ADDED)
# =========================
@router.post("/upload")
async def upload_resumes(files: List[UploadFile] = File(...)):
    db = get_db()

    results = []
    errors = []

    for file in files:
        try:
            # Validate file type
            if not file.filename.lower().endswith(".pdf"):
                errors.append({
                    "filename": file.filename,
                    "error": "Only PDF files allowed"
                })
                continue

            file_bytes = await file.read()

            # Extract text
            raw_text = extract_text_from_pdf(file_bytes)
            cleaned_text = clean_text(raw_text)

            # Extract candidate info (SAFE fallback handled inside ai_service already)
            candidate_info = extract_candidate_info(cleaned_text)

            # =========================
            # SAVE RESUME
            # =========================
            doc = {
                "filename": file.filename,
                "raw_text": cleaned_text,
                "candidate_info": candidate_info.model_dump() if hasattr(candidate_info, "model_dump") else candidate_info,
                "uploaded_at": datetime.utcnow(),
                "file_size": len(file_bytes)
            }

            result = await db.resumes.insert_one(doc)

            resume_id = str(result.inserted_id)

            # =========================
            # CREATE CANDIDATE (🔥 FIX YOU WERE MISSING)
            # =========================
            await db.candidates.insert_one({
                "resume_id": resume_id,
                "name": candidate_info.get("name") if isinstance(candidate_info, dict) else getattr(candidate_info, "name", None),
                "email": candidate_info.get("email") if isinstance(candidate_info, dict) else getattr(candidate_info, "email", None),
                "skills": candidate_info.get("skills", []) if isinstance(candidate_info, dict) else getattr(candidate_info, "skills", []),
                "created_at": datetime.utcnow()
            })

            results.append({
                "id": resume_id,
                "filename": file.filename,
                "candidate_name": candidate_info.get("name") if isinstance(candidate_info, dict) else None,
                "status": "success"
            })

        except Exception as e:
            errors.append({
                "filename": file.filename,
                "error": str(e)
            })

    return {
        "uploaded": len(results),
        "failed": len(errors),
        "results": results,
        "errors": errors
    }


# =========================
# LIST RESUMES
# =========================
@router.get("/")
async def list_resumes():
    db = get_db()

    resumes = []
    async for doc in db.resumes.find({}, {"raw_text": 0}).sort("uploaded_at", -1):
        resumes.append(serialize(doc))

    return resumes


# =========================
# GET RESUME
# =========================
@router.get("/{resume_id}")
async def get_resume(resume_id: str):
    db = get_db()

    try:
        doc = await db.resumes.find_one({"_id": ObjectId(resume_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid resume ID")

    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    return serialize(doc)


# =========================
# DELETE RESUME
# =========================
@router.delete("/{resume_id}")
async def delete_resume(resume_id: str):
    db = get_db()

    try:
        result = await db.resumes.delete_one({"_id": ObjectId(resume_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid resume ID")

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Resume not found")

    # cleanup related data
    await db.candidates.delete_many({"resume_id": resume_id})
    await db.rankings.delete_many({"resume_id": resume_id})

    return {"message": "Resume deleted successfully"}


# =========================
# STATS (FIXED + REAL PIPELINE)
# =========================
@router.get("/stats/overview")
async def get_stats():
    db = get_db()

    return {
        "total_resumes": await db.resumes.count_documents({}),
        "total_jobs": await db.jobs.count_documents({}),
        "total_candidates": await db.candidates.count_documents({}),
        "total_analyses": await db.rankings.count_documents({})
    }