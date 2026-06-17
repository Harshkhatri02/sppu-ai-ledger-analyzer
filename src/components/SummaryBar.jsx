import { Users, Award, TrendingUp, AlertTriangle } from 'lucide-react';

export default function SummaryBar({ stats, semester }) {
  if (!stats) return null;

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div className="glass rounded-2xl p-4 flex flex-col justify-between">
        <div className="flex items-center gap-2 mb-2 text-slate-400">
          <Users size={16} /> <span className="text-xs font-semibold uppercase tracking-wider">Total Evaluated</span>
        </div>
        <p className="text-2xl font-bold text-white">{stats.total}</p>
        <p className="text-[10px] text-slate-500 mt-1">Semester {semester} Students</p>
      </div>

      <div className="glass rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
        <div className="absolute inset-0 bg-emerald-500/5 group-hover:bg-emerald-500/10 transition-colors"></div>
        <div className="relative z-10">
          <div className="flex items-center gap-2 mb-2 text-emerald-400">
            <TrendingUp size={16} /> <span className="text-xs font-semibold uppercase tracking-wider">Overall Pass Rate</span>
          </div>
          <div className="flex items-baseline gap-2">
            <p className="text-2xl font-bold text-white">{stats.passRate}%</p>
            <p className="text-xs font-medium text-emerald-400 bg-emerald-500/20 px-1.5 py-0.5 rounded">{stats.passed} passed</p>
          </div>
          <div className="w-full bg-slate-800 h-1.5 rounded-full mt-2 overflow-hidden">
            <div className="bg-emerald-500 h-full rounded-full" style={{ width: `${stats.passRate}%` }}></div>
          </div>
        </div>
      </div>

      <div className="glass rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
        <div className="absolute inset-0 bg-red-500/5 group-hover:bg-red-500/10 transition-colors"></div>
        <div className="relative z-10">
          <div className="flex items-center gap-2 mb-2 text-red-400">
            <AlertTriangle size={16} /> <span className="text-xs font-semibold uppercase tracking-wider">Failures</span>
          </div>
          <p className="text-2xl font-bold text-white">{stats.failed}</p>
          <p className="text-[10px] text-red-500 mt-1">Needs attention</p>
        </div>
      </div>

      <div className="glass rounded-2xl p-4 flex flex-col justify-between relative overflow-hidden group">
        <div className="absolute inset-0 bg-indigo-500/5 group-hover:bg-indigo-500/10 transition-colors"></div>
        <div className="relative z-10">
          <div className="flex items-center gap-2 mb-2 text-indigo-400">
            <Award size={16} /> <span className="text-xs font-semibold uppercase tracking-wider">Average SGPA</span>
          </div>
          <p className="text-2xl font-bold text-white glow-text">{stats.avgSgpa}</p>
          <p className="text-[10px] text-indigo-300 mt-1">Class performance</p>
        </div>
      </div>
    </div>
  );
}
