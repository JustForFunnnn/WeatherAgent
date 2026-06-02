from weather_agent import weather

WEATHER_TOOL = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "查询指定城市的当前实时天气",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市名称，如 北京、上海、Tokyo",
                }
            },
            "required": ["city"],
        },
    },
}

TOOLS = [WEATHER_TOOL]


def dispatch(name: str, arguments: dict) -> dict:
    """把 LLM 的 tool_call 分发到具体实现，返回 dict 结果。"""
    if name == "get_weather":
        city = arguments.get("city")
        if not city:
            return {"error": "missing_argument", "argument": "city"}
        return weather.get_current_weather(city)
    return {"error": "unknown_tool", "tool": name}
