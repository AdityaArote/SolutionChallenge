from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ConfigureRequest(BaseModel):
    session_id: str
    prediction_col: Optional[str] = None
    label_col: Optional[str] = None
    protected_cols: List[str]

class SimulateRequest(BaseModel):
    session_id: str
    thresholds: Dict[str, float]

class MitigateRequest(BaseModel):
    session_id: str
    strategy: str  # "oversample" | "undersample" | "reweight" | "threshold_optimizer" | "exponentiated_gradient"
    protected_col: Optional[str] = None  # which col to mitigate on (required for in/post-processing)

class AuditResponse(BaseModel):
    audit_id: str
    timestamp: str
    dataset_fingerprint: dict
    # Legacy score (kept for backward compat)
    bias_risk_score: float
    risk_level: str
    # Core metrics
    metrics: dict
    # Extended metrics (new)
    fp_gap: Optional[dict] = None
    fn_gap: Optional[dict] = None
    equalized_odds: Optional[dict] = None
    # Dataset analysis
    dataset_summary: Optional[dict] = None
    dataset_bias_score: Optional[float] = None
    # Proxy analysis
    proxy_variables: dict
    mutual_information: Optional[dict] = None
    # Sub-scores (new)
    sub_scores: Optional[dict] = None
    # Explainability
    shap_explanations: dict
    probability_scores: list
    # Compliance
    eu_ai_act_checklist: list
    mitigation_simulations: list

