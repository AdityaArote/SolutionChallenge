"""
proxy_analysis.py
Router: GET /proxy_analysis?sid={session_id}

Returns proxy feature detection analysis including:
  - Feature-to-protected-attribute correlations (Pearson, threshold-based)
  - Mutual information scores (sklearn mutual_info_classif)
  - Per-column proxy risk score (0-100)
  - Overall proxy feature risk score

Uses the existing session's dataset_path and protected_cols config.
Does NOT require a prediction/label column — runs on the raw dataset.
"""
from fastapi import APIRouter, HTTPException
from db import get_session, load_audit, save_audit

import sys
import os

_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.feature_bias_detection.proxy_feature_detector import (
    compute_feature_correlation,
    mutual_information_analysis,
    proxy_risk_score,
)

import pandas as pd

router = APIRouter()


@router.get("/proxy_analysis")
def proxy_analysis(sid: str, correlation_threshold: float = 0.7):
    """
    Returns proxy feature analysis for the given session.

    Query params:
      sid (str): Session ID from /upload
      correlation_threshold (float): Pearson |r| threshold for flagging proxies.
                                     Default 0.7. Lowering catches subtler proxies.

    Returns:
      {
        "correlation_proxies": {protected_col: {feature: corr_value}},
        "mutual_information": {protected_col: {feature: mi_score}},
        "proxy_risk_score": float (0-100),
        "high_risk_features": [str],
        "summary": str
      }
    """
    session = get_session(sid)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    protected_cols = session.get("protected_cols")
    dataset_path = session.get("dataset_path")

    if not dataset_path:
        raise HTTPException(status_code=400, detail="No dataset uploaded for this session")

    if not protected_cols:
        raise HTTPException(
            status_code=400,
            detail="Protected columns not configured. Call /configure first."
        )

    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read dataset: {str(e)}")

    # Validate columns exist
    missing_cols = [c for c in protected_cols if c not in df.columns]
    if missing_cols:
        raise HTTPException(
            status_code=400,
            detail=f"Protected columns not found in dataset: {missing_cols}"
        )

    # Run analyses
    try:
        corr_proxies = compute_feature_correlation(df, protected_cols, threshold=correlation_threshold)
    except Exception as e:
        corr_proxies = {"error": str(e)}

    try:
        mi_scores = mutual_information_analysis(df, protected_cols)
    except Exception as e:
        mi_scores = {"error": str(e)}

    try:
        risk_score = proxy_risk_score(df, protected_cols)
    except Exception:
        risk_score = 0.0

    # Derive a flat list of high-risk features (present in ANY correlation proxy result)
    high_risk_features = sorted(set(
        feat
        for col_proxies in corr_proxies.values()
        if isinstance(col_proxies, dict)
        for feat in col_proxies.keys()
    ))

    # Human-readable summary
    if risk_score >= 60:
        summary = (
            f"HIGH proxy risk ({risk_score}/100). "
            f"Features {high_risk_features} are strongly correlated with protected attributes "
            f"and may act as proxy discriminators."
        )
    elif risk_score >= 30:
        summary = (
            f"MEDIUM proxy risk ({risk_score}/100). "
            f"Some features show moderate correlation with protected attributes. "
            f"Review: {high_risk_features}"
        )
    else:
        summary = (
            f"LOW proxy risk ({risk_score}/100). "
            f"No strong proxy feature correlations detected."
        )

    result = {
        "correlation_proxies": corr_proxies,
        "mutual_information": mi_scores,
        "proxy_risk_score": risk_score,
        "high_risk_features": high_risk_features,
        "correlation_threshold_used": correlation_threshold,
        "summary": summary,
    }

    # Persist into audit if one exists
    try:
        audit = load_audit(sid)
        if audit:
            audit["proxy_analysis"] = result
            audit["mutual_information"] = mi_scores
            if "sub_scores" in audit:
                audit["sub_scores"]["proxy_feature_score"] = risk_score
            save_audit(sid, audit)
    except Exception:
        pass

    return result
