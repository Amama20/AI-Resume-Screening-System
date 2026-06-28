from fastapi import APIRouter

router = APIRouter()

@router.get("/stats")
def get_stats():
    return {
        "total_resumes": 0,
        "total_jobs": 0,
        "total_candidates": 0
    }