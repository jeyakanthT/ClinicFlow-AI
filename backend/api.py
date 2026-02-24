"""ClinicFlow AI - FastAPI Backend Application

Provides REST API endpoints for all ClinicFlow AI features:
- Patient data retrieval
- Clinical case summarization (LLM)
- SOAP note generation (LLM)
- Preventive care alerts (Rule Engine)
- Patient education simplification (LLM)
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from backend.data_loader import load_all_patients, get_patient_by_id, get_patient_list, flatten_patient_for_rules
from backend.rule_engine import run_preventive_engine
from backend.llm_engine import generate_clinical_summary, generate_soap_note, generate_patient_education
from backend.config import DISCLAIMER

app = FastAPI(
    title="ClinicFlow AI API",
    description="Responsible Clinical Workflow Copilot — API for clinical summarization, SOAP notes, preventive alerts, and patient education.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request/Response Models ──────────────────────────────────────────────────

class SOAPRequest(BaseModel):
    patient_id: str
    consultation_notes: Optional[str] = ""

class EducationRequest(BaseModel):
    patient_id: str
    language: Optional[str] = "English"

class HealthResponse(BaseModel):
    status: str
    version: str
    disclaimer: str


# ─── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", response_model=HealthResponse)
def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        disclaimer=DISCLAIMER,
    )


@app.get("/api/patients")
def list_patients():
    """Get a list of all synthetic patients (summary view)."""
    return {
        "patients": get_patient_list(),
        "total": len(get_patient_list()),
        "data_type": "SYNTHETIC — No real patient data",
    }


@app.get("/api/patients/{patient_id}")
def get_patient(patient_id: str):
    """Get full details of a specific patient."""
    patient = get_patient_by_id(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")
    return {"patient": patient, "data_type": "SYNTHETIC"}


@app.get("/api/patients/{patient_id}/alerts")
def get_preventive_alerts(patient_id: str):
    """Run the rule-based preventive care engine for a patient."""
    patient = get_patient_by_id(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    flat_data = flatten_patient_for_rules(patient)
    alerts = run_preventive_engine(flat_data)

    return {
        "patient_id": patient_id,
        "patient_name": patient["demographics"]["name"],
        "alerts": alerts,
        "total_alerts": len(alerts),
        "engine": "RULE-BASED (Deterministic — No LLM)",
        "note": "All alerts are based on standard clinical guidelines. No AI hallucination risk.",
    }


@app.get("/api/patients/{patient_id}/summary")
def get_clinical_summary(patient_id: str):
    """Generate an AI-powered clinical case summary."""
    patient = get_patient_by_id(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

    summary = generate_clinical_summary(patient)
    return {
        "patient_id": patient_id,
        "patient_name": patient["demographics"]["name"],
        "summary": summary,
        "engine": "LLM (Google Gemini)",
        "requires_human_review": True,
    }


@app.post("/api/patients/soap")
def get_soap_note(request: SOAPRequest):
    """Generate an AI-powered SOAP note."""
    patient = get_patient_by_id(request.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {request.patient_id} not found")

    soap = generate_soap_note(patient, request.consultation_notes)
    return {
        "patient_id": request.patient_id,
        "patient_name": patient["demographics"]["name"],
        "soap_note": soap,
        "engine": "LLM (Google Gemini)",
        "requires_human_review": True,
        "editable": True,
    }


@app.post("/api/patients/education")
def get_patient_education(request: EducationRequest):
    """Generate patient-friendly health education material."""
    patient = get_patient_by_id(request.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail=f"Patient {request.patient_id} not found")

    education = generate_patient_education(patient, request.language)
    return {
        "patient_id": request.patient_id,
        "patient_name": patient["demographics"]["name"],
        "education": education,
        "language": request.language,
        "engine": "LLM (Google Gemini)",
    }


@app.get("/api/system/rules")
def get_system_rules():
    """Return metadata about all clinical rules in the engine (transparency)."""
    from backend.rule_engine import CLINICAL_RULES
    rules_meta = [
        {
            "id": r["id"],
            "category": r["category"],
            "alert_name": r["alert_name"],
            "severity": r["severity"],
            "guideline_ref": r["guideline_ref"],
        }
        for r in CLINICAL_RULES
    ]
    return {
        "total_rules": len(CLINICAL_RULES),
        "rules": rules_meta,
        "engine_type": "Deterministic JSON-Logic — No LLM involvement",
    }
