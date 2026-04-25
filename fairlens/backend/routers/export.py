from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from db import load_audit, get_session
from services.reporter import generate_pdf

router = APIRouter()

@router.get("/export/pdf")
def export_pdf(sid: str):
    audit = load_audit(sid)
    session = get_session(sid)
    
    if not audit or not session:
        raise HTTPException(status_code=404, detail="Session or Audit not found")
        
    try:
        pdf_buffer = generate_pdf(audit, session)
        return StreamingResponse(
            pdf_buffer, 
            media_type="application/pdf", 
            headers={"Content-Disposition": f"attachment; filename=FairLens_Audit_{audit['audit_id'][:8]}.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")

@router.get("/export/json")
def export_json(sid: str):
    audit = load_audit(sid)
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
        
    # We clean out probability scores to make export smaller
    export_data = audit.copy()
    if 'probability_scores' in export_data:
        del export_data['probability_scores']
        
    return JSONResponse(content=export_data, headers={
        "Content-Disposition": f"attachment; filename=FairLens_Audit_{audit['audit_id'][:8]}.json"
    })
