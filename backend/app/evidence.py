

import json
import uuid
import hashlib
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BASE_DIR / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def generate_evidence(
    shift_log,
    city="Pune, Maharashtra, India",
    scenario="Live",
    replay_date=None,
    worker_event=""
):
    record_id = f"HL-{uuid.uuid4().hex[:12].upper()}"

    timestamp = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).isoformat(timespec="seconds")

    is_demo = scenario.lower() == "demo"

    data_source = (
        "Open-Meteo Historical Archive (estimated environmental data)"
        if is_demo
        else "Open-Meteo Forecast API (estimated environmental data)"
    )

    evidence_data = {
        "record_id": record_id,
        "created_at": timestamp,
        "city": city,
        "scenario": "Demo scenario" if is_demo else "Live scenario",
        "replay_date": replay_date if is_demo else None,
        "data_source": data_source,
        "shift_time_source": "Self-reported",
        "worker_event": {
            "description": worker_event.strip(),
            "source": "Worker-reported",
            "independently_verified": False
        },
        "indicator": "Estimated heat-risk indicator (not WBGT)",
        "method": "Stull (2011) wet-bulb approximation",
        "risk_band_assumptions": {
            "GREEN": "Estimated wet-bulb below 24°C",
            "AMBER": "Estimated wet-bulb 24°C to below 27°C",
            "RED": "Estimated wet-bulb 27°C or above",
            "note": "Prototype bands, not regulatory thresholds."
        },
        "shift_log": shift_log
    }

    canonical_data = json.dumps(
        evidence_data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    ).encode("utf-8")

    sha256_hash = hashlib.sha256(canonical_data).hexdigest()

    json_path = EVIDENCE_DIR / f"{record_id}.json"
    hash_path = EVIDENCE_DIR / f"{record_id}.sha256"
    pdf_path = EVIDENCE_DIR / f"{record_id}.pdf"

    json_path.write_bytes(canonical_data)
    hash_path.write_text(sha256_hash, encoding="utf-8")

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("HeatLedger", styles["Title"]))
    story.append(Paragraph(
        "Workplace Heat Exposure Evidence Record",
        styles["Heading2"]
    ))
    story.append(Spacer(1, 12))

    details = [
        ["Record ID", record_id],
        ["Created at", timestamp],
        ["City", city],
        ["Scenario", "Demo scenario" if is_demo else "Live scenario"],
        ["Replay date", replay_date or "Not applicable"],
        ["Environmental source", data_source],
        ["Indicator", "Estimated heat-risk indicator (not WBGT)"],
        ["Method", "Stull (2011) wet-bulb approximation"]
    ]

    details_table = Table(details, colWidths=[45 * mm, 115 * mm])
    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))
    story.append(details_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Shift Summary", styles["Heading2"]))

    summary = [
        ["Metric", "Hours"],
        ["Total logged hours", str(shift_log["logged_hours"])],
        ["GREEN", str(shift_log["green_hours"])],
        ["AMBER", str(shift_log["amber_hours"])],
        ["RED", str(shift_log["red_hours"])],
        ["Risky hours", str(shift_log["risky_hours"])]
    ]

    summary_table = Table(summary, colWidths=[80 * mm, 80 * mm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Hourly Risk Timeline", styles["Heading2"]))

    hourly_rows = [
        ["Time", "Temp °C", "Humidity %", "Wet Bulb °C", "Risk"]
    ]

    for record in shift_log["hourly_records"]:
        hourly_rows.append([
            record["time"],
            str(record["temperature"]),
            str(record["humidity"]),
            str(record["estimated_wet_bulb"]),
            record["risk_level"]
        ])

    hourly_table = Table(
        hourly_rows,
        repeatRows=1,
        colWidths=[37 * mm, 25 * mm, 27 * mm, 35 * mm, 28 * mm]
    )
    hourly_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("FONTSIZE", (0, 0), (-1, -1), 8)
    ]))
    story.append(hourly_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Worker-Reported Event", styles["Heading2"]))
    event_text = worker_event.strip() or "No event reported."
    story.append(Paragraph(escape(event_text), styles["BodyText"]))
    story.append(Spacer(1, 15))

    story.append(Paragraph("Data Provenance", styles["Heading2"]))
    story.append(Paragraph(
        "Environmental data: Open-Meteo, estimated. "
        "Shift times: self-reported. "
        "Method: Stull (2011) wet-bulb, prototype bands, "
        "not regulatory thresholds.",
        styles["BodyText"]
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Integrity Verification", styles["Heading2"]))
    story.append(Paragraph(
        f"SHA-256: {sha256_hash}",
        styles["Code"]
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "The hash checks whether this JSON record matches its stored "
        "reference hash. It does not independently prove that recorded "
        "events occurred or that a worker was present. The reference hash "
        "is stored separately from the public evidence file on the same "
        "server. This does not protect against an administrator who can "
        "modify both files. Independent storage or digital signing is a "
        "future improvement.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Wet-bulb values are estimates, not measured WBGT values, "
        "medical safety certifications, or regulatory determinations.",
        styles["BodyText"]
    ))

    document.build(story)

    return {
        "record_id": record_id,
        "timestamp": timestamp,
        "sha256": sha256_hash,
        "json_path": str(json_path),
        "pdf_path": str(pdf_path)
    }
