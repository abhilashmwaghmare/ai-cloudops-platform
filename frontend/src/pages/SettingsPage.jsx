import { useEffect, useState } from 'react';
import axios from 'axios';
import api, { gatewayHealthUrl } from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function SettingsPage() {
  const { user, setUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [modeInfo, setModeInfo] = useState(null);
  const [health, setHealth] = useState(null);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    api.get('/system/mode').then((res) => setModeInfo(res.data)).catch(() => {});
    axios.get(gatewayHealthUrl).then((res) => setHealth(res.data)).catch(() => {});
  }, []);

  const saveProfile = async (e) => {
    e.preventDefault();
    const res = await api.put('/auth/me', { full_name: fullName });
    setUser(res.data);
    localStorage.setItem('cloudops_user', JSON.stringify(res.data));
    setMsg('Profile updated successfully.');
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Settings & System Health</h1>
        <p className="text-sm text-slate-500">Profile management, deployment mode, and microservice status</p>
      </div>

      {msg && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm text-emerald-700">
          {msg}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <form onSubmit={saveProfile} className="card space-y-4">
          <h2 className="text-sm font-semibold">My Profile</h2>
          <div>
            <label className="mb-1 block text-xs text-slate-500">Full Name</label>
            <input className="input-field" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
          </div>
          <div>
            <label className="mb-1 block text-xs text-slate-500">Email</label>
            <input className="input-field bg-slate-100 dark:bg-slate-800/50" value={user?.email || ''} disabled />
          </div>
          <button type="submit" className="btn-primary">Update Profile</button>
        </form>

        <div className="card space-y-2 text-sm">
          <h2 className="text-sm font-semibold">Platform Configuration</h2>
          <div>Mode: <span className="font-semibold">{modeInfo?.app_mode || '—'}</span></div>
          <div>Demo Mode: <span className="font-semibold">{String(modeInfo?.demo_mode ?? true)}</span></div>
          <div>AWS Integration: <span className="font-semibold">{modeInfo?.aws_integration_enabled ? 'Enabled' : 'Disabled (Local Mode)'}</span></div>
          <div>AI Provider: <span className="font-semibold">{modeInfo?.ai_provider || 'ollama'} ({modeInfo?.ollama_model || 'llama3.2:3b'})</span></div>
        </div>
      </div>

      <div className="card">
        <h2 className="mb-3 text-sm font-semibold">API Gateway & Microservice Health</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {Object.entries(health?.services || {}).map(([name, info]) => (
            <div key={name} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-xs dark:border-slate-800">
              <span className="font-semibold">{name}</span>
              <span className={`rounded-full px-2 py-0.5 font-semibold uppercase ${
                info?.status === 'ok' ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
              }`}>
                {info?.status || 'unknown'}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
