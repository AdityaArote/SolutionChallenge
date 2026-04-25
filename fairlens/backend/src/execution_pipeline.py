"""
execution_pipeline.py

The main orchestration pipeline for FairLens.
Executes the full 12-step bias detection, explanation, and mitigation flow
locally without needing the FastAPI backend. Ideal for CI/CD integration.

Usage:
    python execution_pipeline.py --data ../dataset/loan_approval_synthetic.csv \
        --protected race gender --label loan_approved --pred model_prediction
"""

import argparse
import pandas as pd
import json
import time

from preprocessing.dataset_bias_scanner import generate_bias_summary
from feature_bias_detection.proxy_feature_detector import mutual_information_analysis, proxy_risk_score
from fairness_metrics.fairness_metrics_engine import compute_all_metrics
from explainability.explainability_engine import explain_from_dataframe
from risk_scoring.fairness_risk_score import compute_all_scores
from mitigation.bias_mitigation_engine import oversampling, reweighting_metrics_wrapper

def run_pipeline(dataset_path, protected_cols, label_col, pred_col, mitigate=False):
    print(f"\n[{time.strftime('%H:%M:%S')}] 🚀 Initializing FairLens Execution Pipeline...")
    
    # 1. Load Data
    try:
        df = pd.read_csv(dataset_path)
        print(f"[{time.strftime('%H:%M:%S')}] ✓ Loaded dataset: {dataset_path} ({len(df)} rows)")
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return

    # 2. Dataset Bias & Imbalance
    print(f"[{time.strftime('%H:%M:%S')}] 🔍 Scanning for dataset representation bias...")
    dataset_summary = generate_bias_summary(df, protected_cols, label_col)
    
    # 3. Proxy Feature Detection
    print(f"[{time.strftime('%H:%M:%S')}] 🕵️  Detecting proxy features via Mutual Information...")
    mi_scores = mutual_information_analysis(df, protected_cols)
    proxy_risk = proxy_risk_score(df, protected_cols)
    
    # 4. Core Fairness Metrics
    print(f"[{time.strftime('%H:%M:%S')}] 📊 Computing fairness metrics (SPD, EOD, DIR, Gaps)...")
    metrics = compute_all_metrics(df, protected_cols, label_col, pred_col)
    
    # Extract max disparities for risk scoring
    max_spd, max_eod, min_dir, max_fp, max_fn = 0.0, 0.0, 1.0, 0.0, 0.0
    for col in protected_cols:
        col_m = metrics.get(col, {})
        max_spd = max(max_spd, abs(col_m.get("demographic_parity", {}).get("spd", 0)))
        max_eod = max(max_eod, abs(col_m.get("equal_opportunity", {}).get("eod", 0)))
        min_dir = min(min_dir, col_m.get("disparate_impact_ratio", {}).get("dir", 1.0))
        max_fp = max(max_fp, col_m.get("false_positive_gap", {}).get("fp_gap", 0))
        max_fn = max(max_fn, col_m.get("false_negative_gap", {}).get("fn_gap", 0))

    # 5. Risk Scoring
    print(f"[{time.strftime('%H:%M:%S')}] ⚖️  Calculating Composite Fairness Index...")
    risk_scores = compute_all_scores(
        representation_ratios=dataset_summary.get("representation_ratios", {}),
        spd=max_spd, eod=max_eod, dir_ratio=min_dir,
        fp_gap=max_fp, fn_gap=max_fn,
        mi_scores=mi_scores
    )
    
    # 6. Explainability (SHAP)
    print(f"[{time.strftime('%H:%M:%S')}] 🧠 Generating SHAP explainability (Global & Per-Group)...")
    shap_results = explain_from_dataframe(df, pred_col, protected_cols, label_col)
    global_shap = shap_results["global_shap"]
    group_shap = shap_results["group_shap"]

    # 7. Mitigation Simulation (Optional)
    mitigation_results = None
    if mitigate:
        print(f"[{time.strftime('%H:%M:%S')}] 🛡️  Simulating Bias Mitigation (Reweighting)...")
        target_col = protected_cols[0]
        try:
            # Using our reweighting wrapper
            reweighted_metrics = reweighting_metrics_wrapper(df, target_col, label_col, pred_col)
            mitigation_results = {
                "strategy": "reweight",
                "target_col": target_col,
                "metrics_after": reweighted_metrics
            }
        except Exception as e:
            print(f"    ⚠️ Mitigation failed: {e}")

    # 8. Report Assembly
    print(f"[{time.strftime('%H:%M:%S')}] 📝 Assembling Final Audit Report...")
    report = {
        "dataset_bias": dataset_summary,
        "proxy_analysis": {
            "risk_score": proxy_risk,
            "mutual_information": mi_scores
        },
        "metrics": metrics,
        "risk_scores": risk_scores,
        "explainability": {
            "global_importance": global_shap,
            "group_disparity_drivers": group_shap
        },
        "mitigation_simulation": mitigation_results
    }
    
    # Print Summary
    print("\n" + "="*50)
    print(" 🏆 FAIRLENS AUDIT COMPLETE ")
    print("="*50)
    print(f" Composite Index:  {risk_scores['final_fairness_index']:.1f}/100")
    print(f" Risk Level:       {risk_scores['deployment_readiness']['risk_level']}")
    print(f" Dataset Bias:     {risk_scores['dataset_bias_score']:.1f}")
    print(f" Model Bias:       {risk_scores['model_bias_score']:.1f}")
    print(f" Proxy Risk:       {risk_scores['proxy_feature_score']:.1f}")
    if mitigate and mitigation_results:
        print(f" Mitigation:       Reweighting simulated on '{mitigation_results['target_col']}'")
    print("="*50 + "\n")
    
    # Sanitize dictionary for JSON serialization (convert numpy types)
    import numpy as np
    def convert_numpy(obj):
        if isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy(v) for v in obj]
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        return obj

    report_safe = convert_numpy(report)

    # Save JSON
    out_file = "fairlens_audit_report.json"
    with open(out_file, "w") as f:
        json.dump(report_safe, f, indent=2)
    print(f"📄 Full JSON report saved to: {out_file}\n")
    
    return report_safe

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FairLens Execution Pipeline")
    parser.add_argument("--data", required=True, help="Path to dataset CSV")
    parser.add_argument("--protected", nargs="+", required=True, help="Protected columns")
    parser.add_argument("--label", required=True, help="Label column")
    parser.add_argument("--pred", required=True, help="Prediction column")
    parser.add_argument("--mitigate", action="store_true", help="Run mitigation simulation")
    
    args = parser.parse_args()
    
    run_pipeline(
        dataset_path=args.data,
        protected_cols=args.protected,
        label_col=args.label,
        pred_col=args.pred,
        mitigate=args.mitigate
    )
