'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { Upload, Briefcase, Users, BarChart3, ArrowRight, Brain, TrendingUp, CheckCircle } from 'lucide-react';
import { getStats, getResumes, getJobs } from '@/lib/api';

export default function HomePage() {
  const [stats, setStats] = useState({ total_resumes: 0, total_jobs: 0, total_analyses: 0 });
  const [recentResumes, setRecentResumes] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getStats(), getResumes(), getJobs()])
      .then(([s, r, j]) => {
        setStats(s);
        setRecentResumes(r.slice(0, 5));
        setJobs(j.slice(0, 3));
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statCards = [
    { label: 'Resumes Uploaded', value: stats.total_resumes, icon: Upload, color: 'text-brand-400', bg: 'bg-brand-900/30', href: '/upload' },
    { label: 'Active Job Postings', value: stats.total_jobs, icon: Briefcase, color: 'text-purple-400', bg: 'bg-purple-900/30', href: '/job-descriptions' },
    { label: 'Analyses Run', value: stats.total_analyses, icon: BarChart3, color: 'text-emerald-400', bg: 'bg-emerald-900/30', href: '/dashboard' },
  ];

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Overview</h1>
          <p className="text-slate-400 text-sm mt-0.5">AI-powered resume screening at a glance</p>
        </div>
        <Link href="/upload" className="btn-primary text-sm">
          <Upload className="w-4 h-4" /> Upload Resumes
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        {statCards.map(({ label, value, icon: Icon, color, bg, href }) => (
          <Link key={label} href={href} className="card p-5 hover:border-slate-700 transition-colors group">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-slate-400 text-sm">{label}</p>
                <p className="text-3xl font-bold text-white mt-1">{loading ? '—' : value}</p>
              </div>
              <div className={`${bg} p-2.5 rounded-lg`}>
                <Icon className={`w-5 h-5 ${color}`} />
              </div>
            </div>
            <div className="flex items-center gap-1 mt-3 text-xs text-slate-500 group-hover:text-slate-400">
              View details <ArrowRight className="w-3 h-3" />
            </div>
          </Link>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-4">
        {/* Recent Resumes */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-white">Recent Resumes</h2>
            <Link href="/upload" className="text-xs text-brand-400 hover:text-brand-300">View all →</Link>
          </div>
          {loading ? (
            <div className="space-y-3">
              {[1,2,3].map(i => <div key={i} className="h-12 bg-slate-800 rounded-lg animate-pulse" />)}
            </div>
          ) : recentResumes.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              <Upload className="w-8 h-8 mx-auto mb-2 opacity-30" />
              <p className="text-sm">No resumes yet</p>
              <Link href="/upload" className="text-xs text-brand-400 mt-1 inline-block">Upload your first →</Link>
            </div>
          ) : (
            <div className="space-y-2">
              {recentResumes.map((r) => (
                <div key={r.id} className="flex items-center gap-3 p-3 bg-slate-800/50 rounded-lg">
                  <div className="w-8 h-8 bg-brand-900/50 rounded-full flex items-center justify-center shrink-0">
                    <Users className="w-4 h-4 text-brand-400" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-slate-200 truncate">
                      {r.candidate_info?.name || 'Unknown Candidate'}
                    </p>
                    <p className="text-xs text-slate-500 truncate">{r.filename}</p>
                  </div>
                  <CheckCircle className="w-4 h-4 text-emerald-500 shrink-0 ml-auto" />
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Active Jobs */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-white">Job Postings</h2>
            <Link href="/job-descriptions" className="text-xs text-brand-400 hover:text-brand-300">View all →</Link>
          </div>
          {loading ? (
            <div className="space-y-3">
              {[1,2,3].map(i => <div key={i} className="h-12 bg-slate-800 rounded-lg animate-pulse" />)}
            </div>
          ) : jobs.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              <Briefcase className="w-8 h-8 mx-auto mb-2 opacity-30" />
              <p className="text-sm">No job postings yet</p>
              <Link href="/job-descriptions" className="text-xs text-brand-400 mt-1 inline-block">Add one →</Link>
            </div>
          ) : (
            <div className="space-y-2">
              {jobs.map((j) => (
                <div key={j.id} className="p-3 bg-slate-800/50 rounded-lg">
                  <p className="text-sm font-medium text-slate-200">{j.title}</p>
                  <p className="text-xs text-slate-500">{j.company || 'No company'} • {j.requirements?.required_skills?.length || 0} required skills</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Quick Start */}
      <div className="card p-5 border-brand-900/50 bg-gradient-to-r from-brand-950/50 to-slate-900">
        <div className="flex items-center gap-3 mb-3">
          <Brain className="w-5 h-5 text-brand-400" />
          <h2 className="font-semibold text-white">Quick Start Guide</h2>
        </div>
        <div className="grid grid-cols-3 gap-4">
          {[
            { step: '01', title: 'Upload Resumes', desc: 'Upload PDF resumes. AI extracts all candidate information automatically.', href: '/upload' },
            { step: '02', title: 'Create Job Posting', desc: 'Paste a job description. AI identifies required skills and qualifications.', href: '/job-descriptions' },
            { step: '03', title: 'Run Analysis', desc: 'AI matches candidates to jobs and generates ranked shortlists with scores.', href: '/dashboard' },
          ].map(({ step, title, desc, href }) => (
            <Link key={step} href={href} className="flex flex-col gap-2 p-4 bg-slate-900/60 rounded-lg hover:bg-slate-800/60 transition-colors">
              <span className="text-brand-500 font-mono text-xs font-bold">{step}</span>
              <p className="font-medium text-white text-sm">{title}</p>
              <p className="text-xs text-slate-400">{desc}</p>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
