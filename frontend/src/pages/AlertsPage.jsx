import { useEffect, useState } from 'react';
import { Bell, CheckCircle, RefreshCw } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function AlertsPage() {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin' || user?.role === 'engineer';
  const [alerts, setAlerts] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [notice, setNotice] = useState('');

  const load = async () => {
    const params = statusFilter ? { status: statusFilter } : {};
    const res = await api.get('/alerts', { params });
    setAlerts(res.data.items || []);
  };

  useEffect(() => {
    load();
  }, [statusFilter]);

  const evaluate = async () => {
    const res = await api.post('/alerts/evaluate');
    setNotice(`Threshold evaluation completed. Created ${res.data.alerts_created} new alert(s).`);
    load();
  };

  const updateStatus = async (id, status) => {
    await api.put(`/alerts/${id}`, { status });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Alerts & Incident History</h1>
          <p className="text-sm text-slate-500">Threshold breaches, anomalies, and resolution workflow</p>
        </div>
        <div className="flex gap-2">
          <select className="input-field w-40" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="active">Active</option>
            <option value="acknowledged">Acknowledged</option>
            <option value="resolved">Resolved</option>
          </select>
          {canEdit && (
            <button onClick={evaluate} className="btn-primary">
              <RefreshCw className="h-4 w-4" /> Evaluate Thresholds
            </button>
          )}
        </div>
      </div>

      {notice && (
        <div className="rounded-lg border border-brand-200 bg-brand-50 px-4 py-2.5 text-sm text-brand-800 dark:border-brand-900 dark:bg-brand-950/50 dark:text-brand-200">
          {notice}
        </div>
      )}

      <div className="space-y-3">
        {alerts.length === 0 ? (
          <div className="card text-sm text-slate-500">No alerts match the selected filter.</div>
        ) : (
          alerts.map((a) => (
            <div key={a.id} className="card flex flex-wrap items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <Bell className={`h-4 w-4 ${a.severity === 'critical' ? 'text-red-600' : 'text-amber-500'}`} />
                  <span className="font-semibold text-sm">{a.resource_name}</span>
                  <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] uppercase dark:bg-slate-800">
                    {a.metric_name}
                  </span>
                  <span className={`rounded-full px-2 py-0.5 text-[11px] font-semibold uppercase ${
                    a.status === 'resolved'
                      ? 'bg-emerald-100 text-emerald-700'
                      : a.status === 'acknowledged'
                      ? 'bg-blue-100 text-blue-700'
                      : 'bg-red-100 text-red-700'
                  }`}>
                    {a.status}
                  </span>
                </div>
                <p className="text-sm text-slate-700 dark:text-slate-300">{a.message}</p>
                <p className="text-xs text-slate-400">
                  Observed: {a.observed_value}% · Threshold: {a.threshold_value}% · Triggered: {new Date(a.triggered_at).toLocaleString()}
                </p>
              </div>
              {canEdit && a.status !== 'resolved' && (
                <div className="flex gap-2">
                  {a.status === 'active' && (
                    <button onClick={() => updateStatus(a.id, 'acknowledged')} className="btn-secondary text-xs px-3 py-1.5">
                      Acknowledge
                    </button>
                  )}
                  <button onClick={() => updateStatus(a.id, 'resolved')} className="btn-primary text-xs px-3 py-1.5">
                    <CheckCircle className="h-3.5 w-3.5" /> Resolve
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
