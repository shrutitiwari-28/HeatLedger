from pathlib import Path
import os
import hmac

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.verify import verify_evidence
from app.weather_source import fetch_historical
from app.heat_risk import estimate_heat_risk
from app.shift_log import build_shift_log
from app.evidence import generate_evidence
from app.qr_code import generate_qr

BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BASE_DIR / "evidence"
FRONTEND_DIR = BASE_DIR / "frontend"

LATITUDE = 18.5204
LONGITUDE = 73.8567
DEMO_DATE = "2026-05-23"

app = FastAPI(
    title="HeatLedger API",
    description="Workplace heat-risk evidence and verification API",
    version="1.0.0"
)


class DemoRequest(BaseModel):
    worker_event: str = Field(default="", max_length=500)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/generate-demo")
def generate_demo(
    payload: DemoRequest,
    request: Request
):
    try:
        raw_records = fetch_historical(
            LATITUDE,
            LONGITUDE,
            DEMO_DATE,
            DEMO_DATE
        )

        estimated_records = [
            estimate_heat_risk(record)
            for record in raw_records
        ]

        shift_log = build_shift_log(
            estimated_records,
            f"{DEMO_DATE}T09:00",
            f"{DEMO_DATE}T17:00"
        )

        if not shift_log["hourly_records"]:
            raise ValueError("No hourly records found for the demo shift.")

       
        evidence = generate_evidence(
            shift_log=shift_log,
            city="Pune, Maharashtra, India",
            scenario="Demo",
            replay_date=DEMO_DATE,
            worker_event=payload.worker_event
        )

        base_url = str(request.base_url).rstrip("/")

        verification_url = f"{base_url}/verify.html?id={evidence['record_id']}"

        qr_path = generate_qr(
            evidence["record_id"],
            verification_url
        )

        return {
            "status": "success",
            "scenario": "Demo scenario",
            "replay_date": DEMO_DATE,
            "record_id": evidence["record_id"],
            "sha256": evidence["sha256"],
            "shift_summary": {
                "logged_hours": shift_log["logged_hours"],
                "green_hours": shift_log["green_hours"],
                "amber_hours": shift_log["amber_hours"],
                "red_hours": shift_log["red_hours"],
                "risky_hours": shift_log["risky_hours"]
            },
            "worker_event": payload.worker_event,
            "verification_url": verification_url,
            "json_url": f"/evidence/{evidence['record_id']}.json",
            "pdf_url": f"/evidence/{evidence['record_id']}.pdf",
            "qr_url": f"/evidence/{evidence['record_id']}.png"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Demo generation failed: {str(error)}"
        )


@app.get("/verify/{record_id}")
def verify_record(record_id: str):
    result = verify_evidence(record_id)

    if result["status"] == "NOT_FOUND":
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    return result


@app.post("/__test/tamper/{record_id}")
def deployed_tamper_test(record_id: str, request: Request):
    expected_token = os.getenv("TAMPER_TEST_TOKEN")
    supplied_token = request.headers.get("x-test-token", "")

    if not expected_token or not hmac.compare_digest(
        expected_token, supplied_token
    ):
        raise HTTPException(status_code=404, detail="Not found")

    if Path(record_id).name != record_id:
        raise HTTPException(status_code=400, detail="Invalid record ID")

    json_path = EVIDENCE_DIR / f"{record_id}.json"

    if not json_path.is_file():
        raise HTTPException(status_code=404, detail="Record not found")

    original_data = json_path.read_bytes()

    try:
        json_path.write_bytes(original_data + b"\n")
        tampered_result = verify_evidence(record_id)
    finally:
        json_path.write_bytes(original_data)

    restored_result = verify_evidence(record_id)

    return {
        "tampered_status": tampered_result["status"],
        "restored_status": restored_result["status"],
        "original_record_restored": restored_result["verified"]
    }

@app.get("/evidence/{filename}")
def get_evidence_file(filename: str):
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    if filename.endswith(".json") or filename.endswith(".pdf"):
        file_path = EVIDENCE_DIR / filename
    elif filename.endswith(".png"):
        file_path = EVIDENCE_DIR / "qr_codes" / filename
    else:
        raise HTTPException(status_code=400, detail="File type not allowed")

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(file_path)


app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)
