import { useState, useEffect, useMemo, useCallback } from 'react';
import { GraduationCap, BookOpen, Filter, BarChart2, Table, Upload, Wifi, WifiOff, FileSpreadsheet } from 'lucide-react';
import { fetchData, checkHealth } from './services/api';
import SummaryBar from './components/SummaryBar';
import StudentTable from './components/StudentTable';
import SubjectChart from './components/SubjectChart';
import SubjectAnalysisTable from './components/SubjectAnalysisTable';
import GradeInsights from './components/GradeInsights';
import PDFUpload from './components/PDFUpload';
import ExcelDataPage from './components/ExcelDataPage';

const FILTERS = [
  { key: 'all', label: 'All Students' },
  { key: 'pass', label: '✅ Pass' },
  { key: 'fail', label: '❌ Fail' },
  { key: 'top', label: '🏆 Top (SGPA ≥ 7.5)' },
];

export default function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [backendUp, setBackendUp] = useState(false);
  const [semester, setSemester] = useState(null);
  const [filter, setFilter] = useState('all');
  const [activeView, setActiveView] = useState('overview');
  const [showUpload, setShowUpload] = useState(false);

  useEffect(() => {
    const init = async () => {
      const health = await checkHealth();
      setBackendUp(!!health);
      if (health?.hasData) {
        try {
          const d = await fetchData();
          if (d) {
            setData(d);
            setSemester(d.semesters?.[d.semesters.length - 1] || 1);
          }
        } catch { /* no data yet */ }
      }
      setLoading(false);
    };
    init();
  }, []);

  const loadData = useCallback(async () => {
    try {
      const d = await fetchData();
      if (d) {
        setData(d);
        setSemester(d.semesters?.[d.semesters.length - 1] || 1);
        setShowUpload(false);
      }
    } catch { /* no data yet */ }
  }, []);

  const onUploadSuccess = useCallback(() => {
    loadData();
  }, [loadData]);

  const analysis = useMemo(() => {
    if (!data?.analysis || !semester) return null;
    return data.analysis[String(semester)] || null;
  }, [data, semester]);

  const meta = data?.meta || {};
  const students = data?.students || [];
  const semesters = data?.semesters || [];

  if (loading) {
    return (
      <div className="min-h-screen bg-[#030712] flex items-center justify-center">
        <div className="text-center">
          <div className="w-12 h-12 rounded-2xl gradient-primary flex items-center justify-center mx-auto mb-4 animate-pulse">
            <GraduationCap size={24} className="text-white" />
          </div>
          <p className="text-slate-400 text-sm">Loading dashboard…</p>
        </div>
      </div>
    );
  }

  if (!backendUp || !data || showUpload) {
    return (
      <div className="min-h-screen bg-[#030712] relative">
        <div className="fixed inset-0 overflow-hidden pointer-events-none"></div>
        <div className="relative z-10 max-w-lg mx-auto px-4 pt-20 space-y-6">
          <div className="text-center space-y-3">
            <div className="w-16 h-16 rounded-2xl gradient-primary flex items-center justify-center mx-auto">
              <GraduationCap size={32} className="text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white">Academic Ledger Dashboard</h1>
            <p className="text-sm text-slate-400">Upload your SPPU MCA College Ledger PDF to generate a full analytics dashboard.</p>
          </div>
          {!backendUp && (
            <div className="flex items-center gap-2 justify-center text-xs text-red-400 bg-red-500/10 border border-red-500/20 rounded-xl px-3 py-2">
              <WifiOff size={14} />
              Python backend not running. Start it with: <code className="bg-slate-800 px-1.5 py-0.5 rounded font-mono">uvicorn main:app --reload</code>
            </div>
          )}
          {backendUp && <PDFUpload onUploadSuccess={onUploadSuccess} />}
          {data && (
            <button onClick={() => setShowUpload(false)} className="block mx-auto text-xs text-indigo-400 hover:text-indigo-300 transition-colors">
              ← Back to Dashboard
            </button>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#030712]">
      <div className="fixed inset-0 overflow-hidden pointer-events-none"></div>
      <div className="relative z-10">
        <header className="sticky top-0 z-50 glass border-b border-slate-800/80">
          <div className="max-w-screen-xl mx-auto px-4 sm:px-6">
            <div className="flex items-center justify-between h-14">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-xl gradient-primary flex items-center justify-center shrink-0">
                  <GraduationCap size={16} className="text-white" />
                </div>
                <div className="hidden sm:block">
                  <p className="text-xs font-bold text-white leading-tight">Academic Ledger Dashboard</p>
                  <p className="text-[10px] text-slate-500 leading-tight">{meta.college || ''}</p>
                </div>
              </div>
              <div className="flex items-center gap-1 glass-light rounded-xl p-1">
                {semesters.map(s => (
                  <button key={s} onClick={() => { setSemester(s); setFilter('all'); }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200
                      ${semester === s ? 'gradient-primary text-white shadow-lg shadow-indigo-500/20' : 'text-slate-400 hover:text-white'}`}>
                    Sem {s}
                  </button>
                ))}
              </div>
              <div className="flex items-center gap-2">
                <div className="flex items-center gap-1 glass-light rounded-xl p-1">
                  <button onClick={() => setActiveView('overview')} className={`p-1.5 rounded-lg transition-all ${activeView === 'overview' ? 'gradient-primary text-white' : 'text-slate-400 hover:text-white'}`}>
                    <BarChart2 size={14} />
                  </button>
                  <button onClick={() => setActiveView('table')} className={`p-1.5 rounded-lg transition-all ${activeView === 'table' ? 'gradient-primary text-white' : 'text-slate-400 hover:text-white'}`}>
                    <Table size={14} />
                  </button>                <button onClick={() => setActiveView('excel')} className={`p-1.5 rounded-lg transition-all ${activeView === 'excel' ? 'gradient-primary text-white' : 'text-slate-400 hover:text-white'}`} title="Excel Export">
                  <FileSpreadsheet size={14} />
                </button>                </div>
                <button onClick={() => setShowUpload(true)} className="p-1.5 rounded-lg glass-light text-slate-400 hover:text-indigo-400 transition-all">
                  <Upload size={14} />
                </button>
                <div className="flex items-center gap-1 text-[10px] text-emerald-400">
                  <Wifi size={10} />
                </div>
              </div>
            </div>
          </div>
        </header>

        <main className="max-w-screen-xl mx-auto px-4 sm:px-6 py-6 space-y-5">
          <div className="glass rounded-2xl px-5 py-3 flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-3">
              <BookOpen size={16} className="text-indigo-400 shrink-0" />
              <div>
                <p className="text-xs font-semibold text-white">{meta.university}</p>
                <p className="text-[11px] text-slate-500">{meta.program} · Exam: {meta.examPeriod} · Report: {meta.reportDate}</p>
              </div>
            </div>
            <span className="text-[10px] font-mono bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 px-2 py-1 rounded-lg">
              {meta.collegeCode}
            </span>
          </div>

          {analysis && activeView !== 'excel' && (
            <section className="animate-slide-up">
              <SummaryBar stats={analysis.stats} semester={semester} />
            </section>
          )}

          {activeView !== 'excel' && (
            <div className="flex items-center gap-2 flex-wrap">
              <Filter size={13} className="text-slate-500 shrink-0" />
              {FILTERS.map(f => (
                <button key={f.key} onClick={() => setFilter(f.key)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all duration-200 border
                    ${filter === f.key ? 'gradient-primary text-white border-transparent shadow-lg shadow-indigo-500/20' : 'glass-light text-slate-400 border-slate-700 hover:text-white hover:border-slate-500'}`}>
                  {f.label}
                </button>
              ))}
            </div>
          )}

          {activeView === 'overview' && analysis && (
            <div className="space-y-5 animate-fade-in">
              <SubjectChart subjects={analysis.subjects} />
              <SubjectAnalysisTable subjects={analysis.subjects} />
              <GradeInsights gradeData={analysis.gradeDistribution} topPerformers={analysis.topPerformers} insights={analysis.insights} />
            </div>
          )}

          {activeView === 'table' && (
            <div className="animate-fade-in">
              <StudentTable students={students} semester={semester} filter={filter} subjects={analysis?.subjects || []} />
            </div>
          )}

          {activeView === 'excel' && (
            <div className="animate-fade-in">
              <ExcelDataPage />
            </div>
          )}

          <footer className="text-center pt-4 pb-6">
            <p className="text-[11px] text-slate-600">
              Academic Ledger Dashboard · {meta.program} · {meta.examPeriod}
            </p>
          </footer>
        </main>
      </div>
    </div>
  );
}
