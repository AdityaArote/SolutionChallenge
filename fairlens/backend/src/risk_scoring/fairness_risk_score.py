"""
fairness_risk_score.py
Composite fairness risk scoring for FairLens.

Produces three granular sub-scores and combines them into a final fairness index:
  - dataset_bias_score: based on representation ratio imbalance
  - model_bias_score: based on SPD, EOD, DIR, FP gap, FN gap
  - proxy_feature_score: based on mutual information with protected attributes

Final fairness index = 0.25 * dataset + 0.50 * model + 0.25 * proxy
Range: 0 (perfectly fair) → 100 (severely biased)
"""
from typing import Dict


# ---------------------------------------------------------------------------
# Sub-score: Dataset Bias
# ---------------------------------------------------------------------------

def compute_dataset_bias_score(representation_ratios: dict) -> float:
    """
    Compute dataset bias score from representation ratio analysis.
    Higher score = more severe underrepresentation of some groups.

    Args:
        representation_ratios: Output of dataset_bias_scanner.compute_representation_ratio()
            Format: {col: {group: {"count": int, "ratio": float, "underrepresented": bool}}}

    Returns:
        Float in [0, 100]. 0 = perfectly balanced. 100 = extreme imbalance.
    """
    all_ratios = []
    for col_data in representation_ratios.values():
        for group_data in col_data.values():
            if isinstance(group_data, dict) and "ratio" in group_data:
                all_ratios.append(group_data["ratio"])

    if not all_ratios:
        return 0.0

    max_r = max(all_ratios)
    min_r = min(all_ratios)

    if max_r == 0:
        return 0.0

    # Imbalance = relative spread of representation ratios
    imbalance = (max_r - min_r) / max(max_r, 0.001)
    # Scale to 0–100: imbalance of 0.9 (e.g. 95% vs 5%) → score ≈ 90
    score = min(imbalance * 100, 100)
    return round(score, 1)


# ---------------------------------------------------------------------------
# Sub-score: Model Bias
# ---------------------------------------------------------------------------

def compute_model_bias_score(
    spd: float,
    eod: float,
    dir_ratio: float,
    fp_gap: float,
    fn_gap: float,
) -> float:
    """
    Compute model bias score from fairness metrics.

    Each metric is normalized to [0, 100]:
    - SPD: |spd| / 0.2 → above 0.2 = max score
    - EOD: |eod| / 0.2 → above 0.2 = max score
    - DIR: deviation below 0.8 threshold (80% rule)
    - FP gap: gap / 0.2
    - FN gap: gap / 0.2

    Weighted combination:
    - SPD: 30% (primary statistical parity signal)
    - EOD: 30% (opportunity parity signal)
    - DIR: 20% (legal disparate impact rule)
    - FP gap: 10% (false accusation / false flagging risk)
    - FN gap: 10% (wrongful denial risk)

    Returns float in [0, 100].
    """
    spd_s = min(abs(spd) / 0.2, 1.0) * 100
    eod_s = min(abs(eod) / 0.2, 1.0) * 100
    dir_s = max(0.0, (0.8 - dir_ratio) / 0.8) * 100 if dir_ratio < 0.8 else 0.0
    fp_s  = min(abs(fp_gap) / 0.2, 1.0) * 100
    fn_s  = min(abs(fn_gap) / 0.2, 1.0) * 100

    score = (
        0.30 * spd_s +
        0.30 * eod_s +
        0.20 * dir_s +
        0.10 * fp_s  +
        0.10 * fn_s
    )
    return round(score, 1)


# ---------------------------------------------------------------------------
# Sub-score: Proxy Feature
# ---------------------------------------------------------------------------

def compute_proxy_feature_score(mi_scores: dict) -> float:
    """
    Compute proxy feature risk score from mutual information analysis.
    Higher MI between a feature and protected attribute → higher proxy risk.

    Args:
        mi_scores: Output of proxy_feature_detector.mutual_information_analysis()
            Format: {protected_col: {feature: mi_score}}

    Returns:
        Float in [0, 100]. 0 = no proxy risk. 100 = extreme proxy correlation.
    """
    if not mi_scores:
        return 0.0

    max_mi = 0.0
    for col_scores in mi_scores.values():
        if isinstance(col_scores, dict) and col_scores:
            col_max = max(col_scores.values())
            max_mi = max(max_mi, col_max)

    # MI of 0.5 → score = 100 (high MI with protected attr is a serious proxy)
    score = min(max_mi * 200, 100)
    return round(score, 1)


# ---------------------------------------------------------------------------
# Composite Index
# ---------------------------------------------------------------------------

def final_fairness_index(
    dataset_score: float,
    model_score: float,
    proxy_score: float,
) -> float:
    """
    Composite fairness index (0–100). Higher = more biased / less fair.

    Weights:
    - Dataset: 25% (pre-modelling data quality)
    - Model: 50% (primary fairness signal — most impactful)
    - Proxy: 25% (structural risk from feature correlation)
    """
    index = 0.25 * dataset_score + 0.50 * model_score + 0.25 * proxy_score
    return round(index, 1)


def deployment_readiness(fairness_index: float) -> Dict:
    """
    Translate the final fairness index into a deployment recommendation.

    Thresholds:
    - LOW RISK (≤ 30): Safe to deploy with standard monitoring
    - MEDIUM RISK (31–60): Mitigation recommended before deployment
    - HIGH RISK (> 60): Do not deploy; retraining with fairness constraints required

    Returns dict with risk_level, recommendation, and EU AI Act alignment note.
    """
    if fairness_index <= 30:
        level = "LOW RISK"
        recommendation = (
            "System may proceed to deployment with standard monitoring. "
            "Re-audit every 6 months or after significant data distribution shifts."
        )
        eu_note = "Compliant with EU AI Act Article 10 data governance requirements."
    elif fairness_index <= 60:
        level = "MEDIUM RISK"
        recommendation = (
            "Apply at least one mitigation strategy (threshold adjustment or reweighting) "
            "before deployment. Re-audit post-mitigation. Document mitigation steps."
        )
        eu_note = (
            "EU AI Act Article 9 risk management system must be implemented. "
            "High-risk AI system classification may apply."
        )
    else:
        level = "HIGH RISK"
        recommendation = (
            "Do not deploy. Significant discriminatory impact detected across protected groups. "
            "Requires model retraining with fairness constraints (ExponentiatedGradient or similar). "
            "Consider dataset collection improvements and proxy feature removal."
        )
        eu_note = (
            "EU AI Act Article 13 transparency and Article 14 human oversight are mandatory. "
            "This system likely qualifies as high-risk under Annex III."
        )

    return {
        "fairness_index": fairness_index,
        "risk_level": level,
        "recommendation": recommendation,
        "eu_ai_act_note": eu_note,
        "thresholds": {"low": 30, "medium": 60, "high": 100},
    }


def compute_all_scores(
    representation_ratios: dict,
    spd: float,
    eod: float,
    dir_ratio: float,
    fp_gap: float,
    fn_gap: float,
    mi_scores: dict,
) -> Dict:
    """
    Convenience wrapper: compute all sub-scores + final index + readiness.
    Returns the complete scoring dict that maps to audit_json["sub_scores"].
    """
    ds = compute_dataset_bias_score(representation_ratios)
    ms = compute_model_bias_score(spd, eod, dir_ratio, fp_gap, fn_gap)
    ps = compute_proxy_feature_score(mi_scores)
    fi = final_fairness_index(ds, ms, ps)

    return {
        "dataset_bias_score": ds,
        "model_bias_score": ms,
        "proxy_feature_score": ps,
        "final_fairness_index": fi,
        "deployment_readiness": deployment_readiness(fi),
    }
