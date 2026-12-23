import { useEffect, useState } from 'react';
import { Plus, RefreshCw, Trash2, Search, CloudDownload } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';

export default function ResourcesPage() {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin' || user?.role === 'engineer';
  const [resources, setResources] = useState([]);
  const [search, setSearch] = useState('');
  const [envFilter, setEnvFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    resource_uid: '',
    name: '',
    resource_type: 'ec2',
    region: 'ap-south-1',
    instance_type: 't3.medium',
    environment: 'dev',
    status: 'running',
  });
  const [msg, setMsg] = useState('');

  const load = async () => {
    const params = {};
    if (search) params.search = search;
    if (envFilter) params.environment = envFilter;
    if (typeFilter) params.resource_type = typeFilter;
    const res = await api.get('/resources', { params });
    setResources(res.data.items || []);
  };

  useEffect(() => {
    load();
  }, [envFilter, typeFilter]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await api.post('/resources', form);
      setShowForm(false);
      setForm({ resource_uid: '', name: '', resource_type: 'ec2', region: 'ap-south-1', instance_type: 't3.medium', environment: 'dev', status: 'running' });
      setMsg('Resource added to PostgreSQL.');
      load();
    } catch (err) {
      setMsg(err.response?.data?.detail || 'Failed to add resource.');
    }
  };

  const handleAwsSync = async () => {
    try {
      const res = await api.post('/collect/aws');
      setMsg(res.data.message || `AWS sync complete. Discovered ${res.data.discovered} instance(s).`);
      load();
    } catch (err) {
      setMsg(err.response?.data?.detail || 'AWS sync failed.');
    }
  };

  const handleSimulate = async () => {
    const res = await api.post('/collect/simulate');
    setMsg(`Simulated metrics collected for ${res.data.resources_collected} resources.`);
    load();
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete resource ${name}?`)) return;
    await api.delete(`/resources/${id}`);
    setMsg(`Deleted ${name}.`);
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Cloud Resource Inventory</h1>
          <p className="text-sm text-slate-500">Manage simulated and optional AWS EC2 resources stored in PostgreSQL</p>
        </div>
        {canEdit && (
          <div className="flex flex-wrap gap-2">
            <button onClick={handleAwsSync} className="btn-secondary" title="Optional Read-Only AWS EC2 Sync">
              <CloudDownload className="h-4 w-4" /> AWS Sync
            </button>
            <button onClick={handleSimulate} className="btn-secondary">
              <RefreshCw className="h-4 w-4" /> Collect Metrics
            </button>
            <button onClick={() => setShowForm(!showForm)} className="btn-primary">
              <Plus className="h-4 w-4" /> Add Resource
            </button>
          </div>
        )}
      </div>

      {msg && (
        <div className="rounded-lg border border-brand-200 bg-brand-50 px-4 py-2.5 text-sm text-brand-800 dark:border-brand-900 dark:bg-brand-950/50 dark:text-brand-200">
          {msg}
        </div>
      )}

      {showForm && (
        <form onSubmit={handleCreate} className="card grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <input className="input-field" placeholder="UID (e.g. i-0abc123)" required value={form.resource_uid} onChange={(e) => setForm({ ...form, resource_uid: e.target.value })} />
          <input className="input-field" placeholder="Resource Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <select className="input-field" value={form.resource_type} onChange={(e) => setForm({ ...form, resource_type: e.target.value })}>
            <option value="ec2">EC2</option>
            <option value="rds">RDS</option>
            <option value="ebs">EBS</option>
            <option value="s3">S3</option>
          </select>
          <input className="input-field" placeholder="Instance Type (e.g. t3.medium)" value={form.instance_type} onChange={(e) => setForm({ ...form, instance_type: e.target.value })} />
          <select className="input-field" value={form.environment} onChange={(e) => setForm({ ...form, environment: e.target.value })}>
            <option value="dev">dev</option>
            <option value="staging">staging</option>
            <option value="qa">qa</option>
            <option value="prod">prod</option>
          </select>
          <input className="input-field" placeholder="Region" value={form.region} onChange={(e) => setForm({ ...form, region: e.target.value })} />
          <button type="submit" className="btn-primary lg:col-span-2">Save Resource</button>
        </form>
      )}

      <div className="card space-y-4">
        <div className="flex flex-wrap gap-3">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              className="input-field pl-9"
              placeholder="Search by name or UID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && load()}
            />
          </div>
          <select className="input-field w-44" value={envFilter} onChange={(e) => setEnvFilter(e.target.value)}>
            <option value="">All Environments</option>
            <option value="prod">prod</option>
            <option value="staging">staging</option>
            <option value="dev">dev</option>
            <option value="qa">qa</option>
          </select>
          <select className="input-field w-36" value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
            <option value="">All Types</option>
            <option value="ec2">EC2</option>
            <option value="rds">RDS</option>
            <option value="ebs">EBS</option>
            <option value="s3">S3</option>
          </select>
          <button onClick={load} className="btn-secondary">Filter</button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 dark:border-slate-800">
                <th className="py-3 pr-4">Name</th>
                <th className="py-3 pr-4">Type</th>
                <th className="py-3 pr-4">Instance</th>
                <th className="py-3 pr-4">Env</th>
                <th className="py-3 pr-4">Status</th>
                <th className="py-3 pr-4">CPU</th>
                <th className="py-3 pr-4">RAM</th>
                <th className="py-3 pr-4">Est. Cost/Mo</th>
                {canEdit && <th className="py-3 text-right">Actions</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {resources.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                  <td className="py-3 pr-4 font-medium text-slate-900 dark:text-white">
                    <div>{r.name}</div>
                    <div className="text-[11px] font-normal text-slate-400">{r.resource_uid}</div>
                  </td>
                  <td className="py-3 pr-4 uppercase">{r.resource_type}</td>
                  <td className="py-3 pr-4">{r.instance_type || '—'}</td>
                  <td className="py-3 pr-4">
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium dark:bg-slate-800">
                      {r.environment}
                    </span>
                  </td>
                  <td className="py-3 pr-4">
                    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                      r.status === 'running' ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'
                    }`}>
                      {r.status}
                    </span>
                  </td>
                  <td className="py-3 pr-4">{r.latest_metric?.cpu_utilization ?? 0}%</td>
                  <td className="py-3 pr-4">{r.latest_metric?.memory_utilization ?? 0}%</td>
                  <td className="py-3 pr-4 font-medium">${r.estimated_monthly_cost?.toFixed(2)}</td>
                  {canEdit && (
                    <td className="py-3 text-right">
                      <button
                        onClick={() => handleDelete(r.id, r.name)}
                        className="rounded-lg p-1.5 text-red-600 hover:bg-red-50 dark:hover:bg-red-950/40"
                        title="Delete"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
