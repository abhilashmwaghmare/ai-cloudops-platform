import { useEffect, useState } from 'react';
import { Sparkles, CheckCircle2, XCircle } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function RecommendationsPage() {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin' || user?.role === 'engineer';
  const [items, setItems] = useState([]);
  const [running, setRunning] = useState(false);
  const [notice, setNotice] = useState('');

  const load = async () => {
    const res = await api.get('/ai/recommendations');
    setItems(res.data.items || []);
  };

  useEffect(() => {
    load();
  }, []);

  const runAnalysis = async () => {
    setRunning(true);
    setNotice('');
    try {
      const res = await api.post('/ai/analyze');
      setNotice(`Analysis complete via ${res.data.engine_used}. Generated ${res.data.new_recommendations} new recommendation(s).`);
      load();
    } catch (err) {
      setNotice(err.response?.data?.detail || 'Failed to run analysis.');
    } finally {
      setRunning(false);
    }
  };

  const updateStatus = async (id, status) => {
    await api.put(`/ai/recommendations/${id}`, { status });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">AI Recommendations</h1>
          <p className="text-sm text-slate-500">
            Powered by local Ollama LLM with automatic rule-based fallback. Advisory only — never modifies cloud resources automatically.
          </p>
        </div>
        {canEdit && (
          <button onClick={runAnalysis} disabled={running} className="btn-primary">
            <Sparkles className="h-4 w-4" />
            {running ? 'Analyzing...' : 'Run AI Analysis'}
          </button>
        )}
      </div>

      {notice && (
        <div className="rounded-lg border border-brand-200 bg-brand-50 px-4 py-2.5 text-sm text-brand-800 dark:border-brand-900 dark:bg-brand-950/50 dark:text-brand-200">
          {notice}
        </div>
      )}

      <div className="grid gap-4">
        {items.map((r) => (
          <div key={r.id} className="card space-y-3">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase ${
                    r.severity === 'high' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700'
                  }`}>
                    {r.severity}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium uppercase dark:bg-slate-800">
                    {r.category}
                  </span>
                  <span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-[11px] font-medium text-purple-700">
                    {r.engine_used}
                  </span>
                </div>
                <h3 className="mt-2 text-base font-bold text-slate-900 dark:text-white">{r.title}</h3>
                <p className="text-xs text-slate-500">Resource: {r.resource_name} ({r.instance_type || 'n/a'})</p>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold text-emerald-600">
                  Save ${r.estimated_monthly_savings.toFixed(2)}/mo
                </div>
                <span className="text-[11px] uppercase text-slate-500">Status: {r.status}</span>
              </div>
            </div>

            <p className="text-sm text-slate-700 dark:text-slate-300">{r.explanation}</p>
            <div className="rounded-lg bg-slate-50 p-3 text-xs text-slate-700 dark:bg-slate-800/60 dark:text-slate-300">
              <span className="font-semibold">Recommended Action: </span>{r.recommended_action}
            </div>

            {canEdit && r.status === 'open' && (
              <div className="flex gap-2">
                <button onClick={() => updateStatus(r.id, 'accepted')} className="btn-primary text-xs px-3 py-1.5">
                  <CheckCircle2 className="h-3.5 w-3.5" /> Accept
                </button>
                <button onClick={() => updateStatus(r.id, 'dismissed')} className="btn-secondary text-xs px-3 py-1.5">
                  <XCircle className="h-3.5 w-3.5" /> Dismiss
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
