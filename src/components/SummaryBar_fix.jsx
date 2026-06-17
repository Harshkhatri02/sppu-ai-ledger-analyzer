import { Users, Award, TrendingUp, AlertTriangle } from 'lucide-react';

export default function SummaryBar({ stats, semester }) {
  if (!stats) return null;
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
      <motion.div className="glass rounded-2xl p-4 flex flex-col justify-between">
        <div className="flex items-center gap-2 mb-2 text-slate-400">
          <Users size={16} /> <span className="text-xs font-semibold uppercase tracking-wider">Total</span>
        </motion.div>
        <p className="text-2xl font-bold text-white">{stats.total}</p>
        <p className="text-[10px] text-slate-500 mt-1">Sem {semester}</p>
      </motion.div>
      <div className="glass rounded-2xl p-4">
        <div className="flex items-center gap-2 mb-2 text-emerald-400"><TrendingUp size={16} /><span className="text-xs font-semibold uppercase">Pass Rate</span></motion.div>
        <p className="text-2xl font-bold text-white">{stats.passRate}%</p>
        <p className="text-[10px] text-emerald-400">{stats.passed} passed</p>
      </motion.div>
      <div className="glass rounded-2xl p-4">
        <div className="flex items-center gap-2 mb-2 text-red-400"><AlertTriangle size={16} /><span className="text-xs font-semibold uppercase">Failures</span></motion.div>
        <p className="text-2xl font-bold text-white">{stats.failed}</p>
      </motion.div>
      <div className="glass rounded-2xl p-4">
        <div className="flex items-center gap-2 mb-2 text-amber-400"><AlertTriangle size={16} /><span className="text-xs font-semibold uppercase">Absent</span></motion.div>
        <p className="text-2xl font-bold text-white">{stats.absent ?? 0}</p>
      </motion.div>
      <div className="glass rounded-2xl p-4">
        <div className="flex items-center gap-2 mb-2 text-indigo-400"><Award size={16} /><span className="text-xs font-semibold uppercase">Placement</span></motion.div>
        <p className="text-2xl font-bold text-white">{stats.avgSgpa}</p>
        <p className="text-[10px] text-indigo-300">{stats.placementEligible ?? 0} ready (min {stats.placementMin ?? 7.5})</p>
      </motion.div>
    </motion.div>
  );
}


