'use client';
import { useEffect, useState } from 'react';
import { Briefcase, Plus, Trash2, ChevronDown, ChevronUp, Loader2, CheckCircle } from 'lucide-react';
import { createJob, getJobs, deleteJob } from '@/lib/api';

export default function JobsPage() {
  const [jobs, setJobs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [form, setForm] = useState({ title: '', company: '', description: '' });
  const [error, setError] = useState('');

  const fetchJobs = async () => {
    try {
      const data = await getJobs();
      setJobs(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchJobs(); }, []);

  const handleCreate = async () => {
    if (!form.title || !form.description) { setError('Title and description are required'); return; }
    setCreating(true);
    setError('');
    try {
      await createJob(form);
      setForm({ title: '', company: '', description: '' });
      setShowForm(false);
      await fetchJobs();
    } catch (e: any) {
      setError(e.message);
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this job posting?')) return;
    try {
      await deleteJob(id);
      setJobs(j => j.filter(x => x.id !== id));
    } catch (e: any) { alert(e.message); }
  };

  return (
    <div className="p-6 max-w-5xl mx-auto space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Job Postings</h1>
          <p className="text-slate-400 text-sm mt-0.5">AI extracts requirements from job descriptions automatically</p>
        </div>
        <button className="btn-primary text-sm" onClick={() => setShowForm(!showForm)}>
          <Plus className="w-4 h-4" /> Add Job Posting
        </button>
      </div>

      {showForm && (
        <div className="card p-5 border-brand-900/50 animate-slide-up">
          <h2 className="font-semibold text-white mb-4">New Job Posting</h2>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Job Title *</label>
                <input className="input" placeholder="e.g. Senior React Developer" value={form.title}
                  onChange={e => setForm(f => ({ ...f, title: e.target.value }))} />
              </div>
              <div>
                <label className="label">Company</label>
                <input className="input" placeholder="Company name" value={form.company}
                  onChange={e => setForm(f => ({ ...f, company: e.target.value }))} />
              </div>
            </div>
            <div>
              <label className="label">Job Description *</label>
              <textarea
                className="input min-h-48 resize-y font-mono text-sm"
                placeholder="Paste the full job description here. AI will extract required skills, experience, qualifications, and keywords..."
                value={form.description}
                onChange={e => setForm(f => ({ ...f, description: e.target.value }))}
              />
            </div>
            {error && <p className="text-red-400 text-sm">{error}</p>}
            <div className="flex gap-2">
              <button className="btn-primary" onClick={handleCreate} disabled={creating}>
                {creating ? <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing…</> : <><CheckCircle className="w-4 h-4" /> Create & Analyze</>}
              </button>
              <button className="btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </div>
        </div>
      )}

      <div>
        <h2 className="font-semibold text-white mb-3">All Job Postings ({jobs.length})</h2>
        {loading ? (
          <div className="space-y-2">
            {[1,2,3].map(i => <div key={i} className="h-16 bg-slate-800 rounded-lg animate-pulse" />)}
          </div>
        ) : jobs.length === 0 ? (
          <div className="card p-8 text-center text-slate-500">
            <Briefcase className="w-10 h-10 mx-auto mb-2 opacity-30" />
            <p>No job postings yet</p>
          </div>
        ) : (
          <div className="space-y-2">
            {jobs.map((j) => (
              <div key={j.id} className="card overflow-hidden">
                <div className="flex items-center gap-4 p-4">
                  <div className="w-10 h-10 bg-purple-900/40 rounded-lg flex items-center justify-center shrink-0">
                    <Briefcase className="w-5 h-5 text-purple-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-slate-200">{j.title}</p>
                    <p className="text-xs text-slate-500">{j.company || 'No company'} • Created {new Date(j.created_at).toLocaleDateString()}</p>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-slate-500">
                    <span className="bg-slate-800 px-2 py-1 rounded">{j.requirements?.required_skills?.length || 0} required skills</span>
                    <span className="bg-slate-800 px-2 py-1 rounded">{j.requirements?.required_experience_years || 0}y exp</span>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <button onClick={() => setExpandedId(expandedId === j.id ? null : j.id)} className="btn-secondary text-xs py-1.5 px-3">
                      {expandedId === j.id ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                      Details
                    </button>
                    <button onClick={() => handleDelete(j.id)} className="btn-danger text-xs py-1.5 px-3">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                {expandedId === j.id && (
                  <div className="border-t border-slate-800 p-4 bg-slate-900/50 animate-fade-in">
                    <div className="grid grid-cols-3 gap-6">
                      <div>
                        <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Required Skills</p>
                        <div className="flex flex-wrap gap-1">
                          {j.requirements?.required_skills?.map((s: string) => (
                            <span key={s} className="bg-red-900/30 text-red-300 border border-red-900/50 text-xs px-2 py-0.5 rounded">{s}</span>
                          )) || <span className="text-slate-500 text-sm">None specified</span>}
                        </div>
                      </div>
                      <div>
                        <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Preferred Skills</p>
                        <div className="flex flex-wrap gap-1">
                          {j.requirements?.preferred_skills?.map((s: string) => (
                            <span key={s} className="bg-amber-900/30 text-amber-300 border border-amber-900/50 text-xs px-2 py-0.5 rounded">{s}</span>
                          )) || <span className="text-slate-500 text-sm">None specified</span>}
                        </div>
                      </div>
                      <div>
                        <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Keywords</p>
                        <div className="flex flex-wrap gap-1">
                          {j.requirements?.keywords?.slice(0, 10).map((k: string) => (
                            <span key={k} className="bg-slate-800 text-slate-400 text-xs px-2 py-0.5 rounded">{k}</span>
                          ))}
                        </div>
                      </div>
                    </div>
                    {j.requirements?.responsibilities?.length > 0 && (
                      <div className="mt-4">
                        <p className="text-xs text-slate-500 uppercase tracking-wide mb-2">Key Responsibilities</p>
                        <ul className="space-y-1">
                          {j.requirements.responsibilities.slice(0, 5).map((r: string, i: number) => (
                            <li key={i} className="text-sm text-slate-400 flex items-start gap-2">
                              <span className="text-brand-500 mt-0.5">•</span> {r}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
