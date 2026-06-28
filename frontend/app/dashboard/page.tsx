'use client';

import { useEffect, useState } from 'react';
import {
  BarChart3,
  Play,
  Trophy,
  Star,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Loader2,
  ChevronDown,
  ChevronUp,
  Download,
  Trash2,
} from 'lucide-react';

import {
  getJobs,
  getResumes,
  runAnalysis,
  getAnalysisResults,
  deleteResume,
} from '@/lib/api';

import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar,
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Cell,
} from 'recharts';

const RECOMMENDATION_CONFIG: Record<string, { label: string; className: string; icon: any; color: string }> = {
  STRONG_MATCH: { label: 'Strong Match', className: 'badge-strong', icon: Trophy, color: '#34d399' },
  GOOD_MATCH: { label: 'Good Match', className: 'badge-good', icon: CheckCircle, color: '#38bdf8' },
  AVERAGE_MATCH: { label: 'Average Match', className: 'badge-potential', icon: TrendingUp, color: '#fbbf24' },
  POTENTIAL_MATCH: { label: 'Potential', className: 'badge-potential', icon: TrendingUp, color: '#fbbf24' },
  WEAK_MATCH: { label: 'Weak Match', className: 'badge-weak', icon: AlertTriangle, color: '#f87171' },
};

export default function DashboardPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [resumes, setResumes] = useState<any[]>([]);
  const [selectedJob, setSelectedJob] = useState<string>('');
  const [rankings, setRankings] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [deletingId, setDeletingId] = useState<string>('');
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [error, setError] = useState('');

  const loadInitialData = async () => {
    try {
      setLoading(true);
      const [j, r] = await Promise.all([getJobs(), getResumes()]);
      setJobs(j || []);
      setResumes(r || []);
    } catch (e: any) {
      setError(e.message || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadInitialData();
  }, []);

  useEffect(() => {
    if (selectedJob) {
      getAnalysisResults(selectedJob)
        .then((d) => setRankings(d.rankings || []))
        .catch(() => setRankings([]));
    } else {
      setRankings([]);
    }
  }, [selectedJob]);

  const handleRunAnalysis = async () => {
    if (!selectedJob) {
      setError('Please select a job posting');
      return;
    }

    setRunning(true);
    setError('');

    try {
      await runAnalysis({ job_id: selectedJob });
      const data = await getAnalysisResults(selectedJob);
      setRankings(data.rankings || []);
    } catch (e: any) {
      setError(e.message || 'Analysis failed');
    } finally {
      setRunning(false);
    }
  };

  const handleDeleteResume = async (resumeId: string) => {
    const ok = confirm('Are you sure you want to delete this resume?');

    if (!ok) return;

    try {
      setDeletingId(resumeId);
      setError('');

      await deleteResume(resumeId);

      setResumes((prev) => prev.filter((resume) => resume.id !== resumeId));
      setRankings((prev) => prev.filter((ranking) => ranking.resume_id !== resumeId));

      if (selectedJob) {
        const data = await getAnalysisResults(selectedJob);
        setRankings(data.rankings || []);
      }
    } catch (e: any) {
      setError(e.message || 'Failed to delete resume');
    } finally {
      setDeletingId('');
    }
  };

  const exportCSV = () => {
    const headers = [
      'Rank',
      'Candidate',
      'Overall Score',
      'Skills Match',
      'Experience',
      'Education',
      'Keywords',
      'Recommendation',
    ];

    const rows = rankings.map((r, i) => [
      i + 1,
      r.candidate_name,
      r.overall_score,
      r.score_breakdown?.skills_match,
      r.score_breakdown?.experience_match,
      r.score_breakdown?.education_match,
      r.score_breakdown?.keyword_match,
      r.recommendation,
    ]);

    const csv = [headers, ...rows]
      .map((row) => row.map((cell) => `"${String(cell ?? '').replace(/"/g, '""')}"`).join(','))
      .join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);

    const a = document.createElement('a');
    a.href = url;
    a.download = 'rankings.csv';
    a.click();

    URL.revokeObjectURL(url);
  };

  const scoreColor = (score: number) => {
    if (score >= 80) return '#34d399';
    if (score >= 65) return '#38bdf8';
    if (score >= 45) return '#fbbf24';
    return '#f87171';
  };

  if (loading) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <div className="card p-12 text-center text-slate-400">
          <Loader2 className="w-8 h-8 mx-auto mb-3 animate-spin" />
          Loading dashboard...
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Candidate Rankings</h1>
          <p className="text-slate-400 text-sm mt-0.5">Run AI analysis to rank candidates for a job</p>
        </div>

        {rankings.length > 0 && (
          <button className="btn-secondary text-sm" onClick={exportCSV}>
            <Download className="w-4 h-4" /> Export CSV
          </button>
        )}
      </div>

      {/* Controls */}
      <div className="card p-5">
        <div className="flex items-end gap-4">
          <div className="flex-1">
            <label className="label">Select Job Posting</label>
            <select className="input" value={selectedJob} onChange={(e) => setSelectedJob(e.target.value)}>
              <option value="">-- Choose a job --</option>
              {jobs.map((j) => (
                <option key={j.id} value={j.id}>
                  {j.title}
                  {j.company ? ` — ${j.company}` : ''}
                </option>
              ))}
            </select>
          </div>

          <div className="text-sm text-slate-400 bg-slate-800 px-3 py-2 rounded-lg">
            {resumes.length} resume{resumes.length !== 1 ? 's' : ''} available
          </div>

          <button className="btn-primary" onClick={handleRunAnalysis} disabled={running || !selectedJob}>
            {running ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" /> Analyzing…
              </>
            ) : (
              <>
                <Play className="w-4 h-4" /> Run Analysis
              </>
            )}
          </button>
        </div>

        {error && <p className="text-red-400 text-sm mt-2">{error}</p>}

        {running && (
          <div className="mt-3 p-3 bg-brand-900/20 border border-brand-900/50 rounded-lg text-sm text-brand-300">
            AI is scoring each candidate against job requirements. This may take a moment…
          </div>
        )}
      </div>

      {/* Uploaded Resumes */}
      <div className="card p-5">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-white">Uploaded Resumes</h2>
          <span className="text-xs text-slate-500">{resumes.length} total</span>
        </div>

        {resumes.length === 0 ? (
          <p className="text-sm text-slate-500">No resumes uploaded yet.</p>
        ) : (
          <div className="space-y-2">
            {resumes.map((resume) => (
              <div
                key={resume.id}
                className="flex items-center justify-between bg-slate-900/60 border border-slate-800 rounded-lg px-4 py-3"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-200 truncate">
                    {resume.candidate_info?.name || resume.candidate_name || resume.filename || 'Unknown Resume'}
                  </p>
                  <p className="text-xs text-slate-500 truncate">{resume.filename}</p>
                </div>

                <button
                  onClick={() => handleDeleteResume(resume.id)}
                  disabled={deletingId === resume.id}
                  className="text-red-400 hover:text-red-300 text-xs flex items-center gap-1 disabled:opacity-50"
                >
                  {deletingId === resume.id ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Deleting
                    </>
                  ) : (
                    <>
                      <Trash2 className="w-4 h-4" />
                      Delete
                    </>
                  )}
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Rankings */}
      {rankings.length > 0 && (
        <>
          <div className="card p-5">
            <h2 className="font-semibold text-white mb-4">Score Overview</h2>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart
                data={rankings.map((r) => ({
                  name: r.candidate_name?.split(' ')[0] || 'Unknown',
                  score: r.overall_score,
                }))}
                layout="vertical"
              >
                <XAxis type="number" domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 11 }} />
                <YAxis type="category" dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} width={80} />
                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', color: '#e2e8f0' }} />
                <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                  {rankings.map((r, i) => (
                    <Cell key={i} fill={scoreColor(r.overall_score)} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="space-y-3">
            {rankings.map((r, index) => {
              const rec = RECOMMENDATION_CONFIG[r.recommendation] || RECOMMENDATION_CONFIG.WEAK_MATCH;
              const isExpanded = expandedId === r.id;

              const radarData = [
                { subject: 'Skills', value: r.score_breakdown?.skills_match || 0 },
                { subject: 'Experience', value: r.score_breakdown?.experience_match || 0 },
                { subject: 'Education', value: r.score_breakdown?.education_match || 0 },
                { subject: 'Keywords', value: r.score_breakdown?.keyword_match || 0 },
              ];

              return (
                <div key={r.id} className="card overflow-hidden">
                  <div className="flex items-center gap-4 p-4">
                    <div
                      className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold shrink-0 ${
                        index === 0
                          ? 'bg-yellow-500/20 text-yellow-400'
                          : index === 1
                          ? 'bg-slate-500/20 text-slate-300'
                          : index === 2
                          ? 'bg-amber-800/20 text-amber-600'
                          : 'bg-slate-800 text-slate-500'
                      }`}
                    >
                      #{index + 1}
                    </div>

                    <div className="relative w-12 h-12 shrink-0">
                      <svg className="w-12 h-12 -rotate-90" viewBox="0 0 36 36">
                        <circle cx="18" cy="18" r="15.9" fill="none" stroke="#1e293b" strokeWidth="3" />
                        <circle
                          cx="18"
                          cy="18"
                          r="15.9"
                          fill="none"
                          stroke={rec.color}
                          strokeWidth="3"
                          strokeDasharray={`${r.overall_score} 100`}
                          strokeLinecap="round"
                        />
                      </svg>
                      <span className="absolute inset-0 flex items-center justify-center text-xs font-bold" style={{ color: rec.color }}>
                        {Math.round(r.overall_score)}
                      </span>
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="font-medium text-slate-200">{r.candidate_name || 'Unknown'}</p>
                        <span className={rec.className}>{rec.label}</span>
                      </div>
                      <p className="text-xs text-slate-500 mt-0.5 line-clamp-1">{r.ai_summary}</p>
                    </div>

                    <div className="hidden lg:grid grid-cols-2 gap-x-6 gap-y-1 text-xs w-52">
                      {[
                        { label: 'Skills', val: r.score_breakdown?.skills_match || 0 },
                        { label: 'Experience', val: r.score_breakdown?.experience_match || 0 },
                        { label: 'Education', val: r.score_breakdown?.education_match || 0 },
                        { label: 'Keywords', val: r.score_breakdown?.keyword_match || 0 },
                      ].map(({ label, val }) => (
                        <div key={label}>
                          <div className="flex justify-between text-slate-500 mb-0.5">
                            <span>{label}</span>
                            <span>{Math.round(val)}</span>
                          </div>
                          <div className="h-1 bg-slate-800 rounded-full overflow-hidden">
                            <div className="h-full rounded-full transition-all" style={{ width: `${val}%`, backgroundColor: scoreColor(val) }} />
                          </div>
                        </div>
                      ))}
                    </div>

                    <button onClick={() => setExpandedId(isExpanded ? null : r.id)} className="btn-secondary text-xs py-1.5 px-3 shrink-0">
                      {isExpanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                      Details
                    </button>
                  </div>

                  {isExpanded && (
                    <div className="border-t border-slate-800 p-5 bg-slate-900/50 animate-fade-in">
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div>
                          <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Score Breakdown</p>
                          <ResponsiveContainer width="100%" height={160}>
                            <RadarChart data={radarData}>
                              <PolarGrid stroke="#334155" />
                              <PolarAngleAxis dataKey="subject" tick={{ fill: '#64748b', fontSize: 10 }} />
                              <Radar dataKey="value" stroke={rec.color} fill={rec.color} fillOpacity={0.2} />
                            </RadarChart>
                          </ResponsiveContainer>
                        </div>

                        <div className="space-y-3">
                          <div>
                            <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Matched Skills</p>
                            <div className="flex flex-wrap gap-1">
                              {r.matched_skills?.map((s: string) => (
                                <span key={s} className="badge-strong text-xs">
                                  {s}
                                </span>
                              ))}
                              {!r.matched_skills?.length && <span className="text-slate-500 text-xs">None</span>}
                            </div>
                          </div>

                          <div>
                            <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Missing Skills</p>
                            <div className="flex flex-wrap gap-1">
                              {r.missing_skills?.map((s: string) => (
                                <span key={s} className="badge-weak text-xs">
                                  {s}
                                </span>
                              ))}
                              {!r.missing_skills?.length && <span className="text-slate-500 text-xs">None</span>}
                            </div>
                          </div>
                        </div>

                        <div className="space-y-3">
                          <div>
                            <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Strengths</p>
                            <ul className="space-y-1">
                              {r.strengths_weaknesses?.strengths?.map((s: string, i: number) => (
                                <li key={i} className="text-xs text-slate-400 flex items-start gap-1.5">
                                  <span className="text-emerald-500 mt-0.5">✓</span> {s}
                                </li>
                              ))}
                            </ul>
                          </div>

                          <div>
                            <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Areas to Improve</p>
                            <ul className="space-y-1">
                              {r.strengths_weaknesses?.weaknesses?.map((w: string, i: number) => (
                                <li key={i} className="text-xs text-slate-400 flex items-start gap-1.5">
                                  <span className="text-red-400 mt-0.5">✗</span> {w}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>

                      {r.ai_summary && (
                        <div className="mt-4 p-3 bg-brand-900/20 border border-brand-900/50 rounded-lg">
                          <p className="text-xs text-slate-500 mb-1">AI Recommendation</p>
                          <p className="text-sm text-slate-300">{r.ai_summary}</p>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </>
      )}

      {selectedJob && rankings.length === 0 && !running && (
        <div className="card p-12 text-center text-slate-500">
          <BarChart3 className="w-12 h-12 mx-auto mb-3 opacity-30" />
          <p className="font-medium text-slate-400">No analysis yet for this job</p>
          <p className="text-sm mt-1">Click "Run Analysis" to score all candidates</p>
        </div>
      )}
    </div>
  );
}