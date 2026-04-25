import React, { useState } from 'react';
import { uploadDataset, configureSession } from '../api';
import { UploadCloud, FileType, CheckCircle2, AlertCircle } from 'lucide-react';

export default function Upload({ onConfigured }) {
  const [file, setFile] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [columns, setColumns] = useState([]);
  const [warnings, setWarnings] = useState([]);
  const [isDemo, setIsDemo] = useState(false);
  
  const [config, setConfig] = useState({
    prediction_col: '',
    label_col: '',
    protected_cols: []
  });

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    
    if (file.name && file.name.toLowerCase().includes('demo') || file.name.includes('synthetic')) {
       setIsDemo(true);
    } else {
       setIsDemo(false);
    }

    try {
      const res = await uploadDataset(file);
      setSessionId(res.session_id);
      setColumns(res.columns);
      setWarnings(res.warnings || []);
    } catch (err) {
      alert("Upload failed: " + (err.response?.data?.detail || err.message));
    }
  };

  const handleConfigure = async () => {
    try {
      await configureSession({
        session_id: sessionId,
        ...config
      });
      onConfigured(sessionId);
    } catch (err) {
      alert("Configuration failed: " + (err.response?.data?.detail || err.message));
    }
  };

  const toggleProtectedCol = (col) => {
    setConfig(prev => ({
      ...prev,
      protected_cols: prev.protected_cols.includes(col)
        ? prev.protected_cols.filter(c => c !== col)
        : [...prev.protected_cols, col]
    }));
  };

  if (!sessionId) {
    return (
      <div className="w-full max-w-2xl mx-auto py-24 px-6 relative z-10" id="upload-section">
        <div className="glass-card p-10 flex flex-col items-center">
          <h2 className="font-serif italic font-bold text-4xl text-text-light mb-4">Initialize Audit</h2>
          <p className="text-text-muted text-center max-w-md mb-8 font-mono text-sm">Upload your model's prediction dataset. Must include probabilities (0.0-1.0) and demographic features.</p>
          
          <form onSubmit={handleUpload} className="w-full space-y-6">
            <label className="border border-dashed border-white/20 rounded-3xl p-12 flex flex-col items-center justify-center cursor-pointer hover:bg-white/5 hover:border-accent transition-colors">
              <UploadCloud className="w-12 h-12 text-accent mb-4" />
              <span className="font-sans font-medium text-text-light mb-2">Select CSV File</span>
              <span className="font-mono text-xs text-text-muted">{file ? file.name : "No file chosen"}</span>
              <input 
                type="file" 
                accept=".csv"
                onChange={e => setFile(e.target.files[0])}
                className="hidden"
              />
            </label>
            <button 
              type="submit" 
              disabled={!file}
              className="magnetic-btn w-full bg-accent text-background font-bold py-4 rounded-full disabled:opacity-50 disabled:hover:scale-100 transition-all"
            >
              Analyze CSV
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full max-w-3xl mx-auto py-24 px-6 relative z-10" id="config-section">
      <div className="glass-card p-10 space-y-8">
        
        <div className="flex items-center justify-between border-b border-white/10 pb-6">
           <h2 className="font-serif italic font-bold text-3xl text-text-light">Configure Parameters</h2>
           {isDemo && (
               <span className="flex items-center gap-2 bg-accent/20 text-accent text-xs font-mono px-4 py-2 rounded-full border border-accent/30 uppercase tracking-widest">
                 <AlertCircle className="w-4 h-4" /> Demo Mode
               </span>
           )}
        </div>
        
        {warnings.length > 0 && (
          <div className="bg-red-500/10 border border-red-500/30 text-red-400 p-6 rounded-2xl">
            <h4 className="font-bold font-sans mb-2 flex items-center gap-2"><AlertCircle className="w-5 h-5"/> Warnings:</h4>
            <ul className="list-disc pl-6 text-sm font-mono space-y-2 opacity-80">
              {warnings.map((w, i) => <li key={i}>{w}</li>)}
            </ul>
          </div>
        )}

        <div className="space-y-6">
          <div className="space-y-2">
            <label className="font-mono text-xs uppercase tracking-widest text-text-muted">Prediction Column (0-1)</label>
            <select 
              className="w-full bg-[#111118] border border-white/10 text-text-light rounded-xl p-4 focus:ring-1 focus:ring-accent focus:border-accent outline-none font-mono text-sm appearance-none"
              value={config.prediction_col}
              onChange={e => setConfig({...config, prediction_col: e.target.value})}
            >
              <option value="">-- Select Column --</option>
              {columns.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>

          <div className="space-y-2">
             <label className="font-mono text-xs uppercase tracking-widest text-text-muted">Ground Truth Label (Optional)</label>
            <select 
              className="w-full bg-[#111118] border border-white/10 text-text-light rounded-xl p-4 focus:ring-1 focus:ring-accent focus:border-accent outline-none font-mono text-sm appearance-none"
              value={config.label_col}
              onChange={e => setConfig({...config, label_col: e.target.value})}
            >
              <option value="">-- None --</option>
              {columns.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>

          <div className="space-y-3">
            <label className="font-mono text-xs uppercase tracking-widest text-text-muted">Protected Attributes (Select Multiple)</label>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 max-h-64 overflow-y-auto pr-2">
              {columns.map(c => (
                <label key={c} className={`flex items-center space-x-3 text-sm p-4 rounded-xl border cursor-pointer transition-all ${config.protected_cols.includes(c) ? 'bg-accent/10 border-accent/50 text-accent' : 'bg-[#111118] border-white/5 text-text-muted hover:border-white/20'}`}>
                  <input 
                    type="checkbox" 
                    checked={config.protected_cols.includes(c)}
                    onChange={() => toggleProtectedCol(c)}
                    className="hidden"
                  />
                  {config.protected_cols.includes(c) && <CheckCircle2 className="w-4 h-4" />}
                  <span className="font-mono text-xs truncate">{c}</span>
                </label>
              ))}
            </div>
          </div>
        </div>

        <button 
          onClick={handleConfigure}
          disabled={!config.prediction_col || config.protected_cols.length === 0}
          className="magnetic-btn w-full bg-accent text-background font-bold py-4 rounded-full hover:bg-accent/90 disabled:opacity-50 transition-colors mt-8 flex justify-center items-center gap-2"
        >
          Initialize Audit Protocol
        </button>
      </div>
    </div>
  );
}
