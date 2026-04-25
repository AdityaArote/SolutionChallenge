"""
mitigate.py
Router: POST /mitigate

Applies a selected bias mitigation strategy to the session's dataset
and returns updated fairness metrics showing the before/after comparison.

Supported strategies:
  - "oversample":               Pre-processing — minority class oversampling
  - "undersample":              Pre-processing — majority class undersampling
  - "reweight":                 Pre-processing — sample weight computation
  - "threshold_optimizer":      Post-processing — Fairlearn ThresholdOptimizer
  - "exponentiated_gradient":   In-processing — Fairlearn ExponentiatedGradient

Returns:
  {
    "strategy": str,
    "before": {col: {metric: value}},
    "after": {col: {metric: value}},
    "delta": {col: {metric: improvement}},
    "mitigated_dataset_shape": [rows, cols],
    "notes": str
  }
"""
from fastapi import APIRouter, HTTPException
from models.schemas import MitigateRequest
from db import get_session, load_audit, save_audit

import sys
import os
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.mitigation.bias_mitigation_engine import (
    oversampling,
    undersampling,
    compute_reweighting,
    equalized_odds_postprocessing,
    fairness_constrained_opt,
)
from src.fairness_metrics.fairness_metrics_engine import compute_all_metrics

router = APIRouter()


def _encode_for_model(df: pd.DataFrame, drop_cols: list) -> pd.DataFrame:
    """Encode all columns numerically for sklearn models."""
    X = df.drop(columns=[c for c in drop_cols if c in df.columns])
    out = {}
    for c in X.columns:
        if pd.api.types.is_numeric_dtype(X[c]):
            out[c] = X[c].fillna(0)
        else:
            out[c] = LabelEncoder().fit_transform(X[c].astype(str))
    return pd.DataFrame(out)


@router.post("/mitigate")
def mitigate_endpoint(req: MitigateRequest):
    """
    Apply a bias mitigation strategy and return before/after metrics comparison.
    """
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    protected_cols = session.get("protected_cols", [])
    label_col = session.get("label_col")
    pred_col = session.get("prediction_col")
    dataset_path = session.get("dataset_path")

    if not dataset_path:
        raise HTTPException(status_code=400, detail="No dataset uploaded")
    if not label_col:
        raise HTTPException(status_code=400, detail="Label column not configured")
    if not pred_col:
        raise HTTPException(status_code=400, detail="Prediction column not configured")
    if not protected_cols:
        raise HTTPException(status_code=400, detail="Protected columns not configured")

    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read dataset: {str(e)}")

    # Target protected column — use first if not specified
    target_col = req.protected_col or protected_cols[0]
    if target_col not in df.columns:
        raise HTTPException(status_code=400, detail=f"Protected col '{target_col}' not in dataset")

    # ---- BEFORE metrics ----
    before_metrics = compute_all_metrics(df, protected_cols, label_col, pred_col)

    strategy = req.strategy.lower().strip()
    notes = ""
    mitigated_df = df.copy()

    try:
        if strategy == "oversample":
            mitigated_df = oversampling(df, target_col, label_col)
            notes = (
                f"Minority class oversampled to match majority class size. "
                f"New dataset: {len(mitigated_df)} rows (was {len(df)})."
            )

        elif strategy == "undersample":
            mitigated_df = undersampling(df, target_col, label_col)
            notes = (
                f"Majority class undersampled to match minority class size. "
                f"New dataset: {len(mitigated_df)} rows (was {len(df)})."
            )

        elif strategy == "reweight":
            weights = compute_reweighting(df, target_col, label_col)
            # For reweighting, we simulate predictions by training a weighted LR model
            X_enc = _encode_for_model(df, [pred_col, label_col])
            y = df[label_col]
            lr = LogisticRegression(max_iter=500, random_state=42)
            lr.fit(X_enc, y, sample_weight=weights.values)
            mitigated_df = df.copy()
            mitigated_df[pred_col] = lr.predict_proba(X_enc)[:, 1]
            notes = (
                "Sample reweighting applied. Predictions re-computed from a reweighted "
                "LogisticRegression model. Group-level weights equalize joint distribution."
            )

        elif strategy in ("threshold_optimizer", "post_processing"):
            X_enc = _encode_for_model(df, [pred_col, label_col])
            y = df[label_col]
            sensitive = df[target_col]
            # Train a base model first
            base_lr = LogisticRegression(max_iter=500, random_state=42)
            base_lr.fit(X_enc, y)
            mitigated_model = equalized_odds_postprocessing(base_lr, X_enc, y, sensitive)
            mitigated_df = df.copy()
            mitigated_df[pred_col] = mitigated_model.predict(X_enc, sensitive_features=sensitive).astype(float)
            notes = (
                "ThresholdOptimizer (equalized_odds constraint) applied. "
                "Per-group decision thresholds adjusted post-hoc to equalize TPR and FPR."
            )

        elif strategy in ("exponentiated_gradient", "in_processing"):
            X_enc = _encode_for_model(df, [pred_col, label_col])
            y = df[label_col]
            sensitive = df[target_col]
            base_lr = LogisticRegression(max_iter=500, random_state=42)
            mitigated_model = fairness_constrained_opt(base_lr, X_enc, y, sensitive)
            mitigated_df = df.copy()
            mitigated_df[pred_col] = mitigated_model.predict(X_enc).astype(float)
            notes = (
                "ExponentiatedGradient with EqualizedOdds constraint applied. "
                "Model retrained with fairness built into the optimization objective."
            )

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown strategy '{strategy}'. Choose from: "
                       "oversample, undersample, reweight, threshold_optimizer, exponentiated_gradient"
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mitigation failed: {str(e)}")

    # ---- AFTER metrics ----
    after_metrics = compute_all_metrics(mitigated_df, protected_cols, label_col, pred_col)

    # ---- DELTA (improvement) ----
    # For SPD and gaps: lower = better. Negative delta = improvement.
    delta = {}
    for col in protected_cols:
        delta[col] = {}
        for metric_key in ["demographic_parity", "equal_opportunity", "disparate_impact_ratio",
                           "false_positive_gap", "false_negative_gap", "equalized_odds"]:
            b = before_metrics.get(col, {}).get(metric_key, {})
            a = after_metrics.get(col, {}).get(metric_key, {})
            # Primary scalar values for each metric
            primary_keys = {
                "demographic_parity": "spd",
                "equal_opportunity": "eod",
                "disparate_impact_ratio": "dir",
                "false_positive_gap": "fp_gap",
                "false_negative_gap": "fn_gap",
                "equalized_odds": "equalized_odds_diff",
            }
            pk = primary_keys.get(metric_key)
            if pk and pk in b and pk in a:
                delta[col][metric_key] = round(float(a[pk]) - float(b[pk]), 4)

    result = {
        "strategy": strategy,
        "target_protected_col": target_col,
        "before": before_metrics,
        "after": after_metrics,
        "delta": delta,
        "mitigated_dataset_shape": list(mitigated_df.shape),
        "original_dataset_shape": list(df.shape),
        "notes": notes,
    }

    # Save simulation result to audit
    try:
        audit = load_audit(req.session_id)
        if audit:
            if "mitigation_simulations" not in audit:
                audit["mitigation_simulations"] = []
            audit["mitigation_simulations"].append({
                "strategy": strategy,
                "target_col": target_col,
                "delta": delta,
                "notes": notes,
            })
            save_audit(req.session_id, audit)
    except Exception:
        pass

    return result
