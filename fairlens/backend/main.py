import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import upload, analyze, simulate, export, dataset_report, proxy_analysis, mitigate

app = FastAPI(
    title="FairLens API",
    description="AI Bias Detection & Fairness Audit Platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Existing routers
app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(simulate.router)
app.include_router(export.router)

# New routers (W3)
app.include_router(dataset_report.router)
app.include_router(proxy_analysis.router)
app.include_router(mitigate.router)

@app.get("/")
def read_root():
    return {
        "message": "FairLens API is running. Check /docs for documentation.",
        "endpoints": {
            "upload":          "POST /upload",
            "configure":       "POST /configure",
            "analyze":         "GET /analyze?sid=",
            "dataset_report":  "GET /dataset_bias_report?sid=",
            "proxy_analysis":  "GET /proxy_analysis?sid=",
            "mitigate":        "POST /mitigate",
            "simulate":        "POST /simulate",
            "export":          "GET /export?sid=",
        }
    }

