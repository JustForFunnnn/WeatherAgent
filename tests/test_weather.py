import requests
from weather_agent import weather


class FakeResponse:
    def __init__(self, json_data, status=200):
        self._json = json_data
        self.status_code = status

    def json(self):
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"status {self.status_code}")


GEOCODE_OK = {
    "results": [
        {"latitude": 39.9075, "longitude": 116.3972, "name": "北京", "country": "中国"}
    ]
}
FORECAST_OK = {
    "current": {
        "temperature_2m": 28.3,
        "apparent_temperature": 30.1,
        "relative_humidity_2m": 45,
        "wind_speed_10m": 12.5,
        "weather_code": 0,
    }
}


def test_condition_from_code_known():
    assert weather._condition_from_code(0) == "晴"


def test_condition_from_code_unknown():
    assert weather._condition_from_code(12345) == "未知"


def test_geocode_success(monkeypatch):
    monkeypatch.setattr("weather_agent.weather.requests.get",
                        lambda *a, **k: FakeResponse(GEOCODE_OK))
    assert weather.geocode("北京") == (39.9075, 116.3972, "北京", "中国")


def test_geocode_not_found(monkeypatch):
    monkeypatch.setattr("weather_agent.weather.requests.get",
                        lambda *a, **k: FakeResponse({"results": []}))
    assert weather.geocode("无此城市") is None


def test_get_current_weather_success(monkeypatch):
    responses = iter([FakeResponse(GEOCODE_OK), FakeResponse(FORECAST_OK)])
    monkeypatch.setattr("weather_agent.weather.requests.get",
                        lambda *a, **k: next(responses))
    result = weather.get_current_weather("北京")
    assert result == {
        "city": "北京",
        "country": "中国",
        "temperature_c": 28.3,
        "apparent_temperature_c": 30.1,
        "relative_humidity_pct": 45,
        "wind_speed_kmh": 12.5,
        "condition": "晴",
    }


def test_get_current_weather_city_not_found(monkeypatch):
    monkeypatch.setattr("weather_agent.weather.requests.get",
                        lambda *a, **k: FakeResponse({"results": []}))
    assert weather.get_current_weather("无此城市") == {
        "error": "city_not_found", "city": "无此城市"}


def test_get_current_weather_network_error(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError("network down")
    monkeypatch.setattr("weather_agent.weather.requests.get", boom)
    assert weather.get_current_weather("北京") == {
        "error": "weather_service_unavailable", "city": "北京"}


def test_get_current_weather_http_error(monkeypatch):
    monkeypatch.setattr("weather_agent.weather.requests.get",
                        lambda *a, **k: FakeResponse({}, status=500))
    assert weather.get_current_weather("北京") == {
        "error": "weather_service_unavailable", "city": "北京"}
