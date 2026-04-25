import React from 'react';

export default function DatasetImbalanceChart({ summary }) {
  if (!summary || !summary.representation_ratios) return null;

  const ratios = summary.representation_ratios;
  const groups = Object.keys(ratios);

  return (
    <div className="border border-gray-100 bg-gray-50 rounded-xl p-4">
      <h4 className="font-semibold text-sm mb-3">Dataset Imbalance</h4>
      <div className="space-y-4">
        {groups.map(g => {
          const ratioGroup = ratios[g] || {};
          const subGroups = Object.keys(ratioGroup);
          
          return (
            <div key={g} className="mb-4">
              <h5 className="text-xs font-medium text-gray-500 mb-2 uppercase">{g} Representation</h5>
              {subGroups.map(sg => {
                const val = ratioGroup[sg];
                // 1.0 is perfectly balanced relative to total classes
                // > 1.25 is over-represented, < 0.8 is under-represented
                const isOutlier = val < 0.8 || val > 1.25;
                const percent = Math.min(val * 50, 100); // 1.0 -> 50% width
                
                return (
                  <div key={sg} className="mb-2">
                    <div className="flex justify-between text-xs mb-1">
                      <span className="font-medium text-gray-700 truncate">{sg}</span>
                      <span className={`font-bold ${isOutlier ? 'text-red-500' : 'text-gray-900'}`}>
                        {val.toFixed(2)}x
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 h-1.5 rounded-full overflow-hidden relative">
                      <div 
                         className={`absolute h-full ${isOutlier ? 'bg-orange-500' : 'bg-blue-500'}`} 
                         style={{ width: `${percent}%`, left: 0 }} 
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          );
        })}
      </div>
      
      {summary.missing_groups && Object.keys(summary.missing_groups).length > 0 && (
        <div className="mt-4 border-t pt-3">
           <h5 className="text-xs font-medium text-red-500 mb-1 uppercase">Missing Groups Detected!</h5>
           {Object.entries(summary.missing_groups).map(([col, missing]) => (
              <div key={col} className="text-xs text-red-700 bg-red-50 px-2 py-1 rounded mb-1">
                 {col}: {missing.join(', ')}
              </div>
           ))}
        </div>
      )}
      <div className="mt-2 text-xs text-gray-400">
        Ideal ratio is 1.0. High risk if &lt; 0.8 or &gt; 1.25.
      </div>
    </div>
  );
}
