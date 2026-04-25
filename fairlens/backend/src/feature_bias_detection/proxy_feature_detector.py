import pandas as pd
import numpy as np
from sklearn.feature_selection import mutual_info_classif
from typing import Dict, List

def compute_feature_correlation(df: pd.DataFrame, protected_cols: List[str],
                                threshold: float = 0.7) -> Dict:
    proxies = {}
    for col in protected_cols:
        encoded = df[col].astype("category").cat.codes
        non_protected = df.drop(columns=protected_cols).select_dtypes(include=[np.number])
        correlations = non_protected.corrwith(encoded)
        proxies[col] = {
            feat: round(float(corr), 4)
            for feat, corr in correlations[correlations.abs() > threshold].items()
        }
    return proxies

def mutual_information_analysis(df: pd.DataFrame, protected_cols: List[str]) -> Dict:
    results = {}
    for col in protected_cols:
        y = df[col].astype("category").cat.codes.values
        X = df.drop(columns=protected_cols).select_dtypes(include=[np.number]).fillna(0)
        if X.empty:
            continue
        mi_scores = mutual_info_classif(X, y, discrete_features="auto", random_state=42)
        results[col] = dict(sorted(
            zip(X.columns, mi_scores.round(4)),
            key=lambda x: x[1], reverse=True
        ))
    return results

def proxy_risk_score(df: pd.DataFrame, protected_cols: List[str]) -> float:
    """
    Compute proxy risk score from mutual information.
    Max MI across all features and protected attrs, scaled to 0-100.
    MI of 0.5 → score 100 (strong proxy correlation = high risk).
    """
    mi = mutual_information_analysis(df, protected_cols)
    if not mi:
        return 0.0
    max_mi = max(
        (max(scores.values()) if scores else 0.0)
        for scores in mi.values()
    )
    return round(min(max_mi * 200, 100), 1)

