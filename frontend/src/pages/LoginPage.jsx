import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Cloud, ArrowRight, AlertCircle } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

export default function LoginPage() {
  const { login, register, loading } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState('login');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('admin@cloudblitz.io');
  const [password, setPassword] = useState('Admin@123');
  const [role, setRole] = useState('viewer');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      if (mode === 'login') {
        await login(email, password);
      } else {
        await register(fullName, email, password, role);
      }
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed. Check backend services.');
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-brand-50 via-white to-orange-100 p-4 dark:from-slate-950 dark:via-slate-900 dark:to-slate-950">
      <div className="grid w-full max-w-4xl overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xl dark:border-slate-800 dark:bg-slate-900 md:grid-cols-2">
        {/* Branding panel */}
        <div className="flex flex-col justify-between bg-gradient-to-br from-brand-600 to-orange-800 p-8 text-white">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15 backdrop-blur">
              <Cloud className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">CloudBlitz</h1>
              <p className="text-xs text-orange-100">Powered by Greamio Technologies Pvt. Ltd.</p>
            </div>
          </div>

          <div className="my-10 space-y-4">
            <h2 className="text-3xl font-bold leading-tight">
              AI CloudOps Platform
            </h2>
            <p className="text-sm text-orange-100 leading-relaxed">
              Monitor infrastructure utilization, analyze estimated cloud costs, detect anomalies,
              and receive AI-powered optimization recommendations across 6 FastAPI microservices and PostgreSQL.
            </p>
          </div>

          <div className="rounded-xl bg-black/20 p-4 text-xs text-orange-50 space-y-1">
            <div className="font-semibold">Demo Credentials (Local Student Mode):</div>
            <div>Admin: admin@cloudblitz.io / Admin@123</div>
            <div>Engineer: engineer@cloudblitz.io / Engineer@123</div>
            <div>Student: student@cloudblitz.io / Student@123</div>
          </div>
        </div>

        {/* Form panel */}
        <div className="p-8">
          <div className="mb-6 flex gap-2 rounded-lg bg-slate-100 p-1 dark:bg-slate-800">
            <button
              type="button"
              onClick={() => { setMode('login'); setError(''); }}
              className={`flex-1 rounded-md py-2 text-sm font-medium transition ${
                mode === 'login' ? 'bg-white text-brand-700 shadow dark:bg-slate-900 dark:text-brand-400' : 'text-slate-500'
              }`}
            >
              Sign In
            </button>
            <button
              type="button"
              onClick={() => { setMode('register'); setError(''); }}
              className={`flex-1 rounded-md py-2 text-sm font-medium transition ${
                mode === 'register' ? 'bg-white text-brand-700 shadow dark:bg-slate-900 dark:text-brand-400' : 'text-slate-500'
              }`}
            >
              Register
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Full Name
                </label>
                <input
                  className="input-field"
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Priya Sharma"
                />
              </div>
            )}

            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600 dark:text-slate-300">
                Email Address
              </label>
              <input
                className="input-field"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@cloudblitz.io"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-medium text-slate-600 dark:text-slate-300">
                Password
              </label>
              <input
                className="input-field"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
              />
            </div>

            {mode === 'register' && (
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-600 dark:text-slate-300">
                  Account Role
                </label>
                <select className="input-field" value={role} onChange={(e) => setRole(e.target.value)}>
                  <option value="viewer">Viewer (Read-Only Student)</option>
                  <option value="engineer">DevOps Engineer</option>
                </select>
              </div>
            )}

            {error && (
              <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <button type="submit" disabled={loading} className="btn-primary w-full py-2.5">
              <span>{loading ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Account'}</span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
