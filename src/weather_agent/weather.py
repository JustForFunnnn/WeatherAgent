import requests

OPEN_METEO_GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_FORECAST = "https://api.open-meteo.com/v1/forecast"
HTTP_TIMEOUT = 10

# WMO weather code → 可读中文天气状况
WMO_CODES = {
    0: "晴",
    1: "晴间多云", 2: "多云", 3: "阴",
    45: "雾", 48: "雾凇",
    51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨",
    56: "冻毛毛雨", 57: "冻毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "冻雨", 67: "冻雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪粒",
    80: "阵雨", 81: "阵雨", 82: "强阵雨",
    85: "阵雪", 86: "强阵雪",
    95: "雷阵雨", 96: "雷阵雨伴冰雹", 99: "强雷阵雨伴冰雹",
}


def _condition_from_code(code) -> str:
    return WMO_CODES.get(code, "未知")


def geocode(city):
    """城市名 → (lat, lon, name, country)，未找到返回 None。"""
    resp = requests.get(
        OPEN_METEO_GEOCODE,
        params={"name": city, "count": 1, "language": "zh"},
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        return None
    r = results[0]
    return (r["latitude"], r["longitude"], r["name"], r.get("country", ""))


def get_current_weather(city: str) -> dict:
    """查询城市当前天气。成功返回结构化 dict，失败返回 {"error": ...}。"""
    try:
        loc = geocode(city)
        if loc is None:
            return {"error": "city_not_found", "city": city}
        lat, lon, name, country = loc
        resp = requests.get(
            OPEN_METEO_FORECAST,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,"
                           "relative_humidity_2m,wind_speed_10m,weather_code",
            },
            timeout=HTTP_TIMEOUT,
        )
        resp.raise_for_status()
        cur = resp.json()["current"]
        return {
            "city": name,
            "country": country,
            "temperature_c": cur["temperature_2m"],
            "apparent_temperature_c": cur["apparent_temperature"],
            "relative_humidity_pct": cur["relative_humidity_2m"],
            "wind_speed_kmh": cur["wind_speed_10m"],
            "condition": _condition_from_code(cur["weather_code"]),
        }
    except requests.RequestException:
        return {"error": "weather_service_unavailable", "city": city}
