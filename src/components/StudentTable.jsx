import { useMemo } from 'react';

export default function StudentTable({ students, semester, filter, subjects }) {
  const filteredStudents = useMemo(() => {
    let list = students.filter(s => {
      const isSemMatch = s.semesters[semester] !== undefined || s.semesters[String(semester)] !== undefined;
      return isSemMatch;
    });
    
    if (filter === 'pass') {
      list = list.filter(s => {
         const semData = s.semesters[semester] || s.semesters[String(semester)];
         return semData?.earned === semData?.total && semData?.total > 0;
      });
    } else if (filter === 'fail') {
      list = list.filter(s => {
         const semData = s.semesters[semester] || s.semesters[String(semester)];
         return semData?.earned !== semData?.total || semData?.total === 0;
      });
    } else if (filter === 'top') {
      list = list.filter(s => {
         const semData = s.semesters[semester] || s.semesters[String(semester)];
         return semData?.sgpa >= 7.5;
      });
    }
    
    list.sort((a, b) => {
       const sgpaA = (a.semesters[semester] || a.semesters[String(semester)])?.sgpa || 0;
       const sgpaB = (b.semesters[semester] || b.semesters[String(semester)])?.sgpa || 0;
       return sgpaB - sgpaA;
    });
    return list;
  }, [students, semester, filter]);

  if (!filteredStudents.length) {
    return (
      <div className="glass rounded-2xl p-12 text-center text-slate-400 text-sm">
        No students found for this semester matching the current filter.
      </div>
    );
  }

  // Use dynamic subjects from the API instead of hardcoded config.
  // Subjects object in the python analyzer has `{ code, name }`
  
  return (
    <div className="glass rounded-2xl overflow-hidden shadow-2xl">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs whitespace-nowrap">
          <thead>
            <tr className="bg-slate-800/80 text-slate-400 border-b border-slate-700/50">
              <th className="px-4 py-3 font-semibold w-12">Seat</th>
              <th className="px-4 py-3 font-semibold">Student Details</th>
              
              {subjects.map(s => (
                <th key={s.code} className="px-3 py-3 font-semibold text-center border-l border-slate-700/30" title={s.name}>
                  {s.code}
                </th>
              ))}
              
              <th className="px-4 py-3 font-semibold text-right border-l border-slate-700/50">Status</th>
              <th className="px-4 py-3 font-semibold text-right w-16">SGPA</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/50">
            {filteredStudents.map((s) => {
              const semData = s.semesters[semester] || s.semesters[String(semester)];
              // Check for non-absent failures
              const hasNonAbsentFailures = Object.values(semData?.subjects || {}).some(sub => sub.fail && !sub.absent);
              const failedSem = hasNonAbsentFailures || (semData?.earned !== semData?.total && semData?.total > 0);
              
              return (
                <tr key={s.prn} className="hover:bg-slate-800/30 transition-colors group">
                  <td className="px-4 py-3 font-mono text-slate-500">{s.seat}</td>
                  <td className="px-4 py-3">
                    <div className="font-semibold text-white group-hover:text-indigo-300 transition-colors">
                      {s.name}
                    </div>
                    <div className="text-[10px] text-slate-500 font-mono mt-0.5">
                      {s.prn}
                    </div>
                  </td>

                  {subjects.map(subject => {
                    const subjData = semData?.subjects?.[subject.code];
                    if (!subjData) return <td key={subject.code} className="px-3 py-3 text-center border-l border-slate-800/50">-</td>;
                    
                    const isAbsent = subjData.absent;
                    const isFailing = subjData.fail && !isAbsent;
                    return (
                      <td key={subject.code} className="px-3 py-3 text-center border-l border-slate-800/50">
                        <div className="flex flex-col items-center">
                          {isAbsent ? (
                            <>
                              <span className="font-semibold text-orange-400">ABS</span>
                              <span className="text-[9px] px-1.5 py-0.5 rounded-sm mt-0.5 bg-orange-500/20 text-orange-400">Absent</span>
                            </>
                          ) : (
                            <>
                              <span className={`font-semibold ${isFailing ? 'text-red-400' : 'text-slate-300'}`}>
                                {subjData.tot !== null && subjData.tot !== undefined ? subjData.tot : '-'}
                              </span>
                              <span className={`text-[9px] px-1.5 py-0.5 rounded-sm mt-0.5 ${
                                subjData.grd === 'O' ? 'bg-indigo-500/20 text-indigo-300' :
                                isFailing ? 'bg-red-500/20 text-red-400' :
                                'bg-slate-700/50 text-slate-400'
                              }`}>
                                {subjData.grd || '-'}
                              </span>
                            </>
                          )}
                        </div>
                      </td>
                    );
                  })}

                  <td className="px-4 py-3 text-right border-l border-slate-800/50">
                    <span className={`inline-flex items-center px-2 py-1 rounded gap-1 text-[10px] font-bold tracking-wider uppercase
                      ${failedSem ? 'bg-red-500/10 text-red-400 border border-red-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
                      {failedSem ? 'Fail' : 'Pass'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <span className={`text-sm font-bold ${semData?.sgpa ? 'text-white' : 'text-slate-500'}`}>
                      {semData?.sgpa?.toFixed(2) || '-'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
