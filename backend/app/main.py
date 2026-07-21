import logging
from datetime import datetime
from typing import Optional, Dict, Any, List
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware

from .schemas import SubjectInput, InvestigationReport
from .agent import run_investigation
from .db import save_investigation, get_investigations, get_investigation

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fraud_investigator_api")

app = FastAPI(
    title="AI Fraud Investigation Backend",
    description="Python API backend using Pydantic AI for compliance and fraud analysis",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/investigate", response_model=InvestigationReport)
def investigate_endpoint(
    payload: Dict[str, Any] = Body(...)
):
    """
    Run a full compliance audit and fraud investigation on a subject.
    Payload should match format:
    {
      "subject": { ...SubjectInput... },
      "options": { "investigationDepth": "quick" | "full" }
    }
    """
    subject_data = payload.get("subject")
    if not subject_data:
        raise HTTPException(status_code=400, detail="Missing 'subject' field in payload")
        
    try:
        subject = SubjectInput(**subject_data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid subject input: {str(e)}")
        
    options = payload.get("options", {})
    depth = options.get("investigationDepth", "full")
    
    logger.info(f"Received investigation request for business: {subject.businessName}, owner: {subject.ownerName}")
    
    try:
        report = run_investigation(subject, depth=depth)
        
        # Save to database (Firebase or Fallback JSON)
        saved = save_investigation(report.dict())
        if not saved:
            logger.warning("Failed to save report to database.")
            
        return report
    except Exception as e:
        logger.error(f"Investigation execution error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Investigation failed: {str(e)}")

@app.get("/api/investigations")
def list_investigations_endpoint(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    Retrieve list of completed investigations.
    """
    try:
        all_records = get_investigations()
        
        # Map records to list format required by React frontend
        mapped_records = []
        for r in all_records:
            # Safely get completedAt
            metadata = r.get("metadata", {})
            completed_at = metadata.get("completedAt") or datetime.utcnow().isoformat() + "Z"
            
            mapped_records.append({
                "id": r.get("investigationId"),
                "investigationId": r.get("investigationId"),
                "status": "completed",
                "overallFraudScore": r.get("overallFraudScore", 0.0),
                "riskTier": r.get("riskTier", "Low"),
                "createdAt": completed_at,
                "subject": r.get("subject"),
                "redFlagCount": len(r.get("redFlags", []))
            })
            
        # Apply slice for pagination
        paginated_records = mapped_records[offset : offset + limit]
        has_more = len(mapped_records) > (offset + limit)
        
        return {
            "investigations": paginated_records,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "hasMore": has_more
            }
        }
    except Exception as e:
        logger.error(f"Error fetching investigations list: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch investigations list")

@app.get("/api/investigations/{investigation_id}", response_model=InvestigationReport)
def get_investigation_endpoint(investigation_id: str):
    """
    Get full report for a specific investigation.
    """
    try:
        report_data = get_investigation(investigation_id)
        if not report_data:
            raise HTTPException(status_code=404, detail=f"Investigation {investigation_id} not found")
        return InvestigationReport(**report_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching investigation {investigation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch investigation details")

@app.get("/api/health")
def health_endpoint():
    """
    API Healthcheck endpoint.
    """
    return {"status": "ok", "service": "fraud-investigator-backend"}
