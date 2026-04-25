from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from services.ingestion import process_upload, validate_configure
from models.schemas import ConfigureRequest
from db import create_session, save_config, get_session
import os
import shutil

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    # Save file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Process upload
    columns, warnings = process_upload(file_path)
    
    # Create session
    session_id = create_session(file_path)
    
    return {
        "session_id": session_id,
        "columns": columns,
        "warnings": warnings
    }

@router.post("/configure")
def configure_session(req: ConfigureRequest):
    # Validate
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    err = validate_configure(session["dataset_path"], req.prediction_col, req.label_col, req.protected_cols)
    if err:
        raise HTTPException(status_code=400, detail=err)
        
    save_config(req.session_id, req.prediction_col, req.label_col, req.protected_cols)
    
    return {"ok": True}
