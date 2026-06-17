export default function SubjectAnalysisTable({ subjects }) {
  if (!subjects || subjects.length === 0) return null;

  return (
    <div className="glass rounded-2xl overflow-hidden shadow-xl">
      <div className="px-5 py-4 border-b border-slate-700/50 bg-slate-800/30">
        <h2 className="font-semibold text-sm text-slate-300">Detailed Subject Analysis</h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs whitespace-nowrap">
          <thead>
            <tr className="bg-slate-800/50 text-slate-400 border-b border-slate-700/50">
              <th className="px-5 py-3 font-semibold">Subject</th>
              <th className="px-5 py-3 font-semibold text-right">Total</th>
              <th className="px-5 py-3 font-semibold text-right">Passed</th>
              <th className="px-5 py-3 font-semibold text-right">Failed / Absent</th>
              <th className="px-5 py-3 font-semibold text-right w-24">Pass Rate</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/50">
            {subjects.map((sub) => (
              <tr key={sub.code} className="hover:bg-slate-800/30 transition-colors">
                <td className="px-5 py-3">
                  <div className="font-semibold text-white">{sub.code}</div>
                  <div className="text-[10px] text-slate-500 mt-0.5 max-w-[200px] truncate" title={sub.name}>{sub.name}</div>
                </td>
                <td className="px-5 py-3 text-right text-slate-400 font-mono">{sub.total}</td>
                <td className="px-5 py-3 text-right text-emerald-400 font-mono font-semibold">{sub.passed}</td>
                <td className="px-5 py-3 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <span className="text-red-400 font-mono font-semibold">{sub.failed > 0 ? sub.failed : '-'}</span>
                    {sub.absent > 0 && <span className="text-orange-400 font-mono font-semibold">({sub.absent}A)</span>}
                  </div>
                </td>
                <td className="px-5 py-3 text-right">
                   <div className="flex items-center justify-end gap-2">
                     <span className={`font-bold ${sub.passRate >= 90 ? 'text-emerald-400' : sub.passRate >= 50 ? 'text-amber-400' : 'text-red-400'}`}>
                        {sub.passRate}%
                     </span>
                   </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
