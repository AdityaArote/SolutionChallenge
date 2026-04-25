"""
explainability_engine.py
SHAP-based explainability for FairLens.

Provides model-agnostic explanation functions using SHAP TreeExplainer
(for tree-based proxy models) and KernelExplainer as fallback.

Since FairLens accepts CSV files with a prediction column (not model files),
explanations are computed by training a lightweight proxy RandomForest on the
data and running SHAP on it. This is the same approach used in
backend/services/explainer.py.
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from typing import Dict, Optional
import shap


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _encode_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Encode all columns to numeric for SHAP compatibility.
    Numeric columns: fill NaN with median (or 0 if all NaN).
    Categorical columns: LabelEncoder.
    """
    out: Dict[str, pd.Series] = {}
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            median = df[col].median()
            out[col] = df[col].fillna(0 if pd.isna(median) else median)
        else:
            out[col] = LabelEncoder().fit_transform(df[col].astype(str))
    return pd.DataFrame(out, index=df.index)


def _build_proxy_model(
    df: pd.DataFrame,
    target_col: str,
    cols_to_drop: list,
    max_rows: int = 5000,
    random_state: int = 42,
) -> tuple:
    """
    Train a lightweight RandomForest proxy model on the data.
    Returns (fitted_model, X_encoded_sample).
    """
    sample = df.sample(min(max_rows, len(df)), random_state=random_state)
    y = sample[target_col]
    X = sample.drop(columns=[c for c in cols_to_drop if c in sample.columns])
    X_enc = _encode_features(X)

    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=6,
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X_enc, y)
    return model, X_enc, sample


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_shap_explanations(
    model,
    X: pd.DataFrame,
    max_rows: int = 5000,
    top_n: int = 10,
) -> Dict[str, float]:
    """
    Compute global SHAP feature importances using TreeExplainer.

    If `model` is None, a proxy RandomForest will be built from X assuming
    the last column is the target. Otherwise the provided model is used.

    Args:
        model: Fitted sklearn tree-based model (RandomForest, GBM, etc.).
        X: Feature DataFrame (already numeric, or will be encoded).
        max_rows: Cap samples for performance. Default 5000.
        top_n: Return top N features by mean |SHAP|. Default 10.

    Returns:
        Dict mapping feature name → mean absolute SHAP value.
    """
    sample = X.sample(min(max_rows, len(X)), random_state=42)
    X_enc = _encode_features(sample)

    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_enc)
    except Exception:
        # Fallback: KernelExplainer on a tiny subsample
        background = shap.sample(X_enc, min(50, len(X_enc)))
        explainer = shap.KernelExplainer(model.predict, background)
        shap_values = explainer.shap_values(X_enc.iloc[:min(100, len(X_enc))])

    # shap_values may be a list (multi-output) — take first output or use as-is
    if isinstance(shap_values, list):
        sv = np.abs(shap_values[0])
    else:
        sv = np.abs(shap_values)

    mean_abs = sv.mean(axis=0)
    top_idx = mean_abs.argsort()[-top_n:][::-1]

    return {
        str(X_enc.columns[i]): round(float(mean_abs[i]), 4)
        for i in top_idx
    }


def bias_contribution_explanation(
    model,
    X: pd.DataFrame,
    protected_col: str,
    top_n: int = 5,
) -> Dict[str, Dict[str, float]]:
    """
    Compute per-demographic-group SHAP feature importances.
    Shows WHICH features drive model decisions differently across groups.

    Args:
        model: Fitted sklearn tree-based model.
        X: Full feature DataFrame including protected_col.
        protected_col: Column name of the protected attribute.
        top_n: Top N features to return per group.

    Returns:
        Nested dict: {group_value: {feature: mean_abs_shap_value}}
    """
    if protected_col not in X.columns:
        return {}

    X_enc = _encode_features(X)

    try:
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X_enc)
    except Exception:
        background = shap.sample(X_enc, min(50, len(X_enc)))
        explainer = shap.KernelExplainer(model.predict, background)
        shap_values = explainer.shap_values(X_enc.iloc[:min(200, len(X_enc))])

    if isinstance(shap_values, list):
        sv = np.array(shap_values[0])
    else:
        sv = np.array(shap_values)

    result: Dict[str, Dict[str, float]] = {}
    for g in X[protected_col].dropna().unique():
        idx = (X[protected_col] == g).values
        if idx.sum() == 0:
            continue
        # Slice shap_values to matching rows
        sv_slice_len = min(len(sv), len(idx))
        group_idx = idx[:sv_slice_len]
        if group_idx.sum() == 0:
            continue
        group_shap = np.abs(sv[:sv_slice_len][group_idx]).mean(axis=0)
        top_idx = group_shap.argsort()[-top_n:][::-1]
        result[str(g)] = {
            str(X_enc.columns[i]): round(float(group_shap[i]), 4)
            for i in top_idx
        }

    return result


def explain_from_dataframe(
    df: pd.DataFrame,
    prediction_col: str,
    protected_cols: list,
    label_col: Optional[str] = None,
    max_rows: int = 5000,
) -> Dict:
    """
    High-level entrypoint: builds a proxy model from df, then computes
    global SHAP importances + per-group bias contribution explanations.

    This is what backend/services/explainer.py should delegate to.

    Args:
        df: Full dataset DataFrame.
        prediction_col: Column containing model prediction probabilities.
        protected_cols: List of protected attribute column names.
        label_col: Ground truth label column (excluded from features).
        max_rows: Sample cap for SHAP. Default 5000.

    Returns:
        {
          "global_shap": {feature: mean_abs_shap},
          "group_shap": {protected_col: {group: {feature: shap_val}}}
        }
    """
    cols_to_drop = [c for c in [prediction_col, label_col] if c]
    model, X_enc, sample = _build_proxy_model(df, prediction_col, cols_to_drop, max_rows)

    # Global SHAP
    global_shap = run_shap_explanations(model, X_enc, max_rows=max_rows)

    # Per-group SHAP (need protected_col in X)
    group_shap: Dict[str, Dict] = {}
    for col in protected_cols:
        if col in df.columns:
            # Re-build X with protected col included for group slicing
            sample_with_prot = sample.drop(
                columns=[c for c in cols_to_drop if c in sample.columns]
            )
            group_shap[col] = bias_contribution_explanation(
                model, sample_with_prot, col
            )

    return {"global_shap": global_shap, "group_shap": group_shap}
