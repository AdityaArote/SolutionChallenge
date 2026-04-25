import React from 'react';

export default function RiskSubScoreCard({ subScores }) {
  if (!subScores) return null;

  const scoreItems = [
    { label: "Dataset Bias", key: "dataset_bias_score", desc: "Representation & class imbalance" },
    { label: "Model Bias", key: "model_bias_score", desc: "Performance disparities (SPD, EOD)" },
    { label: "Proxy Feature Risk", key: "proxy_feature_score", desc: "Correlations with protected attributes" }
  ];

  return (
    <div className="border border-gray-100 bg-white rounded-xl p-4 shadow-sm h-full flex flex-col justify-between">
      <div>
        <h4 className="font-semibold text-sm mb-4 text-gray-800">Risk Composition</h4>
        <div className="space-y-4">
          {scoreItems.map(item => {
            const val = subScores[item.key] || 0;
            const color = val > 70 ? 'bg-red-500' : val > 40 ? 'bg-orange-400' : 'bg-green-500';
            
            return (
              <div key={item.key}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="font-medium text-gray-700" title={item.desc}>{item.label}</span>
                  <span className="font-bold text-gray-900">{val.toFixed(1)}</span>
                </div>
                <div className="w-full bg-gray-200 h-2 rounded-full overflow-hidden">
                  <div className={`h-full ${color}`} style={{ width: `${Math.min(val, 100)}%` }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>
      
      {subScores.final_fairness_index && (
         <div className="mt-6 pt-4 border-t flex justify-between items-center">
            <span className="text-xs font-bold text-gray-600 uppercase">Composite Index</span>
            <span className="text-xl font-bold">{subScores.final_fairness_index.toFixed(1)}</span>
         </div>
      )}
    </div>
  );
}
