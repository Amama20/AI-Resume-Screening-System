'use client';

import { useEffect, useState } from 'react';
import { Users, MessageSquare, TrendingUp, FileEdit, Loader2 } from 'lucide-react';
import { getJobs, getResumes, runAnalysis } from '@/lib/api';

export default function CandidatesPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [resumes, setResumes] = useState<any[]>([]);
  const [selectedJob, setSelectedJob] = useState('');
  const [selectedResume, setSelectedResume] = useState('');
  const [activeTab, setActiveTab] = useState<'questions' | 'gap' | 'suggestions'>('questions');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([getJobs(), getResumes()]).then(([j, r]) => {
      setJobs(j);
      setResumes(r);
    });
  }, []);

  const handleFetch = async () => {
    if (!selectedJob || !selectedResume) {
      setError('Please select both a job and a candidate');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await runAnalysis({
        job_id: selectedJob,
        resume_ids: [selectedResume]
      });

      setResult(data);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const candidateName =
    resumes.find(r => r.id === selectedResume)?.candidate_info?.name || 'Candidate';

  const jobName =
    jobs.find(j => j.id === selectedJob)?.title || 'Job';

  return (
    <div className="p-6 max-w-5xl mx-auto space-y-6">

      <div>
        <h1 className="text-2xl font-bold">Candidate Tools</h1>
        <p className="text-gray-500 text-sm">AI-powered analysis system</p>
      </div>

      {/* SELECTORS */}
      <div className="border p-4 rounded-lg space-y-4 black">

        <div className="grid grid-cols-2 gap-4">

          <select
            className="border p-2 rounded"
            value={selectedResume}
            onChange={(e) => setSelectedResume(e.target.value)}
          >
            <option value="">Select Candidate</option>
            {resumes.map(r => (
              <option key={r.id} value={r.id}>
                {r.candidate_info?.name || r.filename}
              </option>
            ))}
          </select>

          <select
            className="border p-2 rounded"
            value={selectedJob}
            onChange={(e) => setSelectedJob(e.target.value)}
          >
            <option value="">Select Job</option>
            {jobs.map(j => (
              <option key={j.id} value={j.id}>
                {j.title}
              </option>
            ))}
          </select>

        </div>

        <button
          onClick={handleFetch}
          disabled={loading}
          className="bg-blue-600 text-white px-4 py-2 rounded"
        >
          {loading ? 'Analyzing...' : 'Run Analysis'}
        </button>

        {error && <p className="text-red-500 text-sm">{error}</p>}
      </div>

      {/* RESULTS */}
      {result && (
        <div className="border p-4 rounded-lg space-y-4">

          <p className="text-sm text-gray-500">
            {candidateName} × {jobName}
          </p>

          {/* SCORE */}
          <div>
            <h2 className="font-semibold">Overall Score</h2>
            <p className="text-2xl font-bold text-green-600">
              {result.results?.[0]?.overall_score ?? 0}
            </p>
          </div>

          {/* MATCHED SKILLS */}
          <div>
            <h3 className="font-semibold">Matched Skills</h3>
            <div className="flex gap-2 flex-wrap">
              {result.results?.[0]?.matched_skills?.map((s: string, i: number) => (
                <span key={i} className="bg-green-100 px-2 py-1 rounded text-sm">
                  {s}
                </span>
              ))}
            </div>
          </div>

          {/* MISSING SKILLS */}
          <div>
            <h3 className="font-semibold">Missing Skills</h3>
            <div className="flex gap-2 flex-wrap">
              {result.results?.[0]?.missing_skills?.map((s: string, i: number) => (
                <span key={i} className="bg-red-100 px-2 py-1 rounded text-sm">
                  {s}
                </span>
              ))}
            </div>
          </div>

          {/* SUMMARY */}
          <div>
            <h3 className="font-semibold">AI Summary</h3>
            <p className="text-gray-600">
              {result.results?.[0]?.ai_summary}
            </p>
          </div>

        </div>
      )}

    </div>
  );
}