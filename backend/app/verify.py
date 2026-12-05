import hashlib
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BASE_DIR / "evidence"


def verify_evidence(record_id):
    json_path = EVIDENCE_DIR / f"{record_id}.json"
    hash_path = EVIDENCE_DIR / f"{record_id}.sha256"

    if not json_path.exists() or not hash_path.exists():
        return {
            "verified": False,
            "status": "NOT_FOUND",
            "message": "Evidence file or original hash not found."
        }

    data = json_path.read_bytes()

    try:
        evidence = json.loads(data)
    except json.JSONDecodeError:
        return {
            "verified": False,
            "status": "INVALID_JSON",
            "message": "Evidence file is not valid JSON."
        }

    if evidence.get("record_id") != record_id:
        return {
            "verified": False,
            "status": "RECORD_MISMATCH",
            "message": "Record ID does not match."
        }

    original_hash = hash_path.read_text(encoding="utf-8").strip()
    calculated_hash = hashlib.sha256(data).hexdigest()
    is_valid = calculated_hash == original_hash

    return {
        "verified": is_valid,
        "status": "VALID" if is_valid else "TAMPERED",
        "record_id": record_id,
        "calculated_hash": calculated_hash,
        "message": (
            "Evidence integrity verified."
            if is_valid
            else "Evidence file has been modified."
        )
    }