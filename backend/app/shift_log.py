
from datetime import datetime


def build_shift_log(records, shift_start, shift_end):
    """
    Build a shift log using hourly estimated heat-risk records.

    Times must use the same local timezone and ISO format.
    """

    start = datetime.fromisoformat(shift_start)
    end = datetime.fromisoformat(shift_end)

    if start >= end:
        raise ValueError("Shift end must be after shift start")

    shift_records = []

    for record in records:
        record_time = datetime.fromisoformat(record["time"])

        if start <= record_time < end:
            shift_records.append({
                "time": record["time"],
                "temperature": record["temperature"],
                "humidity": record["humidity"],
                "wind_speed": record["wind_speed"],
                "solar_radiation": record["solar_radiation"],
                "estimated_wet_bulb": record["estimated_wet_bulb"],
                "risk_level": record["risk_level"]
            })

    green_hours = sum(
        r["risk_level"] == "GREEN" for r in shift_records
    )

    amber_hours = sum(
        r["risk_level"] == "AMBER" for r in shift_records
    )

    red_hours = sum(
        r["risk_level"] == "RED" for r in shift_records
    )

    return {
        "shift_start": shift_start,
        "shift_end": shift_end,
        "logged_hours": len(shift_records),
        "green_hours": green_hours,
        "amber_hours": amber_hours,
        "red_hours": red_hours,
        "risky_hours": amber_hours + red_hours,
        "hourly_records": shift_records
    }
