"""
metrics.py
Core analysis service for FairLens backend.

Orchestrates: fairness metric computation, proxy detection, dataset bias scanning,
risk sub-score computation, and audit JSON assembly.
"""
import pandas as pd
import numpy as np
import uuid
import datetime
import hashlib
import json
import sys
import os

from fairlearn.metrics import demographic_parity_difference, equalized_odds_difference

# Add project root to path so src/ modules can be imported
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.fairness_metrics.fairness_metrics_engine import (
    false_positive_gap,
    false_negative_gap,
    equalized_odds as compute_equalized_odds,
)
from src.preprocessing.dataset_bias_scanner import generate_bias_summary
from src.feature_bias_detection.proxy_feature_detector import mutual_information_analysis
from src.risk_scoring.fairness_risk_score import compute_all_scores


def detect_proxies(df, protected_cols, threshold=0.7):
    proxies = {}

    df_numeric = pd.DataFrame()
    for c in df.columns:
        if pd.api.types.is_numeric_dtype(df[c]):
            df_numeric[c] = df[c]
        else:
            df_numeric[c] = df[c].astype('category').cat.codes

    for col in protected_cols:
        if col not in df_numeric.columns:
            continue
        target = df_numeric[col]
        correlations = df_numeric.drop(columns=protected_cols, errors='ignore').corrwith(target)
        found = correlations[correlations.abs() > threshold].index.tolist()
        if found:
            proxies[col] = found
    return proxies


def compute_bias_risk_score(spd, eod, dir_ratio):
    """Legacy BRS (3-metric). Kept for backward compatibility."""
    spd_score = min(abs(spd) / 0.2, 1.0) * 100
    eod_score = min(abs(eod) / 0.2, 1.0) * 100
    dir_score = max(0, (0.8 - dir_ratio) / 0.8) * 100 if dir_ratio < 0.8 else 0
    return round(0.4 * spd_score + 0.4 * eod_score + 0.2 * dir_score, 1)


def get_risk_level(score):
    if score <= 30: return "LOW"
    if score <= 60: return "MEDIUM"
    if score <= 80: return "HIGH"
    return "CRITICAL"


def _to_native(obj):
    """Recursively convert numpy types to native python types for JSON serialization."""
    if isinstance(obj, dict):
        return {k: _to_native(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple, np.ndarray)):
        return [_to_native(i) for i in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32, float)):
        val = float(obj)
        if np.isnan(val) or np.isinf(val):
            return 0.0
        return val
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif pd.isna(obj):
        return None
    return obj


def analyze_dataset(session, min_rows_for_shap=5000):
    df = pd.read_csv(session['dataset_path'])

    pred_col = session.get('prediction_col')
    label_col = session.get('label_col')
    protected_cols = session.get('protected_cols', [])

    if not pred_col:
        raise ValueError("Prediction column not set.")

    # Binary predictions from probability scores
    y_prob = df[pred_col]
    y_pred = (y_prob >= 0.5).astype(int)
    y_true = df[label_col] if label_col and label_col in df.columns else y_pred

    # --- Core 3 metrics (fairlearn) ---
    metrics = {
        "statistical_parity_difference": {},
        "equal_opportunity_difference": {},
        "disparate_impact_ratio": {},
    }

    # --- Extended metrics (from src/) ---
    extended_metrics = {
        "false_positive_gap": {},
        "false_negative_gap": {},
        "equalized_odds": {},
    }

    max_spd, max_eod, min_dir = 0.0, 0.0, 1.0
    max_fp, max_fn = 0.0, 0.0

    for col in protected_cols:
        if col not in df.columns:
            continue
        group_series = df[col]

        spd = demographic_parity_difference(y_true, y_pred, sensitive_features=group_series)
        eod = equalized_odds_difference(y_true, y_pred, sensitive_features=group_series) if label_col else 0.0

        group_rates = df.groupby(col).apply(lambda x: (x[pred_col] >= 0.5).mean())
        dir_ratio = (group_rates.min() / max(group_rates.max(), 0.001)
                     if len(group_rates) > 1 else 1.0)

        metrics["statistical_parity_difference"][col] = round(float(spd), 3)
        metrics["equal_opportunity_difference"][col] = round(float(eod), 3)
        metrics["disparate_impact_ratio"][col] = round(float(dir_ratio), 3)

        # Extended metrics from new src/ functions
        if label_col and label_col in df.columns:
            fp = false_positive_gap(df, col, label_col, pred_col)
            fn = false_negative_gap(df, col, label_col, pred_col)
            eq = compute_equalized_odds(df, col, label_col, pred_col)
        else:
            fp = {"fp_gap": 0.0, "group_fpr": {}}
            fn = {"fn_gap": 0.0, "group_fnr": {}}
            eq = {"tpr_gap": 0.0, "fpr_gap": 0.0, "equalized_odds_diff": 0.0}

        extended_metrics["false_positive_gap"][col] = fp
        extended_metrics["false_negative_gap"][col] = fn
        extended_metrics["equalized_odds"][col] = eq

        max_spd = max(max_spd, abs(float(spd)))
        max_eod = max(max_eod, abs(float(eod)))
        min_dir = min(min_dir, float(dir_ratio))
        max_fp  = max(max_fp, fp.get("fp_gap", 0.0))
        max_fn  = max(max_fn, fn.get("fn_gap", 0.0))

    # Legacy BRS (backward compat)
    br_score = compute_bias_risk_score(max_spd, max_eod, min_dir)

    # Proxy detection
    proxies = detect_proxies(df, protected_cols)

    # Dataset bias summary
    try:
        dataset_summary = generate_bias_summary(df, protected_cols, label_col or "")
        representation_ratios = dataset_summary.get("representation_ratios", {})
        dataset_bias_score = dataset_summary.get("dataset_bias_score", 0.0)
    except Exception:
        representation_ratios = {}
        dataset_bias_score = 0.0

    # Mutual information for proxy score
    try:
        mi_scores = mutual_information_analysis(df, protected_cols)
    except Exception:
        mi_scores = {}

    # Granular sub-scores + final fairness index
    try:
        sub_scores = compute_all_scores(
            representation_ratios=representation_ratios,
            spd=max_spd,
            eod=max_eod,
            dir_ratio=min_dir,
            fp_gap=max_fp,
            fn_gap=max_fn,
            mi_scores=mi_scores,
        )
    except Exception:
        sub_scores = {
            "dataset_bias_score": dataset_bias_score,
            "model_bias_score": br_score,
            "proxy_feature_score": 0.0,
            "final_fairness_index": br_score,
            "deployment_readiness": {"risk_level": get_risk_level(br_score)},
        }

    # Fingerprint
    column_hash = hashlib.sha256(json.dumps(sorted(df.columns.tolist())).encode()).hexdigest()
    fingerprint = {"row_count": len(df), "column_hash": column_hash}

    audit_json = {
        "audit_id": str(uuid.uuid4()),
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "dataset_fingerprint": fingerprint,
        # Legacy single BRS (kept for backward compatibility with frontend)
        "bias_risk_score": br_score,
        "risk_level": get_risk_level(br_score),
        # Core metrics
        "metrics": metrics,
        # Extended metrics (new)
        "fp_gap": extended_metrics["false_positive_gap"],
        "fn_gap": extended_metrics["false_negative_gap"],
        "equalized_odds": extended_metrics["equalized_odds"],
        # Dataset analysis
        "dataset_summary": dataset_summary if 'dataset_summary' in dir() else {},
        "dataset_bias_score": dataset_bias_score,
        # Proxy analysis
        "proxy_variables": proxies,
        "mutual_information": mi_scores,
        # Granular sub-scores (new)
        "sub_scores": sub_scores,
        # Explainability (filled by explainer service)
        "shap_explanations": {},
        "probability_scores": y_prob.tolist(),
        # Compliance
        "eu_ai_act_checklist": [],
        "mitigation_simulations": [],
    }

    return _to_native(audit_json), df

