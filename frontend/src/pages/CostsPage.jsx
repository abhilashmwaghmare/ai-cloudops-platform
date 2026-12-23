import { useEffect, useState } from 'react';
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
} from 'recharts';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

const COLORS = ['#f97316', '#3b82f6', '#10b981', '#a855f7', '#eab308'];

export default function CostsPage() {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin' || user?.role === 'engineer';
  const [summary, setSummary] = useState(null);
  const [trends, setTrends] = useState([]);
  const [history, setHistory] = useState([]);
  const [optForm, setOptForm] = useState({ resource_id: '', action_taken: '', after_monthly_cost: '' });
  const [msg, setMsg] = useState('');

  const load = () => {
    Promise.all([
      api.get('/costs/summary'),
      api.get('/costs/trends'),
      api.get('/costs/history'),
    ]).then(([s, t, h]) => {
      setSummary(s.data);
      setTrends(t.data.items || []);
      setHistory(h.data.items || []);
    });
  };

  useEffect(() => {
    load();
  }, []);

  const recordOpt = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post('/costs/optimize/record', {
        resource_id: Number(optForm.resource_id),
        action_taken: optForm.action_taken,
        after_monthly_cost: Number(optForm.after_monthly_cost),
        status: 'simulated_applied',
      });
      setMsg(`Optimization logged. Estimated savings: $${res.data.monthly_savings.toFixed(2)}/mo.`);
      setOptForm({ resource_id: '', action_taken: '', after_monthly_cost: '' });
      load();
    } catch (err) {
      setMsg(err.response?.data?.detail || 'Failed to record optimization.');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Cloud Cost Analysis</h1>
        <p className="text-sm text-amber-600 dark:text-amber-400">
          {summary?.disclaimer || 'Estimated costs from configurable pricing catalog — NOT live AWS billing.'}
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card">
          <div className="text-xs text-slate-500">Current Est. Monthly Cost</div>
          <div className="mt-1 text-2xl font-bold">${summary?.total_estimated_monthly_cost?.toFixed(2) ?? '0.00'}</div>
        </div>
        <div className="card">
          <div className="text-xs text-slate-500">Potential Monthly Savings</div>
          <div className="mt-1 text-2xl font-bold text-emerald-600">${summary?.potential_monthly_savings?.toFixed(2) ?? '0.00'}</div>
        </div>
        <div className="card">
          <div className="text-xs text-slate-500">Projected Optimized Spend</div>
          <div className="mt-1 text-2xl font-bold text-brand-600">${summary?.optimized_monthly_cost?.toFixed(2) ?? '0.00'}</div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-4 text-sm font-semibold">Cost Trend (USD / Month)</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="estimated_cost" stroke="#ea580c" fill="#fed7aa" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="mb-4 text-sm font-semibold">Spend by Environment</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={summary?.by_environment || []} dataKey="cost" nameKey="environment" outerRadius={90} label>
                  {(summary?.by_environment || []).map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="mb-3 text-sm font-semibold">Idle & Underutilized Resources</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800">
                <th className="py-2 pr-4">Resource</th>
                <th className="py-2 pr-4">Instance</th>
                <th className="py-2 pr-4">CPU</th>
                <th className="py-2 pr-4">Est. Cost</th>
                <th className="py-2 pr-4">Est. Savings</th>
                <th className="py-2">Suggestion</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {(summary?.idle_resources || []).map((r) => (
                <tr key={r.id}>
                  <td className="py-2.5 pr-4 font-medium">{r.name}</td>
                  <td className="py-2.5 pr-4">{r.instance_type}</td>
                  <td className="py-2.5 pr-4">{r.cpu_utilization}%</td>
                  <td className="py-2.5 pr-4">${r.estimated_monthly_cost.toFixed(2)}</td>
                  <td className="py-2.5 pr-4 font-semibold text-emerald-600">${r.potential_monthly_savings.toFixed(2)}</td>
                  <td className="py-2.5 text-xs text-slate-600 dark:text-slate-400">{r.suggestion}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card space-y-4">
        <h2 className="text-sm font-semibold">Optimization History</h2>
        {msg && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-700">
            {msg}
          </div>
        )}
        {canEdit && (summary?.idle_resources?.length || 0) > 0 && (
          <form onSubmit={recordOpt} className="grid gap-3 rounded-lg bg-slate-50 p-3 dark:bg-slate-800/50 sm:grid-cols-4">
            <select
              className="input-field text-xs"
              required
              value={optForm.resource_id}
              onChange={(e) => setOptForm({ ...optForm, resource_id: e.target.value })}
            >
              <option value="">Select Resource...</option>
              {summary.idle_resources.map((r) => (
                <option key={r.id} value={r.id}>{r.name}</option>
              ))}
            </select>
            <input
              className="input-field text-xs"
              required
              placeholder="Action (e.g. Rightsize to m5.xlarge)"
              value={optForm.action_taken}
              onChange={(e) => setOptForm({ ...optForm, action_taken: e.target.value })}
            />
            <input
              className="input-field text-xs"
              type="number"
              min="0"
              step="0.01"
              required
              placeholder="New Est. Cost/Mo ($)"
              value={optForm.after_monthly_cost}
              onChange={(e) => setOptForm({ ...optForm, after_monthly_cost: e.target.value })}
            />
            <button type="submit" className="btn-primary text-xs">Log Optimization</button>
          </form>
        )}
        <div className="space-y-2">
          {history.map((h) => (
            <div key={h.id} className="flex flex-wrap items-center justify-between rounded-lg border border-slate-200 p-3 text-xs dark:border-slate-800">
              <div>
                <div className="font-semibold">{h.resource_name}: {h.action_taken}</div>
                <div className="text-slate-500">Before ${h.before_monthly_cost.toFixed(2)} → After ${h.after_monthly_cost.toFixed(2)}</div>
              </div>
              <span className="font-bold text-emerald-600">Saved ${h.monthly_savings.toFixed(2)}/mo</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
