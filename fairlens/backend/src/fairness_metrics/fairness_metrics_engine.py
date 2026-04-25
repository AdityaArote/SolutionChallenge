"""
fairness_metrics_engine.py
Core fairness metric computations for FairLens.

All functions accept a DataFrame with a protected attribute column,
a ground-truth label column, and (where needed) a prediction/probability column.
Predictions are thresholded at >= 0.5 to produce binary outcomes.

Returns dicts so the API layer can serialize them directly to JSON.
"""
import pandas as pd
import numpy as np
from typing import Dict, List


def _binary_pred(series: pd.Series) -> pd.Series:
    """Convert probability scores to binary predictions at 0.5 threshold."""
    return (series >= 0.5).astype(int)


def demographic_parity(df: pd.DataFrame, protected_col: str, label_col: str) -> Dict:
    """
    Statistical Parity Difference (SPD).
    Measures difference in positive outcome rates across groups.
    SPD = max(P(Y=1|A=a)) - min(P(Y=1|A=a))
    Ideal value: 0.0 (equal rates). Threshold: |SPD| < 0.1 considered fair.
    """
    if protected_col not in df.columns or label_col not in df.columns:
        return {"spd": 0.0, "group_rates": {}, "error": "Missing columns"}

    rates = df.groupby(protected_col)[label_col].mean().dropna()
    if rates.empty:
        return {"spd": 0.0, "group_rates": {}}

    spd = float(rates.max() - rates.min())
    return {
        "spd": round(spd, 4),
        "group_rates": {str(k): round(float(v), 4) for k, v in rates.items()},
        "privileged_group": str(rates.idxmax()),
        "underprivileged_group": str(rates.idxmin()),
    }


def equal_opportunity(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    prediction_col: str,
) -> Dict:
    """
    Equal Opportunity Difference (EOD).
    Measures difference in True Positive Rates (TPR / recall) across groups.
    EOD = max(TPR_a) - min(TPR_a)
    Ideal value: 0.0. Threshold: |EOD| < 0.1 considered fair.
    """
    if not all(c in df.columns for c in [protected_col, label_col, prediction_col]):
        return {"eod": 0.0, "group_tpr": {}, "error": "Missing columns"}

    y_pred = _binary_pred(df[prediction_col])
    group_tpr = {}

    for g in df[protected_col].dropna().unique():
        mask = df[protected_col] == g
        pos_mask = mask & (df[label_col] == 1)
        if pos_mask.sum() == 0:
            group_tpr[str(g)] = 0.0
        else:
            group_tpr[str(g)] = round(float(y_pred[pos_mask].mean()), 4)

    if not group_tpr:
        return {"eod": 0.0, "group_tpr": {}}

    vals = list(group_tpr.values())
    return {
        "eod": round(max(vals) - min(vals), 4),
        "group_tpr": group_tpr,
        "highest_tpr_group": max(group_tpr, key=group_tpr.get),
        "lowest_tpr_group": min(group_tpr, key=group_tpr.get),
    }


def equalized_odds(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    prediction_col: str,
) -> Dict:
    """
    Equalized Odds Difference.
    Stricter than EOD — requires BOTH TPR and FPR parity across groups.
    equalized_odds_diff = TPR_gap + FPR_gap
    Ideal value: 0.0. Considers both false negatives and false positives.
    """
    eop = equal_opportunity(df, protected_col, label_col, prediction_col)
    fpg = false_positive_gap(df, protected_col, label_col, prediction_col)

    return {
        "tpr_gap": eop.get("eod", 0.0),
        "fpr_gap": fpg.get("fp_gap", 0.0),
        "equalized_odds_diff": round(
            eop.get("eod", 0.0) + fpg.get("fp_gap", 0.0), 4
        ),
        "group_tpr": eop.get("group_tpr", {}),
        "group_fpr": fpg.get("group_fpr", {}),
    }


def disparate_impact_ratio(
    df: pd.DataFrame, protected_col: str, label_col: str
) -> Dict:
    """
    Disparate Impact Ratio (DIR).
    DIR = P(Y=1|A=unprivileged) / P(Y=1|A=privileged)
    Ideal value: 1.0. Values < 0.8 indicate potential disparate impact (80% rule).
    """
    if protected_col not in df.columns or label_col not in df.columns:
        return {"dir": 1.0, "group_rates": {}, "error": "Missing columns"}

    rates = df.groupby(protected_col)[label_col].mean().dropna()
    if rates.empty or rates.max() == 0:
        return {"dir": 1.0, "group_rates": {}}

    dir_ratio = float(rates.min() / rates.max())
    return {
        "dir": round(dir_ratio, 4),
        "group_rates": {str(k): round(float(v), 4) for k, v in rates.items()},
        "four_fifths_rule_violated": dir_ratio < 0.8,
        "privileged_group": str(rates.idxmax()),
        "underprivileged_group": str(rates.idxmin()),
    }


def false_positive_gap(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    prediction_col: str,
) -> Dict:
    """
    False Positive Rate Gap (FP Gap).
    Measures difference in FPR across groups.
    FP Gap = max(FPR_a) - min(FPR_a)
    Critical for criminal justice / fraud detection (wrongly flagged as high risk).
    Ideal value: 0.0.
    """
    if not all(c in df.columns for c in [protected_col, label_col, prediction_col]):
        return {"fp_gap": 0.0, "group_fpr": {}, "error": "Missing columns"}

    y_pred = _binary_pred(df[prediction_col])
    group_fpr = {}

    for g in df[protected_col].dropna().unique():
        mask = df[protected_col] == g
        neg_mask = mask & (df[label_col] == 0)
        if neg_mask.sum() == 0:
            group_fpr[str(g)] = 0.0
        else:
            group_fpr[str(g)] = round(float(y_pred[neg_mask].mean()), 4)

    if not group_fpr:
        return {"fp_gap": 0.0, "group_fpr": {}}

    vals = list(group_fpr.values())
    return {
        "fp_gap": round(max(vals) - min(vals), 4),
        "group_fpr": group_fpr,
        "highest_fpr_group": max(group_fpr, key=group_fpr.get),
        "lowest_fpr_group": min(group_fpr, key=group_fpr.get),
    }


def false_negative_gap(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    prediction_col: str,
) -> Dict:
    """
    False Negative Rate Gap (FN Gap).
    Measures difference in FNR across groups.
    FN Gap = max(FNR_a) - min(FNR_a)
    Critical for loan denial (wrongly denied credit) / medical screening.
    FNR = 1 - TPR.
    Ideal value: 0.0.
    """
    if not all(c in df.columns for c in [protected_col, label_col, prediction_col]):
        return {"fn_gap": 0.0, "group_fnr": {}, "error": "Missing columns"}

    y_pred = _binary_pred(df[prediction_col])
    group_fnr = {}

    for g in df[protected_col].dropna().unique():
        mask = df[protected_col] == g
        pos_mask = mask & (df[label_col] == 1)
        if pos_mask.sum() == 0:
            group_fnr[str(g)] = 0.0
        else:
            tpr = float(y_pred[pos_mask].mean())
            group_fnr[str(g)] = round(1.0 - tpr, 4)

    if not group_fnr:
        return {"fn_gap": 0.0, "group_fnr": {}}

    vals = list(group_fnr.values())
    return {
        "fn_gap": round(max(vals) - min(vals), 4),
        "group_fnr": group_fnr,
        "highest_fnr_group": max(group_fnr, key=group_fnr.get),
        "lowest_fnr_group": min(group_fnr, key=group_fnr.get),
    }


def compute_all_metrics(
    df: pd.DataFrame,
    protected_cols: List[str],
    label_col: str,
    prediction_col: str,
) -> Dict:
    """
    Convenience wrapper — computes all 6 metrics for each protected column.
    Returns a nested dict keyed by protected column name.
    """
    results = {}
    for col in protected_cols:
        results[col] = {
            "demographic_parity": demographic_parity(df, col, label_col),
            "equal_opportunity": equal_opportunity(df, col, label_col, prediction_col),
            "equalized_odds": equalized_odds(df, col, label_col, prediction_col),
            "disparate_impact_ratio": disparate_impact_ratio(df, col, label_col),
            "false_positive_gap": false_positive_gap(df, col, label_col, prediction_col),
            "false_negative_gap": false_negative_gap(df, col, label_col, prediction_col),
        }
    return results
