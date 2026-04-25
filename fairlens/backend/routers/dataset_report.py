"""
dataset_report.py
Router: GET /dataset_bias_report?sid={session_id}

Returns a full dataset representation analysis including:
  - Per-protected-column group representation ratios
  - Class imbalance detection
  - Missing group detection
  - Dataset bias score (0-100)

Uses the existing session's dataset_path and protected_cols config.
Caches result into the session's audit record under "dataset_summary".
"""
from fastapi import APIRouter, HTTPException
from db import get_session, load_audit, save_audit
from services.metrics import analyze_dataset

import sys
import os

# Make src/ importable from the backend context
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.preprocessing.dataset_bias_scanner import generate_bias_summary

import pandas as pd

router = APIRouter()


@router.get("/dataset_bias_report")
def dataset_bias_report(sid: str):
    """
    Returns dataset representation analysis for the given session.

    Query params:
      sid (str): Session ID from /upload

    Returns:
      {
        "missing_groups": {...},
        "representation_ratios": {...},
        "class_imbalance": {...},
        "dataset_bias_score": float,
      }
    """
    session = get_session(sid)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    protected_cols = session.get("protected_cols")
    label_col = session.get("label_col")
    dataset_path = session.get("dataset_path")

    if not dataset_path:
        raise HTTPException(status_code=400, detail="No dataset uploaded for this session")

    if not protected_cols:
        raise HTTPException(
            status_code=400,
            detail="Protected columns not configured. Call /configure first."
        )

    if not label_col:
        raise HTTPException(
            status_code=400,
            detail="Label column not configured. Call /configure first."
        )

    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read dataset: {str(e)}")

    # Validate columns exist in dataset
    missing_cols = [c for c in protected_cols if c not in df.columns]
    if missing_cols:
        raise HTTPException(
            status_code=400,
            detail=f"Protected columns not found in dataset: {missing_cols}"
        )

    if label_col not in df.columns:
        raise HTTPException(
            status_code=400,
            detail=f"Label column '{label_col}' not found in dataset"
        )

    try:
        result = generate_bias_summary(df, protected_cols, label_col)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dataset bias analysis failed: {str(e)}"
        )

    # Optionally persist into the audit record if one already exists
    try:
        audit = load_audit(sid)
        if audit:
            audit["dataset_summary"] = result
            audit["dataset_bias_score"] = result.get("dataset_bias_score", 0.0)
            save_audit(sid, audit)
    except Exception:
        pass  # Non-critical: cache update failure should not block response

    return result
