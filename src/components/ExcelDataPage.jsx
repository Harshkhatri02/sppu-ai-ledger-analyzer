import { useState, useEffect } from 'react';
import { Download, Loader } from 'lucide-react';
import { fetchExcelData } from '../services/api';

export default function ExcelDataPage() {
  const [excelData, setExcelData] = useState(null);
  const [columns, setColumns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    const loadExcelData = async () => {
      try {
        setLoading(true);
        setError(null);
        const result = await fetchExcelData();
        
        if (result && result.status === 'success') {
          setExcelData(result.data);
          setColumns(result.columns);
        } else {
          setError(result?.message || 'Failed to load data');
        }
      } catch (err) {
        setError(err.message || 'Error fetching data');
      } finally {
        setLoading(false);
      }
    };

    loadExcelData();
  }, []);

  const handleDownloadExcel = async () => {
    if (!excelData) return;
    
    try {
      setDownloading(true);
      
      // Dynamic import of xlsx to keep bundle size small
      const XLSX = await import('xlsx');
      
      // Create workbook and worksheet
      const ws = XLSX.utils.json_to_sheet(excelData);
      
      // Auto-size columns based on content
      const colWidths = columns.map(col => {
        const maxLength = Math.max(
          col.length,
          ...excelData.map(row => String(row[col] || '').length)
        );
        return { wch: Math.min(maxLength + 2, 30) };
      });
      ws['!cols'] = colWidths;
      
      // Create workbook
      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(wb, ws, 'Academic Data');
      
      // Generate filename with timestamp
      const now = new Date();
      const timestamp = now.toISOString().split('T')[0];
      const filename = `academic-data-${timestamp}.xlsx`;
      
      // Write file
      XLSX.writeFile(wb, filename);
    } catch (err) {
      setError(`Download failed: ${err.message}`);
    } finally {
      setDownloading(false);
    }
  };

  if (loading) {
    return (
      <div className="glass rounded-2xl p-8 text-center">
        <div className="flex flex-col items-center gap-3">
          <Loader size={24} className="text-indigo-400 animate-spin" />
          <p className="text-slate-400 text-sm">Loading data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="glass rounded-2xl p-8">
        <div className="text-center text-red-400 text-sm">
          <p>Error: {error}</p>
        </div>
      </div>
    );
  }

  if (!excelData || excelData.length === 0) {
    return (
      <div className="glass rounded-2xl p-8 text-center text-slate-400 text-sm">
        No data available to export
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Header with Download Button */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white">Excel Data Export</h2>
          <p className="text-xs text-slate-400 mt-1">
            {excelData.length} record{excelData.length !== 1 ? 's' : ''} · {columns.length} fields
          </p>
        </div>
        <button
          onClick={handleDownloadExcel}
          disabled={downloading}
          className="flex items-center gap-2 px-4 py-2 gradient-primary text-white font-semibold rounded-lg 
            hover:shadow-lg hover:shadow-indigo-500/20 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {downloading ? (
            <>
              <Loader size={16} className="animate-spin" />
              Downloading...
            </>
          ) : (
            <>
              <Download size={16} />
              Download Excel
            </>
          )}
        </button>
      </div>

      {/* Data Table with Horizontal Scroll */}
      <div className="glass rounded-2xl overflow-hidden shadow-2xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs whitespace-nowrap">
            <thead>
              <tr className="bg-slate-800/80 text-slate-400 border-b border-slate-700/50 sticky top-0">
                {columns.map((col) => (
                  <th
                    key={col}
                    className="px-4 py-3 font-semibold min-w-max"
                  >
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50">
              {excelData.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30 transition-colors">
                  {columns.map((col) => {
                    const value = row[col];
                    const isAbsent = value === 'Absent';
                    const isFail = value === 'Fail';
                    const isPass = value === 'Pass';
                    
                    return (
                      <td key={col} className="px-4 py-2.5 min-w-max">
                        {isAbsent ? (
                          <span className="inline-block px-2.5 py-1 rounded bg-orange-500/20 text-orange-400 font-semibold">
                            {value}
                          </span>
                        ) : isFail ? (
                          <span className="inline-block px-2.5 py-1 rounded bg-red-500/20 text-red-400 font-semibold">
                            {value}
                          </span>
                        ) : isPass ? (
                          <span className="inline-block px-2.5 py-1 rounded bg-emerald-500/20 text-emerald-400 font-semibold">
                            {value}
                          </span>
                        ) : (
                          <span className={`${typeof value === 'number' ? 'text-slate-300' : 'text-slate-400'}`}>
                            {value || '-'}
                          </span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Footer Info */}
      <div className="text-center text-xs text-slate-500">
        <p>Showing all {excelData.length} records · Scroll horizontally to see all columns</p>
      </div>
    </div>
  );
}
