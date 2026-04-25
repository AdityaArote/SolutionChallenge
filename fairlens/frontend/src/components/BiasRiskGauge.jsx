import React from 'react';

export default function BiasRiskGauge({ score, riskLevel }) {
  let color = 'text-green-500';
  if (score > 30) color = 'text-yellow-500';
  if (score > 60) color = 'text-orange-500';
  if (score > 80) color = 'text-red-500';

  const rotation = (score / 100) * 180 - 90;

  return (
    <div className="flex flex-col items-center">
      <h3 className="font-semibold text-gray-500 mb-4 uppercase tracking-wider text-xs">Bias Risk Score</h3>
      <div className="relative w-48 h-24 overflow-hidden mb-4">
        {/* Semi-circle background */}
        <div className="absolute top-0 left-0 w-48 h-48 rounded-full border-8 border-gray-100 border-b-transparent border-r-transparent border-t-gray-100 transform -rotate-45" />
        
        {/* Gauge fill */}
        <div 
          className={`absolute top-0 left-0 w-48 h-48 rounded-full border-8 border-b-transparent border-r-transparent transition-transform duration-700 ease-out`}
          style={{ 
            borderColor: color.replace('text-', ''), // Rough map for raw CSS
            transform: `rotate(${rotation}deg)` 
          }}
        />
        <div className="absolute top-0 left-0 w-48 h-48 rounded-full border-8 border-transparent" />
      </div>
      
      <div className="absolute mt-12 text-center">
         <div className={`text-5xl font-black ${color}`}>{score.toFixed(1)}</div>
         <div className="text-sm font-bold mt-1 text-gray-400">{riskLevel}</div>
      </div>
    </div>
  );
}
