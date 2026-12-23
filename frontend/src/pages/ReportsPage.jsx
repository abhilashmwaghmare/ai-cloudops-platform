import { useEffect, useState } from 'react';
import { Download, FilePlus } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function ReportsPage() {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin' || user?.role === 'engineer';
  const [reports, setReports] = useState([]);
  const [reportType, setReportType] = useState('monthly');
  const [title, setTitle] = useState('');
  const [msg, setMsg] = useState('');

  const load = async () => {
    const res = await api.get('/reports');
    setReports(res.data.items || []);
  };

  useEffect(() => {
    load();
  }, []);

  const generate = async () => {
    try {
      await api.post('/reports/generate', { report_type: reportType, title });
      setTitle('');
      setMsg('Report generated and saved to PostgreSQL.');
      load();
    } catch (err) {
      setMsg(err.response?.data?.detail || 'Failed to generate report.');
    }
  };

  const downloadCsv = async () => {
    const res = await api.get('/reports/export/csv', { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'cloudblitz_cloudops_report.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Reports & Analytics</h1>
          <p className="text-sm text-slate-500">Generate daily/monthly snapshots and export CSV data</p>
        </div>
        <button onClick={downloadCsv} className="btn-secondary">
          <Download className="h-4 w-4" /> Export CSV
        </button>
      </div>

      {msg && (
        <div className="rounded-lg border border-brand-200 bg-brand-50 px-4 py-2.5 text-sm text-brand-800 dark:border-brand-900 dark:bg-brand-950/50 dark:text-brand-200">
          {msg}
        </div>
      )}

      {canEdit && (
        <div className="card flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-[200px]">
            <label className="mb-1 block text-xs font-medium text-slate-500">Report Title (optional)</label>
            <input className="input-field" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Weekly Batch Cost Review" />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-500">Report Type</label>
            <select className="input-field w-44" value={reportType} onChange={(e) => setReportType(e.target.value)}>
              <option value="daily">Daily</option>
              <option value="monthly">Monthly</option>
              <option value="cost_summary">Cost Summary</option>
            </select>
          </div>
          <button onClick={generate} className="btn-primary">
            <FilePlus className="h-4 w-4" /> Generate Report
          </button>
        </div>
      )}

      <div className="grid gap-4">
        {reports.map((r) => (
          <div key={r.id} className="card">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="font-bold text-slate-900 dark:text-white">{r.title}</h3>
                <p className="text-xs text-slate-500">
                  Type: {r.report_type.toUpperCase()} · Period: {r.period_start} to {r.period_end}
                </p>
              </div>
              <span className="text-xs text-slate-400">{new Date(r.created_at).toLocaleString()}</span>
            </div>
            <pre className="mt-3 overflow-x-auto rounded-lg bg-slate-50 p-3 text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-200">
              {JSON.stringify(r.summary, null, 2)}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
}
