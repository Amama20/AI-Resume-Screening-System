# Model Documentation

## Overview

RecruitAI uses a custom local AI/NLP engine to automate resume screening and candidate ranking. The system works entirely offline and does not require OpenAI, Claude, Gemini, or any other paid AI service.

The engine extracts structured information from resumes and job descriptions, compares candidates against job requirements, and generates explainable ranking results.

---

# AI Pipeline

The complete workflow is shown below:

```
PDF Resume
      │
      ▼
PDF Text Extraction
(pdfplumber)
      │
      ▼
Resume Information Extraction
(Name, Email, Phone, Skills, Education,
Experience, Certifications, Projects)
      │
      ▼
Structured Candidate Profile
      │
      ▼
Job Description Analysis
      │
      ▼
Requirement Extraction
(Skills, Experience, Education, Keywords)
      │
      ▼
Candidate Matching Engine
      │
      ▼
Weighted Score Calculation
      │
      ▼
Candidate Ranking
      │
      ▼
Recommendations & Explainable Results
```

---

# Resume Information Extraction

The parser automatically extracts the following information:

* Candidate Name
* Email Address
* Phone Number
* Location (when available)
* Skills
* Education
* Work Experience
* Certifications
* Projects
* Professional Summary
* Estimated Years of Experience

The extraction process combines:

* PDF text extraction
* Regular expressions
* Section detection
* Dynamic skill extraction
* Keyword identification

---

# Job Description Analysis

The job parser extracts:

* Required Skills
* Preferred Skills
* Experience Requirements
* Education Requirements
* Responsibilities
* Important Keywords

The parser accepts job descriptions in different formats and converts them into a structured format used by the ranking engine.

---

# Candidate Matching Engine

Each candidate is evaluated using multiple criteria rather than relying on simple keyword matching.

The engine performs:

* Dynamic skill comparison
* Keyword similarity analysis
* Experience evaluation
* Education evaluation
* Semantic text similarity
* Recommendation generation

The matching process also identifies:

* Matched Skills
* Missing Skills
* Candidate Strengths
* Candidate Weaknesses

---

# Scoring Methodology

The overall candidate score is calculated using the following weighted formula.

| Component           | Weight |
| ------------------- | ------ |
| Skills Match        | 35%    |
| Semantic Similarity | 25%    |
| Experience Match    | 15%    |
| Education Match     | 10%    |
| Keyword Match       | 15%    |

The final score is normalized to a value between **0 and 100**.

---

# Recommendation Levels

| Score    | Recommendation |
| -------- | -------------- |
| 80–100   | STRONG_MATCH   |
| 60–79    | GOOD_MATCH     |
| 40–59    | AVERAGE_MATCH  |
| Below 40 | WEAK_MATCH     |

---

# Explainable AI Output

Each ranking contains complete reasoning behind the generated score.

The output includes:

* Overall Score
* Skills Match Score
* Experience Score
* Education Score
* Keyword Score
* Semantic Similarity Score
* Matched Skills
* Missing Skills
* Candidate Strengths
* Candidate Weaknesses
* AI Recommendation
* Candidate Summary

This allows recruiters to understand why a candidate received a particular score.

---

# Dynamic Skill Extraction

Unlike traditional ATS systems that rely only on predefined skill dictionaries, RecruitAI combines:

* Skills section extraction
* Keyword detection
* Phrase normalization
* Synonym matching
* Dynamic parsing of resume content

This approach improves compatibility with resumes that use different terminology for similar technologies or tools.

---

# Strengths of the Model

* Fully offline processing
* No paid AI services required
* Fast candidate ranking
* Explainable scoring
* Modular architecture
* Easy to extend with additional skills or extraction rules
* Supports multiple PDF resumes
* Produces structured recruiter-friendly output

---

# Current Limitations

The current engine is designed for internship demonstration and educational purposes.

Some limitations include:

* Semantic similarity is rule-based rather than embedding-based.
* OCR is not included for scanned image PDFs.
* Resume formatting can affect extraction quality.
* Synonym coverage is limited to built-in normalization rules.
* Final hiring decisions should always involve human review.

---

# Future Improvements

Possible future enhancements include:

* Sentence Transformer embeddings
* spaCy Named Entity Recognition
* OCR support using Tesseract
* Skill ontology integration
* Machine Learning based ranking
* Large Language Model integration
* Recruiter feedback learning
* Candidate recommendation history
* Multi-language resume support

---

# Conclusion

RecruitAI demonstrates a complete AI-assisted resume screening workflow using a custom local NLP engine. The system automatically extracts candidate information, analyzes job descriptions, evaluates candidate suitability, generates explainable rankings, and assists recruiters in making faster and more informed hiring decisions.
