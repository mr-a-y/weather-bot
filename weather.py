
import requests


def get_weather(location="Toronto"):

    # Find the city's coordinates
    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"

    geocoding_params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    geo_response = requests.get(
        geocoding_url,
        params=geocoding_params,
        timeout=15
    )
    geo_response.raise_for_status()

    geo_data = geo_response.json()

    if not geo_data.get("results"):
        raise ValueError(f"Couldn't find the city: {location}")

    city = geo_data["results"][0]

    latitude = city["latitude"]
    longitude = city["longitude"]
    city_name = city["name"]
    country = city.get("country", "")

    # Get the weather
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "rain,"
            "snowfall,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()
    current = data["current"]

    # Weather condition information
    weather_code = current["weather_code"]

    weather_conditions = {
        0: ("☀️", "Clear sky"),
        1: ("🌤️", "Mainly clear"),
        2: ("⛅", "Partly cloudy"),
        3: ("☁️", "Overcast"),
        45: ("🌫️", "Fog"),
        48: ("🌫️", "Depositing rime fog"),
        51: ("🌦️", "Light drizzle"),
        53: ("🌦️", "Moderate drizzle"),
        55: ("🌧️", "Dense drizzle"),
        56: ("🌧️", "Freezing drizzle"),
        57: ("🌧️", "Dense freezing drizzle"),
        61: ("🌧️", "Slight rain"),
        63: ("🌧️", "Moderate rain"),
        65: ("🌧️", "Heavy rain"),
        66: ("🌧️", "Freezing rain"),
        67: ("🌧️", "Heavy freezing rain"),
        71: ("❄️", "Slight snowfall"),
        73: ("❄️", "Moderate snowfall"),
        75: ("🌨️", "Heavy snowfall"),
        77: ("❄️", "Snow grains"),
        80: ("🌦️", "Rain showers"),
        81: ("🌧️", "Moderate rain showers"),
        82: ("⛈️", "Violent rain showers"),
        85: ("🌨️", "Snow showers"),
        86: ("❄️", "Heavy snow showers"),
        95: ("⛈️", "Thunderstorm"),
        96: ("⛈️", "Thunderstorm with hail"),
        99: ("⛈️", "Severe thunderstorm with hail")
    }

    emoji, condition = weather_conditions.get(
        weather_code,
        ("🌡️", "Unknown conditions")
    )

    # Dynamic precipitation display
    snowfall = current["snowfall"]
    rain = current["rain"]
    precipitation = current["precipitation"]

    snow_codes = [71, 73, 75, 77, 85, 86]

    if weather_code in snow_codes or snowfall > 0:
        precipitation_message = (
            f"❄️ Snowfall: {snowfall} cm"
        )
    elif rain > 0:
        precipitation_message = (
            f"🌧️ Rain: {rain} mm"
        )
    else:
        precipitation_message = (
            f"💧 Precipitation: {precipitation} mm"
        )

    return (
        f"{emoji} **Weather in {city_name}, {country}**\n\n"
        f"🌤️ Conditions: {condition}\n"
        f"🌡️ Temperature: {current['temperature_2m']}°C\n"
        f"🤔 Feels like: {current['apparent_temperature']}°C\n"
        f"💧 Humidity: {current['relative_humidity_2m']}%\n"
        f"💨 Wind: {current['wind_speed_10m']} km/h\n"
        f"{precipitation_message}"
    )
