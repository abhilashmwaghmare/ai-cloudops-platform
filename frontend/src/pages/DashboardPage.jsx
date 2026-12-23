import { useEffect, useState } from 'react';
import {
  Server,
  DollarSign,
  Cpu,
  AlertTriangle,
  Sparkles,
  TrendingDown,
  RefreshCw,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import api from '../services/api';

function KpiCard({ title, value, subtitle, icon: Icon, accent = 'text-brand-600 bg-brand-50 dark:bg-brand-950/50' }) {
  return (
    <div className="card flex items-start justify-between">
      <div>
        <p className="text-xs font-medium text-slate-500 dark:text-slate-400">{title}</p>
        <h3 className="mt-1.5 text-2xl font-bold text-slate-900 dark:text-white">{value}</h3>
        {subtitle && <p className="mt-1 text-[11px] text-slate-500 dark:text-slate-400">{subtitle}</p>}
      </div>
      <div className={`rounded-xl p-2.5 ${accent}`}>
        <Icon className="h-5 w-5" />
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [costs, setCosts] = useState(null);
  const [trends, setTrends] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [recs, setRecs] = useState([]);
  const [resources, setResources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [sRes, cRes, tRes, aRes, rRes, resList] = await Promise.all([
        api.get('/metrics/summary'),
        api.get('/costs/summary'),
        api.get('/costs/trends'),
        api.get('/alerts?status=active'),
        api.get('/ai/recommendations?status=open'),
        api.get('/resources'),
      ]);
      setSummary(sRes.data);
      setCosts(cRes.data);
      setTrends(tRes.data.items || []);
      setAlerts(aRes.data.items || []);
      setRecs(rRes.data.items || []);
      setResources(resList.data.items || []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load dashboard data from backend.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const utilData = resources
    .filter((r) => r.status === 'running')
    .slice(0, 7)
    .map((r) => ({
      name: r.name.length > 14 ? r.name.slice(0, 14) + '…' : r.name,
      CPU: r.latest_metric?.cpu_utilization ?? 0,
      Memory: r.latest_metric?.memory_utilization ?? 0,
    }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">CloudOps Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Real-time metrics and estimated cost analytics backed by FastAPI microservices & PostgreSQL
          </p>
        </div>
        <button onClick={loadData} className="btn-secondary" disabled={loading}>
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
          {error}
        </div>
      )}

      {/* KPIs */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <KpiCard
          title="Total Monitored Resources"
          value={summary?.total_resources ?? '—'}
          subtitle={`${summary?.running_resources ?? 0} running · ${summary?.idle_resources ?? 0} idle`}
          icon={Server}
        />
        <KpiCard
          title="Est. Monthly Cloud Spend"
          value={costs ? `$${costs.total_estimated_monthly_cost.toFixed(2)}` : '—'}
          subtitle="Estimated from catalog (demo)"
          icon={DollarSign}
          accent="text-emerald-600 bg-emerald-50 dark:bg-emerald-950/50"
        />
        <KpiCard
          title="Potential Monthly Savings"
          value={costs ? `$${costs.potential_monthly_savings.toFixed(2)}` : '—'}
          subtitle={`${costs?.idle_resource_count ?? 0} optimization candidate(s)`}
          icon={TrendingDown}
          accent="text-orange-600 bg-orange-50 dark:bg-orange-950/50"
        />
        <KpiCard
          title="Avg CPU / Memory Utilization"
          value={summary ? `${summary.avg_cpu_utilization}% / ${summary.avg_memory_utilization}%` : '—'}
          subtitle={`Avg Disk: ${summary?.avg_disk_utilization ?? 0}%`}
          icon={Cpu}
          accent="text-blue-600 bg-blue-50 dark:bg-blue-950/50"
        />
        <KpiCard
          title="Active Alerts"
          value={alerts.length}
          subtitle="Threshold breaches & anomalies"
          icon={AlertTriangle}
          accent="text-red-600 bg-red-50 dark:bg-red-950/50"
        />
        <KpiCard
          title="Open AI Recommendations"
          value={recs.length}
          subtitle="Advisory only · No auto-changes"
          icon={Sparkles}
          accent="text-purple-600 bg-purple-50 dark:bg-purple-950/50"
        />
      </div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-4 text-sm font-semibold text-slate-900 dark:text-white">
            Resource Utilization (CPU vs Memory %)
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={utilData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis unit="%" tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="CPU" fill="#f97316" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Memory" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="mb-4 text-sm font-semibold text-slate-900 dark:text-white">
            Historical Estimated Monthly Cost Trend (USD)
          </h2>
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
      </div>

      {/* Active Alerts & Top Recommendations */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-3 text-sm font-semibold text-slate-900 dark:text-white">Recent Active Alerts</h2>
          {alerts.length === 0 ? (
            <p className="text-sm text-slate-500">No active alerts.</p>
          ) : (
            <div className="space-y-2.5">
              {alerts.slice(0, 4).map((a) => (
                <div key={a.id} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-slate-900 dark:text-white">{a.resource_name}</span>
                    <span className={`rounded-full px-2 py-0.5 font-semibold uppercase ${
                      a.severity === 'critical' ? 'bg-red-100 text-red-700' : 'bg-amber-100 text-amber-700'
                    }`}>
                      {a.severity}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{a.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="mb-3 text-sm font-semibold text-slate-900 dark:text-white">Top AI Recommendations</h2>
          {recs.length === 0 ? (
            <p className="text-sm text-slate-500">No open recommendations.</p>
          ) : (
            <div className="space-y-2.5">
              {recs.slice(0, 4).map((r) => (
                <div key={r.id} className="rounded-lg border border-slate-200 p-3 dark:border-slate-800">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="font-semibold text-slate-900 dark:text-white">{r.title}</span>
                    <span className="shrink-0 font-semibold text-emerald-600">
                      Save ${r.estimated_monthly_savings.toFixed(2)}/mo
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{r.explanation}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
