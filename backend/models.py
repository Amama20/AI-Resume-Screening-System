from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class Education(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[str] = None
    gpa: Optional[str] = None

class Experience(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    duration: Optional[str] = None
    description: Optional[str] = None

class CandidateInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    skills: List[str] = []
    education: List[Education] = []
    experience: List[Experience] = []
    certifications: List[str] = []
    projects: List[str] = []
    summary: Optional[str] = None
    years_of_experience: Optional[float] = None

class ResumeDocument(BaseModel):
    id: Optional[str] = None
    filename: str
    raw_text: str
    candidate_info: CandidateInfo
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    file_size: Optional[int] = None

class JobRequirements(BaseModel):
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    required_experience_years: Optional[float] = None
    required_education: Optional[str] = None
    responsibilities: List[str] = []
    keywords: List[str] = []

class JobDocument(BaseModel):
    id: Optional[str] = None
    title: str
    company: Optional[str] = None
    description: str
    requirements: JobRequirements
    created_at: datetime = Field(default_factory=datetime.utcnow)

class StrengthWeakness(BaseModel):
    strengths: List[str] = []
    weaknesses: List[str] = []

class ScoreBreakdown(BaseModel):
    skills_match: float = 0.0
    experience_match: float = 0.0
    education_match: float = 0.0
    keyword_match: float = 0.0

class RankingDocument(BaseModel):
    id: Optional[str] = None
    job_id: str
    resume_id: str
    candidate_name: Optional[str] = None
    overall_score: float
    score_breakdown: ScoreBreakdown
    strengths_weaknesses: StrengthWeakness
    recommendation: Optional[str] = None
    ai_summary: Optional[str] = None
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    ranked_at: datetime = Field(default_factory=datetime.utcnow)

class JobCreate(BaseModel):
    title: str
    company: Optional[str] = None
    description: str

class AnalysisRequest(BaseModel):
    job_id: str
    resume_ids: Optional[List[str]] = None  # None means analyze all
