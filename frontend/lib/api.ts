const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";


// =======================
// RESUMES
// =======================

export const uploadResumes = async (formData: FormData) => {
  const res = await fetch(`${API}/api/resumes/upload`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed to upload resumes");
  }

  return res.json();
};

export const getResumes = async () => {
  const res = await fetch(`${API}/api/resumes`);

  if (!res.ok) {
    throw new Error("Failed to fetch resumes");
  }

  return res.json();
};

export const deleteResume = async (resumeId: string) => {
  const res = await fetch(`${API}/api/resumes/${resumeId}`, {
    method: "DELETE",
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed to delete resume");
  }

  return res.json();
};


// =======================
// JOBS
// =======================

export const getJobs = async () => {
  const res = await fetch(`${API}/api/jobs`);

  if (!res.ok) {
    throw new Error("Failed to fetch jobs");
  }

  return res.json();
};

export const createJob = async (jobData: any) => {
  const res = await fetch(`${API}/api/jobs`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(jobData),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed to create job");
  }

  return res.json();
};

export const deleteJob = async (jobId: string) => {
  const res = await fetch(`${API}/api/jobs/${jobId}`, {
    method: "DELETE",
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed to delete job");
  }

  return res.json();
};


// =======================
// ANALYSIS
// =======================

export const runAnalysis = async (data: {
  job_id: string;
  resume_ids?: string[];
}) => {
  const res = await fetch(`${API}/api/analysis/run`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Analysis failed");
  }

  return res.json();
};

export const getAnalysisResults = async (jobId: string) => {
  const res = await fetch(`${API}/api/analysis/results/${jobId}`);

  if (!res.ok) {
    throw new Error("Failed to fetch analysis results");
  }

  return res.json();
};


// =======================
// STATS
// =======================

export const getStats = async () => {
  const res = await fetch(`${API}/api/resumes/stats/overview`);

  if (!res.ok) {
    throw new Error("Failed to fetch stats");
  }

  return res.json();
};


// =======================
// CANDIDATE AI TOOLS
// =======================

export const getInterviewQuestions = async (resumeId: string, jobId: string) => {
  const res = await fetch(`${API}/api/candidates/${resumeId}/interview-questions/${jobId}`);

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed interview questions");
  }

  return res.json();
};

export const getSkillGap = async (resumeId: string, jobId: string) => {
  const res = await fetch(`${API}/api/candidates/${resumeId}/skill-gap/${jobId}`);

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed skill gap");
  }

  return res.json();
};

export const getImprovementSuggestions = async (resumeId: string, jobId: string) => {
  const res = await fetch(`${API}/api/candidates/${resumeId}/improvement-suggestions/${jobId}`);

  if (!res.ok) {
    const error = await res.text();
    throw new Error(error || "Failed improvement suggestions");
  }

  return res.json();
};