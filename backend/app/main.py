
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.verify import verify_evidence

BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BASE_DIR / "evidence"
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="HeatLedger API",
    description="Workplace heat-risk evidence and verification API",
    version="1.0.0"
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/verify/{record_id}")
def verify_record(record_id: str):
    result = verify_evidence(record_id)

    if result["status"] == "NOT_FOUND":
        raise HTTPException(status_code=404, detail=result["message"])

    return result


@app.get("/evidence/{filename}")
def get_evidence_file(filename: str):
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    allowed_extensions = {".json", ".pdf", ".png"}

    if Path(filename).suffix.lower() not in allowed_extensions:
        raise HTTPException(status_code=400, detail="File type not allowed")

    if filename.endswith(".json"):
        file_path = EVIDENCE_DIR / filename
    elif filename.endswith(".pdf"):
        file_path = EVIDENCE_DIR / filename
    else:
        file_path = EVIDENCE_DIR / "qr_codes" / filename

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(file_path)


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
