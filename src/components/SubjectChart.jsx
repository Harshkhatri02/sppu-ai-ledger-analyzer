import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { BookOpen } from 'lucide-react';

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    return (
      <div className="glass-light p-3 rounded-xl shadow-xl border border-slate-700 max-w-xs">
        <p className="font-semibold text-white mb-2">{label}</p>
        {payload.map((entry, index) => (
          <div key={index} className="flex justify-between gap-4 text-xs">
            <span className="text-slate-400">{entry.name}:</span>
            <span className="font-bold" style={{ color: entry.color }}>
              {entry.name === 'Pass Rate' ? `${entry.value}%` : entry.value}
            </span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default function SubjectChart({ subjects }) {
  if (!subjects || subjects.length === 0) return null;

  const data = subjects.map(s => ({
    name: s.code,
    fullName: s.name,
    'Pass Rate': s.passRate,
    Passed: s.passed,
    Failed: s.failed
  }));

  return (
    <div className="glass rounded-2xl p-5 shadow-xl">
      <div className="flex items-center gap-2 mb-6 text-slate-300">
        <BookOpen size={18} className="text-indigo-400" />
        <h2 className="font-semibold text-sm">Subject Performance Overview</h2>
      </div>
      
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height={256}>
          <BarChart data={data} margin={{ top: 20, right: 0, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
            <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} tickLine={false} axisLine={false} />
            <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} axisLine={false} tickFormatter={(val) => `${val}%`} />
            <Tooltip content={<CustomTooltip />} cursor={{ fill: '#334155', opacity: 0.4 }} />
            <Bar dataKey="Pass Rate" radius={[4, 4, 0, 0]} maxBarSize={50}>
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry['Pass Rate'] >= 90 ? '#22c55e' : entry['Pass Rate'] >= 75 ? '#06b6d4' : entry['Pass Rate'] >= 50 ? '#f59e0b' : '#ef4444'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
