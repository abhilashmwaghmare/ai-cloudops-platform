import { useEffect, useState } from 'react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function UsersPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [error, setError] = useState('');

  const load = async () => {
    try {
      const [uRes, aRes] = await Promise.all([api.get('/users'), api.get('/audit-logs?limit=20')]);
      setUsers(uRes.data.items || []);
      setAuditLogs(aRes.data.items || []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Requires Admin or Engineer role to view user management.');
    }
  };

  useEffect(() => {
    load();
  }, []);

  const changeRole = async (id, role, is_active) => {
    try {
      await api.put(`/users/${id}`, { role, is_active });
      load();
    } catch (err) {
      setError(err.response?.data?.detail || 'Only Admins can update user roles.');
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">User Management</h1>
        <p className="text-sm text-slate-500">Role-based access control (RBAC) and security audit trail</p>
      </div>

      {error && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
          {error}
        </div>
      )}

      {users.length > 0 && (
        <div className="card overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800">
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Role</th>
                <th className="py-2 pr-4">Status</th>
                {user?.role === 'admin' && <th className="py-2">Change Role</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-3 pr-4 font-medium">{u.full_name}</td>
                  <td className="py-3 pr-4">{u.email}</td>
                  <td className="py-3 pr-4 uppercase text-xs font-semibold">{u.role}</td>
                  <td className="py-3 pr-4">
                    <span className={`rounded-full px-2 py-0.5 text-xs ${u.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'}`}>
                      {u.is_active ? 'Active' : 'Disabled'}
                    </span>
                  </td>
                  {user?.role === 'admin' && (
                    <td className="py-3">
                      <select
                        className="input-field w-36 py-1 text-xs"
                        value={u.role}
                        onChange={(e) => changeRole(u.id, e.target.value, u.is_active)}
                      >
                        <option value="admin">admin</option>
                        <option value="engineer">engineer</option>
                        <option value="viewer">viewer</option>
                      </select>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {auditLogs.length > 0 && (
        <div className="card">
          <h2 className="mb-3 text-sm font-semibold">Recent Audit Logs</h2>
          <div className="space-y-2 text-xs">
            {auditLogs.map((log) => (
              <div key={log.id} className="flex flex-wrap justify-between gap-2 rounded-lg border border-slate-100 p-2.5 dark:border-slate-800">
                <div>
                  <span className="font-semibold text-brand-600">{log.service_name}</span> · {log.action}
                  {log.details && <span className="text-slate-500"> — {log.details}</span>}
                </div>
                <span className="text-slate-400">{new Date(log.created_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
