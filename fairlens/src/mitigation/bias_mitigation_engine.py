"""
bias_mitigation_engine.py
Bias mitigation strategies for FairLens.

Implements three categories:
  - Pre-processing: oversampling, undersampling (resample the training data)
  - Post-processing: equalized_odds_postprocessing (ThresholdOptimizer)
  - In-processing: fairness_constrained_opt (ExponentiatedGradient)

All functions follow a consistent signature pattern so the API layer can
invoke them generically based on user selection.
"""
import pandas as pd
import numpy as np
from sklearn.utils import resample
from typing import Tuple


# ---------------------------------------------------------------------------
# Pre-processing — resample the dataset before training
# ---------------------------------------------------------------------------

def oversampling(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    random_state: int = 42,
) -> pd.DataFrame:
    """
    Oversample the minority class to balance the label distribution.
    Uses sklearn resample with replacement.

    Note: protected_col is accepted for API consistency but majority/minority
    is determined by label_col distribution.
    """
    if label_col not in df.columns:
        raise ValueError(f"label_col '{label_col}' not found in DataFrame")

    mode_val = df[label_col].mode()[0]
    majority = df[df[label_col] == mode_val]
    minority = df[df[label_col] != mode_val]

    if len(minority) == 0:
        return df  # nothing to oversample

    minority_upsampled = resample(
        minority,
        replace=True,
        n_samples=len(majority),
        random_state=random_state,
    )
    result = pd.concat([majority, minority_upsampled])
    return result.sample(frac=1, random_state=random_state).reset_index(drop=True)


def undersampling(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
    random_state: int = 42,
) -> pd.DataFrame:
    """
    Undersample the majority class to balance the label distribution.
    Uses sklearn resample without replacement.
    """
    if label_col not in df.columns:
        raise ValueError(f"label_col '{label_col}' not found in DataFrame")

    mode_val = df[label_col].mode()[0]
    majority = df[df[label_col] == mode_val]
    minority = df[df[label_col] != mode_val]

    if len(minority) == 0:
        return df  # degenerate case

    majority_downsampled = resample(
        majority,
        replace=False,
        n_samples=len(minority),
        random_state=random_state,
    )
    result = pd.concat([majority_downsampled, minority])
    return result.sample(frac=1, random_state=random_state).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Post-processing — adjust thresholds per group after model training
# ---------------------------------------------------------------------------

def equalized_odds_postprocessing(model, X, y_true, sensitive_features):
    """
    Fairlearn ThresholdOptimizer with equalized_odds constraint.
    Adjusts per-group decision thresholds post-hoc to achieve equalized odds.

    Args:
        model: A fitted sklearn-compatible classifier with predict_proba.
        X: Feature matrix (pd.DataFrame or np.ndarray).
        y_true: Ground truth labels.
        sensitive_features: Series or array of protected attribute values.

    Returns:
        Fitted ThresholdOptimizer instance. Call .predict(X, sensitive_features=...) to use.
    """
    try:
        from fairlearn.postprocessing import ThresholdOptimizer
    except ImportError:
        raise ImportError("fairlearn is required: pip install fairlearn")

    postprocess_est = ThresholdOptimizer(
        estimator=model,
        constraints="equalized_odds",
        predict_method="auto",
        objective="balanced_accuracy_score",
    )
    postprocess_est.fit(X, y_true, sensitive_features=sensitive_features)
    return postprocess_est


# ---------------------------------------------------------------------------
# In-processing — fairness-constrained optimization during training
# ---------------------------------------------------------------------------

def fairness_constrained_opt(base_model, X, y, sensitive_features):
    """
    Fairlearn ExponentiatedGradient with EqualizedOdds constraint.
    Trains a model with a fairness constraint built into the optimization objective.

    Args:
        base_model: An unfitted sklearn-compatible classifier (e.g. LogisticRegression).
        X: Feature matrix.
        y: Target labels.
        sensitive_features: Series or array of protected attribute values.

    Returns:
        Fitted ExponentiatedGradient instance. Call .predict(X) to use.

    Note: base_model must NOT be pre-fitted. ExponentiatedGradient fits it internally.
    """
    try:
        from fairlearn.reductions import ExponentiatedGradient, EqualizedOdds
    except ImportError:
        raise ImportError("fairlearn is required: pip install fairlearn")

    mitigator = ExponentiatedGradient(
        estimator=base_model,
        constraints=EqualizedOdds(),
        max_iter=50,
    )
    mitigator.fit(X, y, sensitive_features=sensitive_features)
    return mitigator


# ---------------------------------------------------------------------------
# Convenience: apply reweighting (pre-processing via sample weights)
# ---------------------------------------------------------------------------

def compute_reweighting(
    df: pd.DataFrame,
    protected_col: str,
    label_col: str,
) -> pd.Series:
    """
    Compute sample weights that equalize the joint distribution of
    (protected_col, label_col) to mitigate bias without resampling.

    Returns a pd.Series of float weights, one per row.
    Pass as `sample_weight` argument to sklearn estimators.
    """
    if protected_col not in df.columns or label_col not in df.columns:
        return pd.Series(np.ones(len(df)), index=df.index)

    n = len(df)
    group_label_counts = df.groupby([protected_col, label_col]).size()
    group_counts = df.groupby(protected_col).size()
    label_counts = df[label_col].value_counts()

    weights = pd.Series(index=df.index, dtype=float)
    for idx, row in df.iterrows():
        g = row[protected_col]
        l = row[label_col]
        try:
            joint = group_label_counts.loc[(g, l)]
            marginal_g = group_counts.loc[g]
            marginal_l = label_counts.loc[l]
            # Expected under independence: P(g)*P(l)*n
            expected = (marginal_g / n) * (marginal_l / n) * n
            weights[idx] = expected / max(joint, 1)
        except KeyError:
            weights[idx] = 1.0

    # Normalize so mean weight = 1.0
    weights = weights / weights.mean()
    return weights.clip(0.1, 10.0)  # cap extreme weights


def reweighting_metrics_wrapper(df: pd.DataFrame, target_col: str, label_col: str, pred_col: str) -> dict:
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import LabelEncoder
    from fairness_metrics.fairness_metrics_engine import compute_all_metrics

    # Compute weights
    weights = compute_reweighting(df, target_col, label_col)

    # Encode features
    drop_cols = [pred_col, label_col]
    X = df.drop(columns=[c for c in drop_cols if c in df.columns])
    out = {}
    for c in X.columns:
        if pd.api.types.is_numeric_dtype(X[c]):
            out[c] = X[c].fillna(0)
        else:
            out[c] = LabelEncoder().fit_transform(X[c].astype(str))
    X_enc = pd.DataFrame(out)

    # Train model
    y = df[label_col]
    lr = LogisticRegression(max_iter=500, random_state=42)
    lr.fit(X_enc, y, sample_weight=weights.values)

    # Predict
    mitigated_df = df.copy()
    mitigated_df[pred_col] = lr.predict_proba(X_enc)[:, 1]

    # Compute metrics
    # Only compute metrics for the target_col to save time/complexity
    metrics = compute_all_metrics(mitigated_df, [target_col], label_col, pred_col)
    return metrics
