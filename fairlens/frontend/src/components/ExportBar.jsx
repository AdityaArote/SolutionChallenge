import React from 'react';
import { getExportUrl } from '../api';

export default function ExportBar({ sessionId }) {
  const handleExport = (type) => {
    window.open(getExportUrl(type, sessionId), '_blank');
  };

  return (
    <div className="flex space-x-3">
      <button 
        onClick={() => handleExport('json')}
        className="px-4 py-2 border rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors"
      >
        Export JSON
      </button>
      <button 
        onClick={() => handleExport('pdf')}
        className="px-4 py-2 bg-slate-900 text-white rounded-lg text-sm font-medium hover:bg-slate-800 transition-colors"
      >
        Download PDF Report
      </button>
    </div>
  );
}
