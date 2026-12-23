import { useState } from 'react';
import { Send, Bot, User } from 'lucide-react';
import api from '../services/api';

const QUICK_PROMPTS = [
  'Which resources are idle or underutilized?',
  'Explain my estimated monthly cloud cost.',
  'Summarize all active alerts and incidents.',
  'How can I save money on non-production instances?',
];

export default function AssistantPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      engine: 'system',
      text: 'Hello! I am the CloudBlitz AI CloudOps Assistant. Ask me about your monitored resources, estimated costs, idle instances, or active alerts. I use local Ollama when available and fall back to transparent rule-based analysis automatically.',
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const ask = async (questionText) => {
    const q = (questionText || input).trim();
    if (!q) return;
    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setInput('');
    setLoading(true);
    try {
      const res = await api.post('/ai/assistant', { question: q });
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', engine: res.data.engine_used, text: res.data.answer },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          engine: 'error',
          text: err.response?.data?.detail || 'AI service is unreachable.',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">AI Cloud Assistant</h1>
        <p className="text-sm text-slate-500">
          Natural-language FinOps & CloudOps Q&A powered by your PostgreSQL telemetry
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {QUICK_PROMPTS.map((p) => (
          <button key={p} onClick={() => ask(p)} className="btn-secondary text-xs">
            {p}
          </button>
        ))}
      </div>

      <div className="card flex h-[500px] flex-col">
        <div className="flex-1 space-y-4 overflow-y-auto pr-2">
          {messages.map((m, idx) => (
            <div key={idx} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {m.role === 'assistant' && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-100 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                  <Bot className="h-4 w-4" />
                </div>
              )}
              <div
                className={`max-w-2xl rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-brand-600 text-white'
                    : 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-100'
                }`}
              >
                <p>{m.text}</p>
                {m.engine && m.role === 'assistant' && (
                  <div className="mt-2 text-[10px] uppercase tracking-wider text-slate-500 dark:text-slate-400">
                    Engine: {m.engine}
                  </div>
                )}
              </div>
              {m.role === 'user' && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-700 dark:bg-slate-700 dark:text-slate-200">
                  <User className="h-4 w-4" />
                </div>
              )}
            </div>
          ))}
          {loading && <div className="text-xs text-slate-500">Analyzing telemetry...</div>}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            ask();
          }}
          className="mt-4 flex gap-2 border-t border-slate-200 pt-4 dark:border-slate-800"
        >
          <input
            className="input-field"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about costs, idle EC2 instances, CPU spikes, or alerts..."
          />
          <button type="submit" disabled={loading} className="btn-primary">
            <Send className="h-4 w-4" /> Send
          </button>
        </form>
      </div>
    </div>
  );
}
