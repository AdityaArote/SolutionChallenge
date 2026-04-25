import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts';

export default function ShapChart({ shapData }) {
  if (!shapData || Object.keys(shapData).length === 0) {
    return <div className="text-gray-500 italic">No SHAP explanations available.</div>;
  }

  // shapData is like { "gender_Male": ["feat1", "feat2"], "gender_Female": [...] }
  return (
    <div className="space-y-6">
      <div className="bg-blue-50 text-blue-800 text-xs p-2 rounded-md font-medium text-center">
        Note: SHAP explanations computed on 5,000 sampled rows for performance.
      </div>
      
      {Object.entries(shapData).map(([group, features]) => {
        const chartData = features.map((f, i) => ({
          name: f,
          importance: features.length - i // dummy importance for ranking display
        })).reverse();
        
        return (
          <div key={group}>
            <h4 className="font-semibold text-sm text-gray-700 capitalize mb-2">{group.replace('_', ': ')}</h4>
            <div className="h-48">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart layout="vertical" data={chartData} margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                  <XAxis type="number" hide />
                  <YAxis dataKey="name" type="category" width={100} tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(value, name) => [`Rank ${(features.length - value) + 1}`, 'Importance']} />
                  <Bar dataKey="importance" fill="#4f46e5" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        );
      })}
    </div>
  );
}
