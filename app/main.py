"""
Patient Registration REST API.

Endpoints (per assessment spec):
  GET    /patients            -> list (filter by last_name, date_of_birth, phone_number)
  GET    /patients/{id}       -> single patient
  POST   /patients            -> create
  PUT    /patients/{id}       -> partial update
  DELETE /patients/{id}       -> soft delete
  POST   /agent/register      -> tool endpoint the voice agent calls (checks for
                                   an existing patient by phone before creating)

All responses use the envelope: { "data": ..., "error": null }
"""
import logging
from datetime import date, datetime, timezone
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db, Base
from .dashboard import DASHBOARD_HTML

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("agent_calls.log")],
)
logger = logging.getLogger("patient_api")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Patient Registration API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def envelope(data=None, error=None):
    return {"data": data, "error": error}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(status_code=422, content=envelope(error=str(exc.errors())))


@app.exception_handler(ValidationError)
async def pydantic_validation_handler(request, exc):
    return JSONResponse(status_code=422, content=envelope(error=str(exc.errors())))


def serialize(p: models.Patient) -> dict:
    out = {c.name: getattr(p, c.name) for c in p.__table__.columns}
    for k, v in out.items():
        if isinstance(v, (date, datetime)):
            out[k] = v.isoformat()
    return out


@app.get("/health")
def health():
    return envelope(data={"status": "ok"})


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return HTMLResponse(content=DASHBOARD_HTML)


@app.get("/patients")
def list_patients(
    last_name: Optional[str] = Query(None),
    date_of_birth: Optional[date] = Query(None),
    phone_number: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(models.Patient).filter(models.Patient.deleted_at.is_(None))
    if last_name:
        q = q.filter(models.Patient.last_name.ilike(last_name))
    if date_of_birth:
        q = q.filter(models.Patient.date_of_birth == date_of_birth)
    if phone_number:
        digits = "".join(filter(str.isdigit, phone_number))
        q = q.filter(models.Patient.phone_number == digits)
    patients = q.all()
    return envelope(data=[serialize(p) for p in patients])


@app.get("/patients/{patient_id}")
def get_patient(patient_id: str, db: Session = Depends(get_db)):
    p = db.query(models.Patient).filter(
        models.Patient.patient_id == patient_id,
        models.Patient.deleted_at.is_(None),
    ).first()
    if not p:
        raise HTTPException(status_code=404, detail=envelope(error="Patient not found"))
    return envelope(data=serialize(p))


@app.post("/patients", status_code=201)
def create_patient(payload: schemas.PatientCreate, db: Session = Depends(get_db)):
    try:
        p = models.Patient(**payload.model_dump())
        db.add(p)
        db.commit()
        db.refresh(p)
        logger.info(f"CREATED patient {p.patient_id}: {payload.first_name} {payload.last_name}")
        return envelope(data=serialize(p))
    except Exception as e:
        db.rollback()
        logger.error(f"CREATE FAILED: {e}")
        raise HTTPException(status_code=500, detail=envelope(error="Failed to create patient"))


@app.put("/patients/{patient_id}")
def update_patient(patient_id: str, payload: schemas.PatientUpdate, db: Session = Depends(get_db)):
    p = db.query(models.Patient).filter(
        models.Patient.patient_id == patient_id,
        models.Patient.deleted_at.is_(None),
    ).first()
    if not p:
        raise HTTPException(status_code=404, detail=envelope(error="Patient not found"))
    updates = payload.model_dump(exclude_unset=True)
    try:
        for k, v in updates.items():
            setattr(p, k, v)
        p.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(p)
        logger.info(f"UPDATED patient {patient_id}: fields={list(updates.keys())}")
        return envelope(data=serialize(p))
    except Exception as e:
        db.rollback()
        logger.error(f"UPDATE FAILED for {patient_id}: {e}")
        raise HTTPException(status_code=500, detail=envelope(error="Failed to update patient"))


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: str, db: Session = Depends(get_db)):
    p = db.query(models.Patient).filter(
        models.Patient.patient_id == patient_id,
        models.Patient.deleted_at.is_(None),
    ).first()
    if not p:
        raise HTTPException(status_code=404, detail=envelope(error="Patient not found"))
    p.deleted_at = datetime.now(timezone.utc)
    db.commit()
    logger.info(f"SOFT-DELETED patient {patient_id}")
    return envelope(data={"patient_id": patient_id, "deleted": True})


# ---------------------------------------------------------------------------
# Voice-agent-facing endpoint. Vapi calls this as a "tool" during the call.
#
# IMPORTANT: Vapi does NOT send the tool's arguments as a flat JSON body.
# It wraps them in its own webhook envelope:
#   { "message": { "toolCalls": [ { "id": "...", "function": {
#       "name": "register_patient", "arguments": { ...patient fields... }
#   } } ] } }
# And it expects the response back in the shape:
#   { "results": [ { "toolCallId": "...", "result": "<string>" } ] }
# This endpoint unwraps the request and wraps the response accordingly.
# ---------------------------------------------------------------------------
@app.post("/agent/register")
async def agent_register(request: Request, db: Session = Depends(get_db)):
    raw = await request.json()

    tool_calls = (raw.get("message") or {}).get("toolCalls") or []
    if not tool_calls:
        # Fallback: allow direct flat-body calls too (e.g. manual curl testing)
        tool_call_id = None
        arguments = raw
    else:
        tool_call = tool_calls[0]
        tool_call_id = tool_call.get("id")
        arguments = tool_call.get("function", {}).get("arguments", {})

    def respond(result_obj):
        if tool_call_id:
            return {"results": [{"toolCallId": tool_call_id, "result": result_obj}]}
        return result_obj

    try:
        payload = schemas.PatientCreate(**arguments)
    except Exception as e:
        logger.error(f"AGENT CALL - invalid arguments: {e}")
        return respond({"success": False, "message": "Some of the information provided was invalid. Please ask the caller to repeat the affected field."})

    digits = payload.phone_number
    existing = db.query(models.Patient).filter(
        models.Patient.phone_number == digits,
        models.Patient.deleted_at.is_(None),
    ).first()

    if existing:
        logger.info(f"AGENT CALL - existing patient found for {digits}: {existing.patient_id}")
        return respond({
            "existing_patient": True,
            "patient_id": existing.patient_id,
            "first_name": existing.first_name,
            "last_name": existing.last_name,
            "message": f"Existing record found for {existing.first_name} {existing.last_name}.",
        })

    try:
        p = models.Patient(**payload.model_dump())
        db.add(p)
        db.commit()
        db.refresh(p)
        logger.info(f"AGENT CALL - registered new patient {p.patient_id}: {payload.first_name} {payload.last_name}")
        return respond({
            "existing_patient": False,
            "patient_id": p.patient_id,
            "first_name": p.first_name,
            "last_name": p.last_name,
            "message": "Patient registered successfully.",
        })
    except Exception as e:
        db.rollback()
        logger.error(f"AGENT CALL - registration FAILED: {e}")
        return respond({"success": False, "message": "Registration failed due to a server error. Please try again."})
