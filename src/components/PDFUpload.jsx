import { useState } from 'react';
import { Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import { uploadFile } from '../services/api';

export default function PDFUpload({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  const handleHandle = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true);
    else if (e.type === 'dragleave' || e.type === 'drop') setDragActive(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) setFile(e.target.files[0]);
  };

  const submitFile = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const res = await uploadFile(file);
      if (res.status === 'success') {
        onUploadSuccess();
      } else {
        setError(res.message);
      }
    } catch {
      setError('Network error or server down');
    }
    setUploading(false);
  };

  return (
    <div className="glass rounded-2xl p-6 text-center shadow-2xl relative overflow-hidden">
      {!file ? (
        <form onDragEnter={handleHandle} onDragLeave={handleHandle} onDragOver={handleHandle} onDrop={handleDrop}>
          <div className={`border-2 border-dashed rounded-xl p-8 transition-all ${dragActive ? 'border-primary bg-primary/10' : 'border-slate-700 hover:border-slate-500'}`}>
            <Upload size={32} className={`mx-auto mb-4 ${dragActive ? 'text-primary' : 'text-slate-400'}`} />
            <p className="text-sm font-semibold text-white">Drag & Drop your SPPU PDF</p>
            <p className="text-xs text-slate-400 mt-1 mb-4">Must be a college ledger PDF format</p>
            <input type="file" id="file" accept="application/pdf" className="hidden" onChange={handleChange} />
            <label htmlFor="file" className="cursor-pointer bg-slate-800 hover:bg-slate-700 text-white text-xs px-4 py-2 rounded-lg font-semibold transition-colors">
              Browse Files
            </label>
          </div>
        </form>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center gap-3 p-4 glass-light rounded-xl border border-slate-700">
            <div className="w-10 h-10 rounded-lg bg-indigo-500/20 text-indigo-400 flex items-center justify-center shrink-0">
               <FileText size={20} />
            </div>
            <div className="flex-1 text-left truncate">
              <p className="text-sm font-semibold text-white truncate">{file.name}</p>
              <p className="text-xs text-slate-400">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
          </div>
          
          {error && (
            <div className="flex items-center gap-2 text-xs text-red-400 bg-red-500/10 p-3 rounded-lg text-left">
              <AlertCircle size={14} className="shrink-0" />
              {error}
            </div>
          )}

          <div className="flex gap-2">
            <button onClick={() => setFile(null)} disabled={uploading} className="flex-1 px-4 py-2 text-xs font-semibold rounded-lg bg-slate-800 hover:bg-slate-700 text-white transition-colors disabled:opacity-50">
              Cancel
            </button>
            <button onClick={submitFile} disabled={uploading} className="flex-[2] flex items-center justify-center gap-2 px-4 py-2 text-xs font-semibold rounded-lg gradient-primary text-white hover:opacity-90 transition-opacity disabled:opacity-50">
              {uploading ? (
                <>
                  <div className="w-3.5 h-3.5 rounded-full border-2 border-white/30 border-t-white animate-spin" />
                  Processing PDF...
                </>
              ) : (
                <>
                   <CheckCircle size={14} /> Process Ledger
                </>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
