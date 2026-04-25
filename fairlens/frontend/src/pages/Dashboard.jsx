import React, { useEffect, useState } from 'react';
import { analyzeDataset } from '../api';
import ExportBar from '../components/ExportBar';
import MetricPanel from '../components/MetricPanel';
import BiasRiskGauge from '../components/BiasRiskGauge';
import MitigationSlider from '../components/MitigationSlider';
import ShapChart from '../components/ShapChart';
import DatasetImbalanceChart from '../components/DatasetImbalanceChart';
import FPFNGapPanel from '../components/FPFNGapPanel';
import RiskSubScoreCard from '../components/RiskSubScoreCard';

export default function Dashboard({ sessionId }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    analyzeDataset(sessionId)
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [sessionId]);

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center bg-background text-text-light relative z-10">
      <div className="flex flex-col items-center gap-6">
        <div className="relative flex h-12 w-12">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent opacity-20"></span>
          <span className="relative inline-flex rounded-full h-12 w-12 bg-accent opacity-80 flex items-center justify-center">
            <div className="w-4 h-4 bg-background rounded-full"></div>
          </span>
        </div>
        <div className="font-mono text-sm tracking-widest text-accent uppercase animate-pulse">Running Neural Audits...</div>
      </div>
    </div>
  );

  if (error) return (
    <div className="min-h-screen flex items-center justify-center relative z-10">
      <div className="glass-card p-12 text-center">
        <div className="text-red-500 font-mono text-sm uppercase tracking-widest mb-4">Critical System Error</div>
        <div className="text-text-light font-sans text-xl">{error}</div>
      </div>
    </div>
  );

  if (!data) return null;

  return (
    <div className="w-full max-w-7xl mx-auto py-12 px-6 relative z-10 space-y-8">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6 border-b border-white/10 pb-8">
        <div>
          <h2 className="font-serif italic font-bold text-4xl text-text-light mb-2">Audit Telemetry</h2>
          <p className="font-mono text-xs text-text-muted uppercase tracking-widest">SESSION ID: {data.audit_id}</p>
        </div>
        {/* We would need to style ExportBar too, but keeping it simple */}
        <div className="bg-surface-dark border border-white/5 rounded-full px-2 py-1">
          <ExportBar sessionId={sessionId} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 space-y-8">
          <div className="glass-card p-8 flex flex-col items-center justify-center h-[350px]">
            <h3 className="font-mono text-xs uppercase tracking-widest text-text-muted self-start mb-4">Risk Index</h3>
            <BiasRiskGauge score={data.bias_risk_score} riskLevel={data.risk_level} />
          </div>
          <div className="glass-card p-0 overflow-hidden">
            <RiskSubScoreCard subScores={data.sub_scores} />
          </div>
        </div>
        
        <div className="lg:col-span-2 space-y-8">
          <div className="glass-card p-8">
            <h3 className="font-mono text-xs uppercase tracking-widest text-text-muted mb-6">Disparity Matrix</h3>
            <div className="filter invert hue-rotate-180 opacity-90"><MetricPanel metrics={data.metrics} proxies={data.proxy_variables} /></div>
          </div>
          <div className="glass-card p-8">
            <h3 className="font-mono text-xs uppercase tracking-widest text-text-muted mb-6">Error Rate Analysis</h3>
            <div className="filter invert hue-rotate-180 opacity-90"><FPFNGapPanel fpGap={data.fp_gap} fnGap={data.fn_gap} /></div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="glass-card p-8">
          <h3 className="font-sans font-bold text-2xl text-text-light mb-2">Drivers of Disparity</h3>
          <p className="font-mono text-xs text-text-muted mb-8 uppercase tracking-wider">SHAP Global Importance</p>
          <div className="filter invert hue-rotate-180 opacity-90"><ShapChart shapData={data.shap_explanations} /></div>
        </div>

        <div className="glass-card p-8">
          <h3 className="font-sans font-bold text-2xl text-text-light mb-2">Mitigation Simulator</h3>
          <p className="font-mono text-xs text-text-muted mb-8 uppercase tracking-wider">Threshold Reweighting Matrix</p>
          <div className="filter invert hue-rotate-180 opacity-90"><MitigationSlider sessionId={sessionId} initialData={data} /></div>
        </div>
      </div>
    </div>
  );
}
