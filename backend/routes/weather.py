from flask import Blueprint, current_app, jsonify, request
import requests

weather_bp = Blueprint("weather", __name__, url_prefix="/api/weather")

WMO_WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def _has_openweathermap_key(api_key):
    if not api_key:
        return False
    placeholders = {"your_openweathermap_api_key", "changeme", "your-api-key"}
    return api_key.lower() not in placeholders


def _fetch_openweathermap(city, lat, lon, api_key, base_url):
    params = {"appid": api_key, "units": "metric", "cnt": 8}
    if city:
        params["q"] = city
    else:
        params["lat"] = lat
        params["lon"] = lon

    response = requests.get(base_url, params=params, timeout=12)
    if response.status_code == 404:
        return None, (jsonify({"error": f"City '{city}' not found in weather service."}), 404)
    if response.status_code == 401:
        return None, (jsonify({"error": "Configured WEATHER_API_KEY was rejected by OpenWeatherMap."}), 502)
    if response.status_code != 200:
        return None, (jsonify({"error": "Weather API returned an unexpected error."}), 502)

    data = response.json()
    entries = data.get("list", [])
    if not entries:
        return None, (jsonify({"error": "No forecast entries returned by weather API."}), 502)

    current_item = entries[0]
    city_info = data.get("city", {})
    forecast = []
    for item in entries[:6]:
        weather_list = item.get("weather") or [{}]
        rain_3h = (item.get("rain") or {}).get("3h", 0.0)
        forecast.append(
            {
                "timestamp": item.get("dt_txt"),
                "temperature_c": round(float(item["main"]["temp"]), 1),
                "humidity_percent": round(float(item["main"]["humidity"]), 1),
                "rainfall_mm": round(float(rain_3h), 2),
                "wind_speed_ms": round(float((item.get("wind") or {}).get("speed", 0.0)), 1),
                "condition": weather_list[0].get("description", "Clear").title(),
            }
        )

    current_weather = (current_item.get("weather") or [{}])[0]
    current_rain = (current_item.get("rain") or {}).get("3h", 0.0)
    return {
        "provider": "OpenWeatherMap",
        "city": city_info.get("name") or city or "Selected Location",
        "country": city_info.get("country", ""),
        "current": {
            "temperature_c": round(float(current_item["main"]["temp"]), 1),
            "humidity_percent": round(float(current_item["main"]["humidity"]), 1),
            "rainfall_mm": round(float(current_rain), 2),
            "wind_speed_ms": round(float((current_item.get("wind") or {}).get("speed", 0.0)), 1),
            "condition": current_weather.get("description", "Clear").title(),
        },
        "forecast": forecast,
    }, None


def _fetch_open_meteo(city, lat, lon):
    resolved_name = city or "Selected Coordinates"
    resolved_country = ""

    if city:
        geo_resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=12,
        )
        if geo_resp.status_code != 200:
            return None, (jsonify({"error": "Failed to geocode city name."}), 502)
        geo_data = geo_resp.json()
        results = geo_data.get("results") or []
        if not results:
            return None, (jsonify({"error": f"City '{city}' not found."}), 404)
        top = results[0]
        lat = top["latitude"]
        lon = top["longitude"]
        resolved_name = top.get("name", city)
        resolved_country = top.get("country_code", "")

    meteo_resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,rain,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
            "timezone": "auto",
            "forecast_days": 5,
        },
        timeout=12,
    )
    if meteo_resp.status_code != 200:
        return None, (jsonify({"error": "Open-Meteo weather API returned an error."}), 502)

    data = meteo_resp.json()
    current = data.get("current", {})
    daily = data.get("daily", {})

    times = daily.get("time", [])
    temp_max = daily.get("temperature_2m_max", [])
    temp_min = daily.get("temperature_2m_min", [])
    precip = daily.get("precipitation_sum", [])
    codes = daily.get("weather_code", [])

    forecast = []
    for idx in range(min(5, len(times))):
        max_t = float(temp_max[idx]) if idx < len(temp_max) else 0.0
        min_t = float(temp_min[idx]) if idx < len(temp_min) else 0.0
        avg_t = round((max_t + min_t) / 2.0, 1)
        code = int(codes[idx]) if idx < len(codes) else 0
        rain_val = round(float(precip[idx]), 2) if idx < len(precip) else 0.0
        forecast.append(
            {
                "timestamp": times[idx],
                "temperature_c": avg_t,
                "temp_min_c": round(min_t, 1),
                "temp_max_c": round(max_t, 1),
                "humidity_percent": round(float(current.get("relative_humidity_2m", 60)), 1),
                "rainfall_mm": rain_val,
                "condition": WMO_WEATHER_DESCRIPTIONS.get(code, "Variable"),
            }
        )

    current_code = int(current.get("weather_code", 0))
    return {
        "provider": "Open-Meteo (set WEATHER_API_KEY in .env for OpenWeatherMap)",
        "city": resolved_name,
        "country": resolved_country,
        "current": {
            "temperature_c": round(float(current.get("temperature_2m", 0.0)), 1),
            "humidity_percent": round(float(current.get("relative_humidity_2m", 0.0)), 1),
            "rainfall_mm": round(float(current.get("rain", 0.0)), 2),
            "wind_speed_ms": round(float(current.get("wind_speed_10m", 0.0)) / 3.6, 1),
            "condition": WMO_WEATHER_DESCRIPTIONS.get(current_code, "Clear"),
        },
        "forecast": forecast,
    }, None


@weather_bp.get("/")
@weather_bp.get("")
def get_weather():
    city = str(request.args.get("city", "")).strip()
    lat_raw = request.args.get("lat")
    lon_raw = request.args.get("lon")

    lat = None
    lon = None
    if not city:
        if lat_raw is None or lon_raw is None:
            return jsonify({"error": "Provide either a 'city' query parameter or both 'lat' and 'lon'."}), 400
        try:
            lat = float(lat_raw)
            lon = float(lon_raw)
        except ValueError:
            return jsonify({"error": "lat and lon must be valid numbers."}), 400
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return jsonify({"error": "lat/lon coordinates are out of range."}), 400

    api_key = current_app.config.get("WEATHER_API_KEY", "")
    base_url = current_app.config.get(
        "WEATHER_API_BASE_URL",
        "https://api.open-meteo.com/v1/forecast",
    )

    try:
        if _has_openweathermap_key(api_key):
            payload, error_resp = _fetch_openweathermap(city, lat, lon, api_key, base_url)
        else:
            payload, error_resp = _fetch_open_meteo(city, lat, lon)
    except requests.RequestException:
        return jsonify({"error": "Unable to reach weather service right now."}), 502

    if error_resp:
        return error_resp
    return jsonify(payload), 200
