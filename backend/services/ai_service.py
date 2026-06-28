import re
from collections import Counter
from typing import Dict, List, Any, Iterable, Optional


# =========================
# LOCAL AI / NLP ENGINE
# No paid API required
# =========================

STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "your", "you", "are", "will",
    "shall", "have", "has", "had", "our", "their", "they", "into", "about", "using",
    "use", "can", "able", "candidate", "job", "role", "work", "team", "company",
    "strong", "good", "required", "preferred", "responsible", "looking", "seeking",
    "experience", "skill", "skills", "knowledge", "ability", "must", "should",
    "etc", "also", "basic", "advanced", "excellent", "understanding", "familiar"
}

SECTION_HEADINGS = [
    "about me", "summary", "profile", "objective",
    "education", "academic background", "qualification",
    "skills", "technical skills", "core skills", "soft skills", "tools", "technologies",
    "experience", "work experience", "professional experience", "employment",
    "projects", "experience & projects", "project experience",
    "certifications", "certificates", "licenses",
    "leadership", "achievements", "awards"
]

EDUCATION_KEYWORDS = [
    "phd", "doctorate", "master", "masters", "m.sc", "msc", "mcs", "ms", "mphil",
    "bachelor", "bachelors", "b.sc", "bsc", "bs", "bcs", "bba", "mba", "degree",
    "university", "college", "institute", "cgpa", "gpa"
]

CERT_KEYWORDS = [
    "certification", "certificate", "certified", "course", "training", "license"
]

COMMON_SKILL_WORDS = {
    "python", "java", "javascript", "typescript", "react", "next", "nextjs", "next.js",
    "node", "node.js", "express", "fastapi", "django", "flask", "laravel", "php",
    "html", "css", "tailwind", "bootstrap", "mui", "material ui", "angular", "vue",
    "redux", "mongodb", "mysql", "postgresql", "postgres", "sql", "firebase",
    "supabase", "aws", "azure", "gcp", "docker", "kubernetes", "git", "github",
    "rest api", "api", "graphql", "machine learning", "deep learning", "ai", "nlp",
    "pandas", "numpy", "scikit-learn", "sklearn", "tensorflow", "pytorch",
    "hugging face", "langchain", "faiss", "selenium", "figma", "wordpress",
    "woocommerce", "seo", "ui/ux", "asp.net", ".net", "c#", "redis", "linux",
    "bash", "canva", "microsoft word", "ms word", "word", "excel", "powerpoint",
    "microsoft office", "ms office", "cisco packet tracer", "iot", "internet of things",
    "data cleaning", "data preprocessing", "data visualization", "mern", "mern stack",
    "communication", "teamwork", "time management", "adaptability", "problem solving"
}


def _clean_keep_lines(text: str) -> str:
    text = text or ""
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _clean_space(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _tokens(text: str) -> List[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.\-]{1,}", (text or "").lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 1]


def _unique_keep_order(items: Iterable[str]) -> List[str]:
    seen = set()
    output = []
    for item in items:
        value = _clean_space(str(item)).strip(" .,:;|/-").lower()
        if value and value not in seen:
            seen.add(value)
            output.append(value)
    return output


def _pretty_skill(skill: str) -> str:
    s = skill.strip()
    mapping = {
        "html": "HTML",
        "css": "CSS",
        "sql": "SQL",
        "api": "API",
        "rest api": "REST API",
        "ai": "AI",
        "nlp": "NLP",
        "iot": "IoT",
        "ui/ux": "UI/UX",
        "ms word": "Microsoft Word",
        "word": "Microsoft Word",
        "microsoft word": "Microsoft Word",
        "excel": "Microsoft Excel",
        "powerpoint": "Microsoft PowerPoint",
        "ms office": "Microsoft Office",
        "microsoft office": "Microsoft Office",
        "mern": "MERN Stack",
        "mern stack": "MERN Stack",
    }
    return mapping.get(s.lower(), s.title())


def _normalize_skill(skill: str) -> str:
    s = _clean_space(skill).lower()
    aliases = {
        "word": "microsoft word",
        "ms word": "microsoft word",
        "microsoft word": "microsoft word",
        "excel": "microsoft excel",
        "ms excel": "microsoft excel",
        "powerpoint": "microsoft powerpoint",
        "ms powerpoint": "microsoft powerpoint",
        "ms office": "microsoft office",
        "office": "microsoft office",
        "internet of things": "iot",
        "ml": "machine learning",
        "packet tracer": "cisco packet tracer",
        "mern": "mern stack",
        "next": "next.js",
        "nextjs": "next.js",
        "node": "node.js",
        "postgres": "postgresql",
        "sklearn": "scikit-learn",
    }
    return aliases.get(s, s)


def _split_skill_phrases(text: str) -> List[str]:
    text = text or ""
    text = re.sub(r"\s+and\s+", ", ", text, flags=re.I)
    parts = re.split(r"[\n,•|;]+", text)

    output = []
    for part in parts:
        item = part.strip(" -:\t\r\n")
        item = re.sub(r"\s+", " ", item)

        if not item:
            continue

        low = item.lower()

        bad = [
            "education", "experience", "projects", "certifications", "about me",
            "leadership", "achievements", "phone", "email", "address", "linkedin"
        ]
        if low in bad:
            continue

        words = item.split()

        if 1 <= len(words) <= 7:
            output.append(item)

    return output


def _find_heading_positions(text: str):
    lines = text.splitlines()
    positions = []

    char_pos = 0
    for line in lines:
        stripped = line.strip()
        clean = stripped.lower().strip(":")
        for heading in SECTION_HEADINGS:
            if clean == heading or clean.startswith(heading + " "):
                positions.append((heading, char_pos, char_pos + len(line)))
                break
        char_pos += len(line) + 1

    return positions


def _section(text: str, names: List[str], max_chars: int = 1600) -> str:
    text = _clean_keep_lines(text)
    lower_names = [n.lower() for n in names]

    positions = _find_heading_positions(text)

    for i, (heading, start_pos, end_pos) in enumerate(positions):
        if heading.lower() in lower_names:
            next_start = positions[i + 1][1] if i + 1 < len(positions) else len(text)
            return text[end_pos: min(next_start, end_pos + max_chars)].strip()

    pattern = r"(?:^|\n)\s*(" + "|".join(map(re.escape, names)) + r")\s*[:\-]?\s*\n?"
    match = re.search(pattern, text, flags=re.I)
    if not match:
        return ""

    start = match.end()
    end_match = re.search(
        r"\n\s*(" + "|".join(map(re.escape, SECTION_HEADINGS)) + r")\s*[:\-]?\s*\n?",
        text[start:],
        flags=re.I
    )
    end = start + end_match.start() if end_match else min(len(text), start + max_chars)
    return text[start:end].strip()


def _extract_email(text: str) -> Optional[str]:
    match = re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text or "")
    return match.group(0) if match else None


def _extract_phone(text: str) -> Optional[str]:
    match = re.search(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,4}\)?[\s\-]?)?\d{3,4}[\s\-]?\d{3,4}", text or "")
    return match.group(0) if match else None


def _extract_name(text: str, email: str = None) -> Optional[str]:
    original = _clean_keep_lines(text)
    lines = [l.strip() for l in original.splitlines() if l.strip()]

    bad_words = {
        "resume", "curriculum vitae", "cv", "profile", "summary", "about me",
        "education", "skills", "experience", "projects", "certifications",
        "email", "phone", "linkedin", "github"
    }

    for line in lines[:12]:
        if "@" in line or re.search(r"\d{4,}", line):
            continue

        clean = re.sub(r"[^A-Za-z .'-]", " ", line)
        clean = re.sub(r"\s+", " ", clean).strip()

        if not clean:
            continue

        words = clean.split()
        low = clean.lower()

        if low in bad_words:
            continue

        if any(w.lower() in bad_words for w in words):
            continue

        if 2 <= len(words) <= 4:
            if all(len(w) >= 2 for w in words):
                return clean.title()

    if email:
        local = email.split("@")[0]
        local = re.sub(r"(gmail|yahoo|outlook|hotmail|email)", "", local, flags=re.I)
        parts = re.split(r"[._\-0-9]+", local)
        parts = [p for p in parts if len(p) > 1]
        if len(parts) >= 2:
            return " ".join(parts[:3]).title()

    return "Unknown"


def _extract_location(text: str) -> Optional[str]:
    known = [
        "lahore", "karachi", "islamabad", "rawalpindi", "faisalabad", "multan",
        "peshawar", "quetta", "pakistan"
    ]
    lower = (text or "").lower()
    found = [city.title() for city in known if city in lower]
    return ", ".join(_unique_keep_order(found)) if found else None


def _extract_experience_years(text: str) -> float:
    lower = (text or "").lower()
    values = []

    patterns = [
        r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)",
        r"(?:experience|exp)\s*(?:of)?\s*(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)",
        r"minimum\s+(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)",
        r"at least\s+(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)",
    ]

    for pattern in patterns:
        for m in re.finditer(pattern, lower):
            values.append(float(m.group(1)))

    return max(values) if values else 0.0


def _extract_dynamic_skills(text: str) -> List[str]:
    text = _clean_keep_lines(text)
    found = []

    # 1. Skills section first
    skills_section = _section(
        text,
        ["skills", "technical skills", "core skills", "soft skills", "tools", "technologies"]
    )

    if skills_section:
        found.extend(_split_skill_phrases(skills_section))

    # 2. Known/common skill phrases from full text
    lower = text.lower()
    for skill in COMMON_SKILL_WORDS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, lower):
            found.append(skill)

    # 3. Extract phrases after words like using / tools / technologies
    phrase_patterns = [
        r"(?:using|with|tools include|technologies include|skills include)\s+([A-Za-z0-9+#.,/&\- ]{3,120})",
        r"(?:proficient in|experience in|knowledge of)\s+([A-Za-z0-9+#.,/&\- ]{3,120})",
    ]

    for pattern in phrase_patterns:
        for m in re.finditer(pattern, text, flags=re.I):
            found.extend(_split_skill_phrases(m.group(1)))

    normalized = [_normalize_skill(x) for x in found]
    cleaned = []

    for item in normalized:
        item = item.strip()
        if not item:
            continue

        if len(item) > 45:
            continue

        if item.lower() in STOPWORDS:
            continue

        cleaned.append(_pretty_skill(item))

    return sorted(_unique_keep_order(cleaned))


def _extract_keywords(text: str, limit: int = 45) -> List[str]:
    tokens = _tokens(text)
    common = [w for w, _ in Counter(tokens).most_common(limit * 2)]

    phrases = []
    phrase_candidates = re.findall(r"\b[A-Za-z][A-Za-z0-9+#.\-]*(?:\s+[A-Za-z][A-Za-z0-9+#.\-]*){1,3}\b", text or "")
    for phrase in phrase_candidates:
        p = phrase.lower().strip()
        if len(p.split()) <= 4 and not any(w in STOPWORDS for w in p.split()):
            phrases.append(p)

    return _unique_keep_order(list(COMMON_SKILL_WORDS & set(tokens)) + phrases + common)[:limit]


def _simple_similarity(text_a: str, text_b: str) -> float:
    a = set(_tokens(text_a))
    b = set(_tokens(text_b))

    if not a or not b:
        return 0.0

    intersection = len(a & b)
    union = len(a | b)

    jaccard = intersection / union

    overlap_a = intersection / len(a)
    overlap_b = intersection / len(b)

    score = (jaccard * 0.45) + (overlap_a * 0.25) + (overlap_b * 0.30)

    return max(0.0, min(1.0, score))


def _skills_match(candidate_skills: List[str], required_skills: List[str]):
    cand_norm = {_normalize_skill(s): s for s in candidate_skills}
    req_norm = {_normalize_skill(s): s for s in required_skills}

    matched = []
    missing = []

    for req_key, req_original in req_norm.items():
        is_match = False

        if req_key in cand_norm:
            matched.append(_pretty_skill(req_key))
            continue

        req_tokens = set(_tokens(req_key))

        for cand_key in cand_norm:
            cand_tokens = set(_tokens(cand_key))

            if not req_tokens or not cand_tokens:
                continue

            if req_tokens & cand_tokens:
                if len(req_tokens & cand_tokens) / max(len(req_tokens), 1) >= 0.5:
                    matched.append(_pretty_skill(req_key))
                    is_match = True
                    break

        if not is_match:
            missing.append(_pretty_skill(req_key))

    return sorted(_unique_keep_order(matched)), sorted(_unique_keep_order(missing))


def extract_candidate_info(resume_text: str) -> Dict[str, Any]:
    original = _clean_keep_lines(resume_text)
    compact = _clean_space(original)

    email = _extract_email(original)
    phone = _extract_phone(original)

    education_section = _section(original, ["education", "academic background", "qualification"])
    exp_section = _section(original, ["experience", "work experience", "professional experience", "employment"])
    projects_section = _section(original, ["projects", "experience & projects", "project experience"])
    cert_section = _section(original, ["certifications", "certificates", "licenses"])

    skills = _extract_dynamic_skills(original)

    education = []
    if education_section:
        lines = [l.strip(" •-*\t") for l in education_section.splitlines() if l.strip()]
        for line in lines[:8]:
            if any(k in line.lower() for k in EDUCATION_KEYWORDS) or len(line.split()) >= 2:
                education.append({
                    "degree": line,
                    "institution": None,
                    "year": None,
                    "gpa": None
                })

    if not education and any(k in compact.lower() for k in EDUCATION_KEYWORDS):
        education.append({
            "degree": "Education details detected in resume",
            "institution": None,
            "year": None,
            "gpa": None
        })

    experience = []
    if exp_section:
        for line in exp_section.splitlines()[:12]:
            line = line.strip(" •-*\t")
            if len(line) > 10:
                experience.append({
                    "title": line[:90],
                    "company": None,
                    "duration": None,
                    "description": line
                })

    projects = []
    if projects_section:
        projects = [
            l.strip(" •-*\t")
            for l in projects_section.splitlines()
            if len(l.strip()) > 8
        ][:10]

    certifications = []
    if cert_section:
        certifications = [
            l.strip(" •-*\t")
            for l in cert_section.splitlines()
            if len(l.strip()) > 6
        ][:10]

    if not certifications:
        for line in original.splitlines():
            if any(k in line.lower() for k in CERT_KEYWORDS):
                certifications.append(line.strip())
        certifications = certifications[:8]

    summary_words = compact.split()[:70]

    return {
        "name": _extract_name(original, email),
        "email": email,
        "phone": phone,
        "location": _extract_location(original),
        "skills": skills,
        "education": education,
        "experience": experience,
        "certifications": certifications,
        "projects": projects,
        "summary": " ".join(summary_words),
        "years_of_experience": _extract_experience_years(compact),
        "raw_text": original
    }


def extract_job_requirements(job_description: str) -> Dict[str, Any]:
    original = _clean_keep_lines(job_description)
    compact = _clean_space(original)

    required_skills = _extract_dynamic_skills(original)

    if not required_skills:
        required_skills = [_pretty_skill(k) for k in _extract_keywords(original, 12)]

    preferred_section = _section(original, ["preferred", "nice to have", "bonus", "plus"])
    preferred_skills = _extract_dynamic_skills(preferred_section) if preferred_section else []

    responsibilities = []
    for line in original.splitlines():
        cleaned = line.strip(" •-*\t")
        if len(cleaned) > 20 and any(v in cleaned.lower() for v in [
            "develop", "build", "manage", "design", "create", "maintain",
            "analyze", "prepare", "write", "communicate", "coordinate"
        ]):
            responsibilities.append(cleaned[:180])

    education = None
    for kw in EDUCATION_KEYWORDS:
        if re.search(r"\b" + re.escape(kw) + r"\b", compact.lower()):
            education = kw.upper() if len(kw) <= 3 else kw.title()
            break

    return {
        "required_skills": sorted(_unique_keep_order(required_skills)),
        "preferred_skills": sorted(_unique_keep_order(preferred_skills)),
        "required_experience_years": _extract_experience_years(compact),
        "required_education": education,
        "responsibilities": responsibilities[:8],
        "keywords": _extract_keywords(original, 45),
        "raw_text": original
    }


def analyze_candidate_job_match(
    candidate_info: Dict[str, Any],
    job_requirements: Dict[str, Any],
    job_title: str = ""
) -> Dict[str, Any]:

    candidate_skills = candidate_info.get("skills", []) or []
    required_skills = job_requirements.get("required_skills", []) or []
    preferred_skills = job_requirements.get("preferred_skills", []) or []
    job_keywords = job_requirements.get("keywords", []) or []

    candidate_text = " ".join([
        candidate_info.get("summary") or "",
        " ".join(candidate_skills),
        " ".join(candidate_info.get("projects", []) or []),
        " ".join(candidate_info.get("certifications", []) or []),
        " ".join([
            str(e.get("description", "")) + " " + str(e.get("title", ""))
            for e in candidate_info.get("experience", []) or []
            if isinstance(e, dict)
        ]),
        candidate_info.get("raw_text") or ""
    ])

    job_text = " ".join([
        job_title or "",
        " ".join(required_skills),
        " ".join(preferred_skills),
        " ".join(job_keywords),
        job_requirements.get("raw_text") or ""
    ])

    matched_required, missing_required = _skills_match(candidate_skills, required_skills)
    matched_preferred, _ = _skills_match(candidate_skills, preferred_skills)

    if required_skills:
        skill_score = (len(matched_required) / max(len(required_skills), 1)) * 100
    else:
        skill_score = _simple_similarity(" ".join(candidate_skills), job_text) * 100

    if preferred_skills:
        skill_score = min(
            100,
            skill_score + ((len(matched_preferred) / max(len(preferred_skills), 1)) * 15)
        )

    semantic_score = _simple_similarity(candidate_text, job_text) * 100

    cand_years = float(candidate_info.get("years_of_experience") or 0)
    req_years = float(job_requirements.get("required_experience_years") or 0)

    if req_years <= 0:
        experience_score = 70 if cand_years == 0 else 100
    else:
        experience_score = min(100, (cand_years / req_years) * 100)

    has_education = bool(candidate_info.get("education"))
    education_score = 100 if not job_requirements.get("required_education") else (100 if has_education else 45)

    candidate_tokens = set(_tokens(candidate_text))
    keyword_tokens = set(_tokens(" ".join(job_keywords)))
    if keyword_tokens:
        keyword_score = (len(candidate_tokens & keyword_tokens) / max(len(keyword_tokens), 1)) * 100
    else:
        keyword_score = semantic_score

    overall = round(
        (skill_score * 0.35)
        + (semantic_score * 0.25)
        + (experience_score * 0.15)
        + (education_score * 0.10)
        + (keyword_score * 0.15),
        2
    )

    overall = max(0, min(100, overall))

    strengths = []
    weaknesses = []

    if matched_required:
        strengths.append("Matches required skills: " + ", ".join(matched_required[:8]))

    if matched_preferred:
        strengths.append("Also matches preferred skills: " + ", ".join(matched_preferred[:5]))

    if has_education:
        strengths.append("Relevant education information is present")

    if candidate_info.get("projects"):
        strengths.append("Includes project-based experience")

    if missing_required:
        weaknesses.append("Missing or unclear required skills: " + ", ".join(missing_required[:8]))

    if req_years and cand_years < req_years:
        weaknesses.append(f"Experience appears below required {req_years:g} years")

    if not candidate_skills:
        weaknesses.append("Skills section is missing or not clearly formatted")

    if not strengths:
        strengths.append("Resume has some relevant content, but job alignment should be clearer")

    if not weaknesses:
        weaknesses.append("No major weakness detected from available resume text")

    if overall >= 80:
        recommendation = "STRONG_MATCH"
    elif overall >= 60:
        recommendation = "GOOD_MATCH"
    elif overall >= 40:
        recommendation = "AVERAGE_MATCH"
    else:
        recommendation = "WEAK_MATCH"

    name = candidate_info.get("name") or "Candidate"
    summary = (
        f"{name} scored {overall} for {job_title or 'this role'}. "
        f"Main reason: {strengths[0]}"
    )

    return {
        "overall_score": overall,
        "score_breakdown": {
            "skills_match": round(skill_score, 2),
            "experience_match": round(experience_score, 2),
            "education_match": round(education_score, 2),
            "keyword_match": round(keyword_score, 2),
            "semantic_match": round(semantic_score, 2)
        },
        "matched_skills": sorted(_unique_keep_order(matched_required + matched_preferred)),
        "missing_skills": sorted(_unique_keep_order(missing_required)),
        "strengths_weaknesses": {
            "strengths": strengths,
            "weaknesses": weaknesses
        },
        "recommendation": recommendation,
        "ai_summary": summary
    }


# Backward compatible function used by routes/analysis.py
def analyze_job_description(
    candidate_info: Dict[str, Any],
    job_requirements: Dict[str, Any],
    job_title: str = ""
) -> Dict[str, Any]:
    return analyze_candidate_job_match(candidate_info, job_requirements, job_title)


def generate_interview_questions(candidate_info, job_requirements, job_title: str):
    missing = job_requirements.get("required_skills", []) or []

    candidate_skills = candidate_info.get("skills", []) or []
    matched, missing = _skills_match(candidate_skills, missing)

    questions = [
        {
            "category": "Background",
            "question": f"Tell me about your experience related to {job_title}.",
            "reason": "Checks role fit."
        },
        {
            "category": "Projects",
            "question": "Which project best proves your skills for this position?",
            "reason": "Validates practical experience."
        }
    ]

    for skill in missing[:5]:
        questions.append({
            "category": "Skill Gap",
            "question": f"How comfortable are you with {skill}, and where have you used it?",
            "reason": "Checks a missing or unclear required skill."
        })

    return questions


def generate_skill_gap_analysis(candidate_info, job_requirements):
    candidate_skills = candidate_info.get("skills", []) or []
    required = job_requirements.get("required_skills", []) or []
    preferred = job_requirements.get("preferred_skills", []) or []

    matched_required, critical = _skills_match(candidate_skills, required)
    matched_preferred, nice = _skills_match(candidate_skills, preferred)

    readiness = 100 if not required else round((len(matched_required) / max(len(required), 1)) * 100, 2)

    return {
        "critical_gaps": critical,
        "nice_to_have_gaps": nice,
        "matched_required": matched_required,
        "matched_preferred": matched_preferred,
        "overall_readiness": readiness,
        "development_plan": "Focus first on missing required skills, then add preferred skills to improve ranking."
    }


def generate_resume_improvement_suggestions(resume_text: str, job_description: str):
    candidate = extract_candidate_info(resume_text)
    job = extract_job_requirements(job_description)

    matched, missing = _skills_match(
        candidate.get("skills", []),
        job.get("required_skills", [])
    )

    return {
        "overall_impression": "Resume can be improved by aligning skills, projects, and summary with the job description.",
        "suggestions": [
            {
                "section": "Skills",
                "issue": "Some required skills are missing or unclear.",
                "suggestion": "Add truthful matching skills from the job description in a clear Skills section."
            },
            {
                "section": "Projects",
                "issue": "Projects may not clearly show tools and results.",
                "suggestion": "Add bullet points showing tools used, your role, and the result."
            },
            {
                "section": "Summary",
                "issue": "Summary may be too generic.",
                "suggestion": "Mention the target role and strongest matching skills in 2–3 lines."
            }
        ],
        "keywords_to_add": missing[:12],
        "format_tips": [
            "Use clear section headings",
            "Keep bullet points short",
            "Put strongest skills near the top",
            "Use exact job keywords only if they are truthful"
        ]
    }