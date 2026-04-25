from fastapi import APIRouter, HTTPException
from models.schemas import SimulateRequest
from db import get_session, load_audit, save_audit

router = APIRouter()

@router.post("/simulate")
def simulate_endpoint(req: SimulateRequest):
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    audit = load_audit(req.session_id)
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
        
    # The actual recalculations for the slider are done client-side per the plan.
    # This endpoint is strictly for SAVING the final simulation state 
    # so it can be included in the PDF export.
    
    simulation_run = {
        "thresholds": req.thresholds,
        # Real version would include re-evaluated metrics here if server-centric 
        # But per plan, client just posts active thresholds to save them.
        "description": "Custom Threshold Simulation"
    }
    
    if "mitigation_simulations" not in audit:
        audit["mitigation_simulations"] = []
    
    audit["mitigation_simulations"].append(simulation_run)
    save_audit(req.session_id, audit)
    
    return {"ok": True, "saved_simulations": len(audit["mitigation_simulations"])}
