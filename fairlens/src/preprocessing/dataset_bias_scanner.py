import pandas as pd
import numpy as np
from typing import Dict, List

def detect_missing_groups(df: pd.DataFrame, protected_cols: List[str]) -> Dict:
    results = {}
    for col in protected_cols:
        null_rate = df[col].isna().mean()
        n_groups = df[col].nunique(dropna=True)
        results[col] = {
            "null_rate": round(null_rate, 4),
            "n_groups": int(n_groups),
            "flagged": null_rate > 0.05 or n_groups < 2,
            "groups": df[col].dropna().unique().tolist()
        }
    return results

def compute_representation_ratio(df: pd.DataFrame, protected_cols: List[str]) -> Dict:
    results = {}
    for col in protected_cols:
        counts = df[col].value_counts(dropna=True)
        total = counts.sum()
        results[col] = {
            group: {
                "count": int(cnt),
                "ratio": round(cnt / total, 4),
                "underrepresented": (cnt / total) < 0.10
            }
            for group, cnt in counts.items()
        }
    return results

def detect_class_imbalance(df: pd.DataFrame, label_col: str, threshold: float = 0.25) -> Dict:
    if label_col not in df.columns:
        return {"error": "label_col not found"}
    pos_rate = df[label_col].mean()
    return {
        "positive_rate": round(pos_rate, 4),
        "imbalanced": pos_rate < threshold or pos_rate > (1 - threshold),
        "severity": "HIGH" if pos_rate < 0.1 else "MEDIUM" if pos_rate < threshold else "LOW"
    }

def _compute_dataset_score(df: pd.DataFrame, protected_cols: List[str], label_col: str) -> float:
    """
    Compute dataset bias score from representation ratio analysis.
    Score 0–100: higher = more severely imbalanced representation.

    Measures the relative spread across all group representation ratios:
    score = (max_ratio - min_ratio) / max_ratio * 100
    A dataset where one group has 95% representation and another 5%
    gets a score of ~94.7 (near maximum).
    """
    ratios = compute_representation_ratio(df, protected_cols)
    all_r = []
    for col_data in ratios.values():
        for group_data in col_data.values():
            if isinstance(group_data, dict) and "ratio" in group_data:
                all_r.append(group_data["ratio"])

    if not all_r:
        return 0.0

    max_r = max(all_r)
    min_r = min(all_r)

    if max_r == 0:
        return 0.0

    imbalance = (max_r - min_r) / max(max_r, 0.001)
    return round(min(imbalance * 100, 100), 1)

def generate_bias_summary(df, protected_cols, label_col) -> Dict:
    return {
        "missing_groups": detect_missing_groups(df, protected_cols),
        "representation_ratios": compute_representation_ratio(df, protected_cols),
        "class_imbalance": detect_class_imbalance(df, label_col),
        "dataset_bias_score": _compute_dataset_score(df, protected_cols, label_col)
    }
