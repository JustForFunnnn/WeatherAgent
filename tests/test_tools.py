from weather_agent import tools


def test_weather_tool_schema():
    names = [t["function"]["name"] for t in tools.TOOLS]
    assert "get_weather" in names
    schema = tools.WEATHER_TOOL["function"]["parameters"]
    assert schema["required"] == ["city"]
    assert "city" in schema["properties"]


def test_dispatch_routes_to_weather(monkeypatch):
    monkeypatch.setattr(tools.weather, "get_current_weather",
                        lambda city: {"city": city, "ok": True})
    assert tools.dispatch("get_weather", {"city": "上海"}) == {"city": "上海", "ok": True}


def test_dispatch_missing_city():
    assert tools.dispatch("get_weather", {}) == {
        "error": "missing_argument", "argument": "city"}


def test_dispatch_unknown_tool():
    assert tools.dispatch("foo", {}) == {"error": "unknown_tool", "tool": "foo"}
