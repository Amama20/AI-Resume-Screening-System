from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import connect_db, close_db
from routes import resumes, jobs, candidates, analysis
from routes import stats

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()

app = FastAPI(
    title="AI Resume Screener API",
    description="AI-powered resume screening and candidate ranking system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resumes.router, prefix="/api/resumes", tags=["Resumes"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs"])
app.include_router(candidates.router, prefix="/api/candidates", tags=["Candidates"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])
app.include_router(stats.router, prefix="/api", tags=["Stats"])

@app.get("/")
async def root():
    return {"message": "AI Resume Screener API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
