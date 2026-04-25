import React from 'react';

export default function FPFNGapPanel({ fpGap, fnGap }) {
  if (!fpGap && !fnGap) return null;
  
  const groups = Object.keys(fpGap || {});

  return (
    <div className="space-y-6">
      <h3 className="font-bold text-gray-500 mb-4 uppercase tracking-wider text-xs">Error Rate Disparities</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        
        {/* FP Gap */}
        {fpGap && (
          <div className="border border-gray-100 bg-gray-50 rounded-xl p-4">
             <h4 className="font-semibold text-sm mb-3 text-red-700">False Positive Gap</h4>
             <p className="text-xs text-gray-500 mb-3">Difference in rate of incorrect positive predictions.</p>
             <div className="space-y-4">
               {groups.map(g => {
                 const gapData = fpGap[g] || {};
                 const val = gapData.fp_gap || 0;
                 const isOutlier = Math.abs(val) > 0.1;
                 
                 return (
                   <div key={g}>
                     <div className="flex justify-between text-xs mb-1">
                       <span className="font-medium text-gray-700 truncate">{g}</span>
                       <span className={`font-bold ${isOutlier ? 'text-red-500' : 'text-gray-900'}`}>{val.toFixed(3)}</span>
                     </div>
                     <div className="w-full bg-gray-200 h-1.5 rounded-full overflow-hidden relative">
                       <div 
                         className={`absolute h-full ${isOutlier ? 'bg-red-500' : 'bg-green-500'}`} 
                         style={{ width: `${Math.min(Math.abs(val)*100*5, 100)}%`, left: 0 }} 
                       />
                     </div>
                   </div>
                 );
               })}
             </div>
             <div className="mt-4 border-t pt-2 text-xs text-gray-400">Threshold: ±0.1</div>
          </div>
        )}

        {/* FN Gap */}
        {fnGap && (
          <div className="border border-gray-100 bg-gray-50 rounded-xl p-4">
             <h4 className="font-semibold text-sm mb-3 text-orange-700">False Negative Gap</h4>
             <p className="text-xs text-gray-500 mb-3">Difference in rate of missed positive opportunities.</p>
             <div className="space-y-4">
               {groups.map(g => {
                 const gapData = fnGap[g] || {};
                 const val = gapData.fn_gap || 0;
                 const isOutlier = Math.abs(val) > 0.1;
                 
                 return (
                   <div key={g}>
                     <div className="flex justify-between text-xs mb-1">
                       <span className="font-medium text-gray-700 truncate">{g}</span>
                       <span className={`font-bold ${isOutlier ? 'text-orange-500' : 'text-gray-900'}`}>{val.toFixed(3)}</span>
                     </div>
                     <div className="w-full bg-gray-200 h-1.5 rounded-full overflow-hidden relative">
                       <div 
                         className={`absolute h-full ${isOutlier ? 'bg-orange-500' : 'bg-green-500'}`} 
                         style={{ width: `${Math.min(Math.abs(val)*100*5, 100)}%`, left: 0 }} 
                       />
                     </div>
                   </div>
                 );
               })}
             </div>
             <div className="mt-4 border-t pt-2 text-xs text-gray-400">Threshold: ±0.1</div>
          </div>
        )}

      </div>
    </div>
  );
}
