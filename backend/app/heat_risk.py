
import math


def calculate_wet_bulb(temperature, humidity):
    """
    Estimate natural wet-bulb temperature using
    the Stull (2011) approximation.

    Valid approximately for:
    Temperature: -20 to 50 °C
    Relative humidity: 5 to 99 %
    """

    if not -20 <= temperature <= 50:
        raise ValueError("Temperature outside Stull's approximate range")

    if not 5 <= humidity <= 99:
        raise ValueError("Humidity outside Stull's approximate range")

    t = temperature
    rh = humidity

    tw = (
        t * math.atan(0.151977 * math.sqrt(rh + 8.313659))
        + math.atan(t + rh)
        - math.atan(rh - 1.676331)
        + 0.00391838 * rh ** 1.5 * math.atan(0.023101 * rh)
        - 4.686035
    )

    return round(tw, 2)


def classify_heat_risk(wet_bulb):
    """
    Prototype screening bands, not official WBGT thresholds.
    """

    if wet_bulb < 24:
        return "GREEN"

    elif wet_bulb < 27:
        return "AMBER"

    else:
        return "RED"


def estimate_heat_risk(record):
    wet_bulb = calculate_wet_bulb(
        record["temperature"],
        record["humidity"]
    )

    return {
        **record,
        "estimated_wet_bulb": wet_bulb,
        "risk_level": classify_heat_risk(wet_bulb),
        "indicator_type": "Estimated heat-risk indicator (not WBGT)"
    }
