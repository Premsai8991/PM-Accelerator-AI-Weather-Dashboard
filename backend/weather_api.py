import requests


def is_coordinate_input(location: str):
    parts = location.split(",")

    if len(parts) != 2:
        return False

    try:
        latitude = float(parts[0].strip())
        longitude = float(parts[1].strip())
        return latitude, longitude
    except ValueError:
        return False


def get_coordinates(location: str):
    geocode_url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(geocode_url, params=params, timeout=10)

    if response.status_code != 200:
        raise Exception("Unable to connect to geocoding service.")

    data = response.json()

    if "results" not in data or len(data["results"]) == 0:
        raise ValueError("Location not found. Please enter a valid city or place.")

    result = data["results"][0]

    return {
        "name": result.get("name"),
        "country": result.get("country"),
        "latitude": result.get("latitude"),
        "longitude": result.get("longitude")
    }


def get_weather_data(latitude: float, longitude: float, start_date: str, end_date: str):
    weather_url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "start_date": start_date,
        "end_date": end_date
    }

    response = requests.get(weather_url, params=params, timeout=10)

    if response.status_code != 200:
        raise Exception("Unable to fetch weather data.")

    return response.json()


def create_weather_summary(weather_data: dict):
    daily = weather_data.get("daily", {})

    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    precipitation = daily.get("precipitation_sum", [])

    if not max_temps or not min_temps:
        return {
            "average_temperature": None,
            "max_temperature": None,
            "min_temperature": None,
            "summary": "Weather data was not available for the selected date range."
        }

    all_temps = max_temps + min_temps
    avg_temp = round(sum(all_temps) / len(all_temps), 2)
    max_temp = max(max_temps)
    min_temp = min(min_temps)
    total_rain = round(sum(precipitation), 2) if precipitation else 0

    summary = (
        f"The forecast shows an average temperature of {avg_temp}°C, "
        f"with a high of {max_temp}°C and a low of {min_temp}°C. "
        f"Total expected precipitation is {total_rain} mm."
    )

    return {
        "average_temperature": avg_temp,
        "max_temperature": max_temp,
        "min_temperature": min_temp,
        "summary": summary
    }