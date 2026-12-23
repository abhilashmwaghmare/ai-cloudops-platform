import { useEffect, useState } from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import api from '../services/api';

export default function MonitoringPage() {
  const [overview, setOverview] = useState(null);
  const [selectedId, setSelectedId] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    api.get('/monitoring/overview').then((res) => {
      setOverview(res.data);
      if (res.data.resources?.length) {
        setSelectedId(res.data.resources[0].resource_id);
      }
    });
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    api.get(`/resources/${selectedId}/metrics?limit=24`).then((res) => {
      const items = (res.data.items || []).map((m) => ({
        time: new Date(m.recorded_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        CPU: m.cpu_utilization,
        Memory: m.memory_utilization,
        Disk: m.disk_utilization,
      }));
      setHistory(items);
    });
  }, [selectedId]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Infrastructure Monitoring</h1>
        <p className="text-sm text-slate-500">
          Live resource telemetry, alert thresholds, and Prometheus/Grafana readiness
        </p>
      </div>

      {overview && (
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="card">
            <div className="text-xs text-slate-500">CPU Alert Threshold</div>
            <div className="mt-1 text-2xl font-bold text-brand-600">{overview.thresholds.cpu}%</div>
          </div>
          <div className="card">
            <div className="text-xs text-slate-500">Memory Alert Threshold</div>
            <div className="mt-1 text-2xl font-bold text-blue-600">{overview.thresholds.memory}%</div>
          </div>
          <div className="card">
            <div className="text-xs text-slate-500">Active Alerts</div>
            <div className="mt-1 text-2xl font-bold text-red-600">{overview.active_alerts}</div>
          </div>
        </div>
      )}

      <div className="card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-sm font-semibold">Resource Time-Series Metrics</h2>
          <select
            className="input-field w-72"
            value={selectedId || ''}
            onChange={(e) => setSelectedId(Number(e.target.value))}
          >
            {(overview?.resources || []).map((r) => (
              <option key={r.resource_id} value={r.resource_id}>
                {r.name} ({r.environment})
              </option>
            ))}
          </select>
        </div>

        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={history}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="time" tick={{ fontSize: 11 }} />
              <YAxis unit="%" tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="CPU" stroke="#f97316" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="Memory" stroke="#3b82f6" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="Disk" stroke="#10b981" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <h2 className="mb-3 text-sm font-semibold">Current Resource Health Matrix</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {(overview?.resources || []).map((r) => (
            <div key={r.resource_id} className="rounded-lg border border-slate-200 p-4 dark:border-slate-800">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-sm">{r.name}</span>
                <span className="text-[11px] uppercase text-slate-500">{r.environment}</span>
              </div>
              <div className="mt-3 space-y-2 text-xs">
                {[
                  { label: 'CPU', val: r.cpu_utilization, color: 'bg-brand-500' },
                  { label: 'RAM', val: r.memory_utilization, color: 'bg-blue-500' },
                  { label: 'Disk', val: r.disk_utilization, color: 'bg-emerald-500' },
                ].map((bar) => (
                  <div key={bar.label}>
                    <div className="flex justify-between mb-1">
                      <span>{bar.label}</span>
                      <span>{bar.val}%</span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800">
                      <div className={`h-2 rounded-full ${bar.color}`} style={{ width: `${Math.min(100, bar.val)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
