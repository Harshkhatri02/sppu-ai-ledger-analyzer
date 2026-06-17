import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip, Legend } from 'recharts';
import { Award, Zap, Target } from 'lucide-react';

const COLORS = {
  O: '#6366f1',
  A: '#06b6d4',
  B: '#22c55e',
  C: '#84cc16',
  D: '#eab308',
  P: '#f97316',
  F: '#ef4444'
};

export default function GradeInsights({ gradeData, topPerformers, insights }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
      {/* Grade Distribution */}
      <div className="glass rounded-2xl p-5 shadow-xl flex flex-col">
        <div className="flex items-center gap-2 mb-4 text-slate-300">
          <Target size={16} className="text-cyan-400" />
          <h2 className="font-semibold text-sm">Grade Distribution</h2>
        </div>
        <div className="h-[200px]">
          {gradeData && gradeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={gradeData} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={2} dataKey="value" stroke="none">
                  {gradeData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[entry.name] || '#94a3b8'} />
                  ))}
                </Pie>
                <RechartsTooltip 
                  contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.9)', borderColor: '#334155', borderRadius: '8px', padding: '8px' }}
                  itemStyle={{ color: '#fff', fontSize: '12px' }}
                />
                <Legend verticalAlign="bottom" height={36} iconType="circle" wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
             <div className="h-full flex items-center justify-center text-xs text-slate-500">No grade data available</div>
          )}
        </div>
      </div>

      {/* Top Performers */}
      <div className="glass rounded-2xl p-5 shadow-xl">
        <div className="flex items-center gap-2 mb-4 text-slate-300">
          <Award size={16} className="text-indigo-400" />
          <h2 className="font-semibold text-sm">Top Performers</h2>
        </div>
        <div className="space-y-3">
          {topPerformers && topPerformers.length > 0 ? topPerformers.map((student, idx) => (
            <div key={idx} className="flex items-center justify-between p-2.5 rounded-xl bg-slate-800/40 border border-slate-700/50 hover:bg-slate-800/60 transition-colors">
              <div className="flex items-center gap-3">
                <div className={`w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-bold
                  ${idx === 0 ? 'bg-amber-500/20 text-amber-500 border border-amber-500/30' : 
                    idx === 1 ? 'bg-slate-400/20 text-slate-300 border border-slate-400/30' : 
                    idx === 2 ? 'bg-orange-700/20 text-orange-400 border border-orange-700/30' : 
                    'bg-slate-800 border border-slate-700 text-slate-500'}`}>
                  {idx + 1}
                </div>
                <p className="text-xs font-semibold text-white truncate max-w-[120px]">{student.name}</p>
              </div>
              <span className="text-xs font-bold text-indigo-300 bg-indigo-500/20 px-2 py-0.5 rounded">
                {student.sgpa.toFixed(2)}
              </span>
            </div>
          )) : (
            <div className="text-xs text-slate-500">No SGPA data available.</div>
          )}
        </div>
      </div>

      {/* AI Insights */}
      <div className="glass rounded-2xl p-5 shadow-xl flex flex-col relative overflow-hidden group">
        <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/10 rounded-full blur-2xl -mr-10 -mt-10 pointer-events-none"></div>
        <div className="flex items-center gap-2 mb-4 text-slate-300 relative z-10">
          <Zap size={16} className="text-amber-400" />
          <h2 className="font-semibold text-sm drop-shadow-md">Smart Insights</h2>
        </div>
        <div className="flex-1 space-y-3 relative z-10">
          {insights && insights.length > 0 ? insights.map((insight, idx) => (
            <div key={idx} className="flex items-start gap-2.5">
              <div className="w-1.5 h-1.5 rounded-full bg-indigo-400 mt-1.5 shrink-0 shadow-[0_0_8px_rgba(99,102,241,0.8)]"></div>
              <p className="text-xs text-slate-300 leading-relaxed font-medium">{typeof insight === 'string' ? insight : insight.text}</p>
            </div>
          )) : (
            <div className="text-xs text-slate-500">Not enough data to generate insights.</div>
          )}
        </div>
      </div>
    </div>
  );
}
