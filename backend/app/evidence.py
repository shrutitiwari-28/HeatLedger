
import json
import uuid
import hashlib

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = BASE_DIR / "evidence"

EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def generate_evidence(shift_log, city="Pune, Maharashtra, India"):

    record_id = f"HL-{uuid.uuid4().hex[:12].upper()}"

    timestamp = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).isoformat(timespec="seconds")

    evidence_data = {
        "record_id": record_id,
        "created_at": timestamp,
        "city": city,
        "data_source": "Open-Meteo Forecast API",
        "indicator": "Estimated heat-risk indicator (not WBGT)",
        "method": "Stull wet-bulb approximation",
        "risk_band_assumptions": {
            "GREEN": "Estimated wet-bulb below 24°C",
            "AMBER": "Estimated wet-bulb 24°C to below 27°C",
            "RED": "Estimated wet-bulb 27°C or above",
            "note": "Prototype screening bands, not official WBGT thresholds."
        },
        "shift_log": shift_log
    }

    # Create canonical JSON for integrity verification.
    canonical_data = json.dumps(
        evidence_data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    ).encode("utf-8")

    # Calculate SHA-256 hash.
    sha256_hash = hashlib.sha256(canonical_data).hexdigest()

    # Save original evidence data.
    json_path = EVIDENCE_DIR / f"{record_id}.json"
    json_path.write_bytes(canonical_data)

    # Generate PDF.
    pdf_path = EVIDENCE_DIR / f"{record_id}.pdf"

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
        ["Data source", "Open-Meteo Forecast API"],
        ["Indicator", "Estimated heat risk (NOT WBGT)"],
        ["Method", "Stull wet-bulb approximation"]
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

    story.append(Paragraph("Integrity Verification", styles["Heading2"]))

    story.append(Paragraph(
        f"SHA-256: {sha256_hash}",
        styles["Code"]
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "This hash verifies the integrity of the associated canonical "
        "JSON evidence record. It does not independently prove that "
        "the recorded events occurred or that a worker was present.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Heat-risk values are estimates based on forecast weather data. "
        "They are not measured WBGT values or medical safety certifications.",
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
