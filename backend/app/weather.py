
import requests

LATITUDE = 18.5204
LONGITUDE = 73.8567

API_URL = "https://api.open-meteo.com/v1/forecast"


def get_hourly_weather():
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "wind_speed_10m",
            "shortwave_radiation"
        ],
        "timezone": "Asia/Kolkata",
        "forecast_days": 2
    }

    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    hourly = data["hourly"]

    records = []

    for i, timestamp in enumerate(hourly["time"]):
        records.append({
            "time": timestamp,
            "temperature": hourly["temperature_2m"][i],
            "humidity": hourly["relative_humidity_2m"][i],
            "wind_speed": hourly["wind_speed_10m"][i],
            "solar_radiation": hourly["shortwave_radiation"][i]
        })

    return records


if __name__ == "__main__":
    weather = get_hourly_weather()

    print(f"City: Pune")
    print(f"Records fetched: {len(weather)}")
    print("\nFirst 5 hourly records:")

    for record in weather[:5]:
        print(record)
