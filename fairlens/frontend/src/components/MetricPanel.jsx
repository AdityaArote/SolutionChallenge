import React from 'react';

export default function MetricPanel({ metrics, proxies }) {
  const { statistical_parity_difference, equal_opportunity_difference, disparate_impact_ratio } = metrics;
  
  const groups = Object.keys(statistical_parity_difference || {});

  return (
    <div className="space-y-6">
      <h3 className="font-bold text-gray-500 mb-4 uppercase tracking-wider text-xs">Metric Details</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {['statistical_parity_difference', 'equal_opportunity_difference', 'disparate_impact_ratio'].map(mKey => (
          <div key={mKey} className="border border-gray-100 bg-gray-50 rounded-xl p-4">
            <h4 className="font-semibold text-sm mb-3">
              {mKey.split('_').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ')}
            </h4>
            
            <div className="space-y-4">
              {groups.map(g => {
                const val = metrics[mKey][g] || 0;
                let isOutlier = false;
                if (mKey.includes('difference') && Math.abs(val) > 0.1) isOutlier = true;
                if (mKey.includes('ratio') && val < 0.8) isOutlier = true;
                
                return (
                  <div key={g}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="font-medium text-gray-700 truncate">{g}</span>
                      <span className={`font-bold ${isOutlier ? 'text-red-500' : 'text-gray-900'}`}>{val.toFixed(3)}</span>
                    </div>
                    {/* Visual Bar */}
                    <div className="w-full bg-gray-200 h-1.5 rounded-full overflow-hidden relative">
                       <div 
                         className={`absolute h-full ${isOutlier ? 'bg-red-500' : 'bg-green-500'}`} 
                         style={{ 
                            width: mKey.includes('ratio') ? `${Math.min(val*100, 100)}%` : `${Math.min(Math.abs(val)*100*5, 100)}%`,
                            left: mKey.includes('difference') && val < 0 ? 'auto' : 0,
                            right: mKey.includes('difference') && val < 0 ? 0 : 'auto',
                         }} 
                       />
                    </div>
                  </div>
                );
              })}
            </div>
            
            <div className="mt-4 border-t pt-2 text-xs text-gray-400">
              {mKey.includes('difference') ? 'Threshold: ±0.1' : 'Threshold: < 0.8'}
            </div>
          </div>
        ))}
      </div>

      {proxies && Object.keys(proxies).length > 0 && (
        <div className="mt-6">
          <h4 className="font-semibold text-sm mb-2 text-gray-700">Proxy Variables Detected:</h4>
          <div className="flex flex-wrap gap-2">
            {Object.entries(proxies).map(([attr, proxyList]) => (
              proxyList.map(p => (
                <span key={`${attr}-${p}`} className="bg-red-50 text-red-700 border border-red-200 px-2 py-1 rounded text-xs font-medium">
                  {p} (proxies {attr})
                </span>
              ))
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
