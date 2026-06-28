# RecruitAI — AI-Powered Resume Screening & Candidate Ranking System

**Task ID:** AI-2 | **Teyzix Core Internship (June Batch)**

RecruitAI is an AI-powered recruitment platform that automates resume screening and candidate ranking. The system extracts information from PDF resumes, analyzes job descriptions, matches candidates against job requirements, and ranks applicants based on multiple evaluation criteria.

---

# Features

## Resume Management

* Upload single or multiple PDF resumes
* Delete uploaded resumes
* Store resume data in MongoDB
* Automatic PDF text extraction

## Candidate Information Extraction

The system automatically extracts:

* Candidate Name
* Email Address
* Phone Number
* Skills
* Education
* Work Experience
* Certifications
* Projects
* Professional Summary

## Job Description Analysis

* Create unlimited job postings
* Extract required skills
* Extract preferred skills
* Detect education requirements
* Detect experience requirements
* Extract important keywords

## AI Candidate Ranking

Each candidate is evaluated using:

* Skills Match
* Experience Match
* Education Match
* Keyword Match
* Semantic Resume Similarity

Candidates are automatically ranked from highest to lowest score.

## Dashboard

* Candidate leaderboard
* Score breakdown
* Radar charts
* Progress bars
* Matched skills
* Missing skills
* Strengths
* Weaknesses
* AI Recommendation
* Export rankings to CSV

## Bonus Features

* Interview Question Generation
* Skill Gap Analysis
* Resume Improvement Suggestions

---

# Technology Stack

| Layer      | Technology                                  |
| ---------- | ------------------------------------------- |
| Frontend   | Next.js 14, React, TypeScript, Tailwind CSS |
| Backend    | Python, FastAPI                             |
| Database   | MongoDB                                     |
| PDF Parser | pdfplumber                                  |
| Charts     | Recharts                                    |
| AI Engine  | Local NLP Engine (No paid API required)     |

---

# Folder Structure

```
AI_resume_screening_COMPLETED/

backend/
│
├── main.py
├── database.py
├── models.py
├── requirements.txt
│
├── routes/
│   ├── resumes.py
│   ├── jobs.py
│   ├── candidates.py
│   ├── analysis.py
│   └── stats.py
│
└── services/
    ├── ai_service.py
    └── pdf_service.py


frontend/
│
├── app/
│
├── dashboard/
├── upload/
├── job-descriptions/
├── candidates/
│
├── components/
├── lib/
└── public/
```

---

# Prerequisites

Install:

* Python 3.11
* Node.js 18+
* MongoDB
* Miniconda or Anaconda

---

# Backend Setup

Open **Anaconda Prompt**

Activate environment

```bash
conda activate ats
```

Go to backend

```bash
cd backend
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run backend

```bash
python -m uvicorn main:app --reload
```

Backend runs on

```
http://127.0.0.1:8000
```

Swagger Documentation

```
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

Open a new terminal

Go to frontend

```bash
cd frontend
```

Install packages

```bash
npm install
```

Run

```bash
npm run dev
```

Frontend

```
http://localhost:3000
```

---

# MongoDB

Start MongoDB before running the backend.

Default connection

```
mongodb://localhost:27017
```

Database

```
resume_screener
```

---

# Project Workflow

### Step 1

Upload one or multiple PDF resumes.

↓

### Step 2

The system extracts

* Name
* Email
* Phone
* Skills
* Education
* Experience
* Projects

↓

### Step 3

Create a Job Description.

↓

### Step 4

Run AI Analysis.

↓

### Step 5

The system compares every resume against the job description.

↓

### Step 6

Candidates are ranked automatically.

↓

### Step 7

View:

* Overall Score
* Skills Match
* Experience Match
* Education Match
* Keyword Match
* Matched Skills
* Missing Skills
* AI Recommendation

---

# Scoring Methodology

| Category            | Weight |
| ------------------- | ------ |
| Skills Match        | 35%    |
| Semantic Similarity | 25%    |
| Experience          | 15%    |
| Education           | 10%    |
| Keyword Match       | 15%    |

Overall score is calculated out of **100**.

Recommendation Levels

| Score    | Recommendation |
| -------- | -------------- |
| 80–100   | Strong Match   |
| 60–79    | Good Match     |
| 40–59    | Average Match  |
| Below 40 | Weak Match     |

---

# API Endpoints

## Resume APIs

```
POST   /api/resumes/upload
GET    /api/resumes
GET    /api/resumes/{id}
DELETE /api/resumes/{id}
```

## Job APIs

```
POST   /api/jobs
GET    /api/jobs
DELETE /api/jobs/{id}
```

## Analysis APIs

```
POST /api/analysis/run
GET  /api/analysis/results/{job_id}
```

## Candidate APIs

```
GET /api/candidates/{id}/interview-questions/{job_id}

GET /api/candidates/{id}/skill-gap/{job_id}

GET /api/candidates/{id}/improvement-suggestions/{job_id}
```

---

# AI Engine

This project **does not require OpenAI, Claude, Gemini or any paid API**.

The backend uses a custom local NLP engine that performs:

* Resume parsing
* Candidate information extraction
* Job description parsing
* Keyword extraction
* Skills matching
* Candidate ranking
* Recommendation generation

All processing runs locally.

---

# Submission Checklist

✔ Upload multiple PDF resumes

✔ Extract candidate information

✔ Store data in MongoDB

✔ Create job descriptions

✔ Analyze resumes

✔ Rank candidates

✔ Dashboard visualization

✔ CSV Export

✔ Candidate recommendations

✔ Interview Questions

✔ Skill Gap Analysis

✔ Resume Improvement Suggestions

---

# Author

Developed as part of the **Teyzix Core Internship – AI Resume Screening Challenge**.
