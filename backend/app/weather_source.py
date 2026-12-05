
import requests
from datetime import date, timedelta

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

HOURLY_FIELDS = [
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "shortwave_radiation"
]


def fetch_historical(latitude, longitude, start_date, end_date):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("Start date must be before end date")

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": HOURLY_FIELDS,
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(ARCHIVE_URL, params=params, timeout=60)
    response.raise_for_status()

    hourly = response.json()["hourly"]
    records = []

    for i, timestamp in enumerate(hourly["time"]):
        values = {
            "temperature": hourly["temperature_2m"][i],
            "humidity": hourly["relative_humidity_2m"][i],
            "wind_speed": hourly["wind_speed_10m"][i],
            "solar_radiation": hourly["shortwave_radiation"][i]
        }

        if any(value is None for value in values.values()):
            continue

        records.append({
            "time": timestamp,
            **values,
            "data_source": "Open-Meteo historical archive"
        })

    return records


def find_peak_stress_day(
    latitude,
    longitude,
    start_date,
    end_date,
    wet_bulb_function
):
    records = fetch_historical(
        latitude, longitude, start_date, end_date
    )

    daily_peaks = {}

    for record in records:
        wet_bulb = wet_bulb_function(
            record["temperature"],
            record["humidity"]
        )

        day = record["time"][:10]

        if day not in daily_peaks or wet_bulb > daily_peaks[day]["peak_wet_bulb"]:
            daily_peaks[day] = {
                "date": day,
                "peak_wet_bulb": wet_bulb,
                "peak_time": record["time"],
                "temperature": record["temperature"],
                "humidity": record["humidity"]
            }

    if not daily_peaks:
        raise ValueError("No usable historical weather records found")

    return max(
        daily_peaks.values(),
        key=lambda item: item["peak_wet_bulb"]
    )
