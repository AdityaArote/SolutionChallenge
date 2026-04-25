from fastapi import APIRouter, HTTPException
from db import get_session, save_audit
from services.metrics import analyze_dataset
from services.explainer import run_shap

router = APIRouter()

@router.get("/analyze")
def analyze_endpoint(sid: str):
    session = get_session(sid)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    # Analyze dataset
    try:
        audit_json, df = analyze_dataset(session)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
        
    # Run SHAP
    shap_results = run_shap(df, session)
    audit_json["shap_explanations"] = shap_results
    
    # Save to db
    save_audit(sid, audit_json)
    
    return audit_json
