
RISK_COLORS = {
    "GREEN": "#22C55E",
    "AMBER": "#F59E0B",
    "RED": "#EF4444"
}


def build_timeline(shift_log):
    timeline = []

    for record in shift_log["hourly_records"]:
        risk = record["risk_level"]

        timeline.append({
            "time": record["time"],
            "risk_level": risk,
            "color": RISK_COLORS[risk],
            "estimated_wet_bulb": record["estimated_wet_bulb"],
            "temperature": record["temperature"]
        })

    return {
        "timeline": timeline,
        "total_hours": shift_log["logged_hours"],
        "risky_hours": shift_log["risky_hours"],
        "risk_summary": {
            "GREEN": shift_log["green_hours"],
            "AMBER": shift_log["amber_hours"],
            "RED": shift_log["red_hours"]
        }
    }
