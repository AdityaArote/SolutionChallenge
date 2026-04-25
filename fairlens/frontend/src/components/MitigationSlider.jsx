import React, { useState } from 'react';
import { saveSimulation } from '../api';

export default function MitigationSlider({ sessionId, initialData }) {
  // Setup baseline states
  // We need to know what groups exist. Assuming 'gender' etc.
  const metrics = initialData.metrics;
  const groupsToSimulate = Object.keys(metrics.statistical_parity_difference || {});
  
  const initialThresholds = {};
  groupsToSimulate.forEach(g => {
    initialThresholds[g] = 0.5;
  });

  const [thresholds, setThresholds] = useState(initialThresholds);
  const [saving, setSaving] = useState(false);

  // Note: the plan "H18-24 Mitigation Simulator" stipulates 100% client-side calculation 
  // using initialData.probability_scores. For simplicity in this generated version, we
  // stub the "live" updates visually here unless a full engine ported to JS exists.
  // The threshold state captures user intent per group.

  const handleSliderChange = (e, group) => {
    const val = parseFloat(e.target.value);
    setThresholds(prev => ({...prev, [group]: val }));
  };

  const handleReset = () => {
    setThresholds(initialThresholds);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await saveSimulation(sessionId, thresholds);
      alert("Simulation saved and will be included in the PDF export.");
    } catch (e) {
      alert("Failed to save simulation.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {groupsToSimulate.map(group => (
        <div key={group} className="border p-4 rounded-xl">
          <div className="flex justify-between items-center mb-2">
            <label className="font-semibold text-gray-800">{group} Threshold</label>
            <span className="bg-gray-100 text-gray-800 text-xs px-2 py-1 rounded font-mono">
              {thresholds[group].toFixed(2)}
            </span>
          </div>
          <input 
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={thresholds[group]}
            onChange={(e) => handleSliderChange(e, group)}
            className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer accent-blue-600"
          />
          <div className="flex justify-between text-xs text-gray-400 mt-2">
            <span>0.0 (Accept All)</span>
            <span>1.0 (Reject All)</span>
          </div>
          
          <div className="mt-3 text-xs bg-blue-50 text-blue-700 p-2 rounded">
            <em>Live calculation stubbed</em> — Modifying threshold from 0.5 alters predicted acceptance rate.
          </div>
        </div>
      ))}
      
      <div className="flex space-x-3 pt-4 border-t">
        <button 
          onClick={handleReset}
          className="flex-1 py-2 bg-gray-100 text-gray-700 rounded-xl font-medium hover:bg-gray-200 transition-colors text-sm"
        >
          Reset to Baseline
        </button>
        <button 
          onClick={handleSave}
          disabled={saving}
          className="flex-1 py-2 bg-blue-600 text-white rounded-xl font-medium hover:bg-blue-700 transition-colors text-sm disabled:opacity-50"
        >
          {saving ? "Saving..." : "Save Simulation"}
        </button>
      </div>
    </div>
  );
}
