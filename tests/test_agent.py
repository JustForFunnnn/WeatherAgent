from types import SimpleNamespace

import pytest

from weather_agent import agent as agent_module
from weather_agent.agent import WeatherAgent
from weather_agent.hooks import HookManager


def make_tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id, type="function",
        function=SimpleNamespace(name=name, arguments=arguments))


def make_response(content=None, tool_calls=None):
    msg = SimpleNamespace(content=content, tool_calls=tool_calls)
    return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


class FakeCompletions:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self._responses.pop(0)


def make_client(responses):
    completions = FakeCompletions(responses)
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    client._completions = completions
    return client


def test_handle_returns_content_without_tool():
    client = make_client([make_response(content="你好！")])
    a = WeatherAgent(client, "gpt-5-mini")
    assert a.handle("你好") == "你好！"


def test_handle_executes_tool_then_final(monkeypatch):
    monkeypatch.setattr(agent_module.tools, "dispatch",
                        lambda name, args: {"city": args["city"], "condition": "晴"})
    responses = [
        make_response(tool_calls=[
            make_tool_call("c1", "get_weather", '{"city": "北京"}')]),
        make_response(content="北京现在是晴天。"),
    ]
    client = make_client(responses)
    a = WeatherAgent(client, "gpt-5-mini")
    reply = a.handle("北京天气")
    assert reply == "北京现在是晴天。"
    assert len(client._completions.calls) == 2
    tool_msgs = [m for m in a.messages if m.get("role") == "tool"]
    assert len(tool_msgs) == 1
    assert "晴" in tool_msgs[0]["content"]


def test_handle_emits_lifecycle_hooks(monkeypatch):
    monkeypatch.setattr(agent_module.tools, "dispatch",
                        lambda name, args: {"city": args["city"], "condition": "晴"})
    events = []
    hooks = HookManager()
    for ev in ("before_llm_call", "after_llm_call",
               "before_tool_call", "after_tool_call"):
        hooks.register(ev, lambda event, data: events.append(event))
    responses = [
        make_response(tool_calls=[
            make_tool_call("c1", "get_weather", '{"city": "北京"}')]),
        make_response(content="北京现在是晴天。"),
    ]
    client = make_client(responses)
    a = WeatherAgent(client, "gpt-5-mini", hooks=hooks)
    a.handle("北京天气")
    assert events.count("before_llm_call") == 2   # 两轮 LLM 调用
    assert events.count("before_tool_call") == 1
    assert events.count("after_tool_call") == 1
    assert "after_llm_call" in events


def test_handle_emits_on_error(monkeypatch):
    hooks = HookManager()
    errors = []
    hooks.register("on_error", lambda event, data: errors.append(data["error"]))

    class BoomCompletions:
        def create(self, **kwargs):
            raise RuntimeError("api down")

    client = SimpleNamespace(chat=SimpleNamespace(completions=BoomCompletions()))
    a = WeatherAgent(client, "gpt-5-mini", hooks=hooks)
    with pytest.raises(RuntimeError):
        a.handle("北京天气")
    assert len(errors) == 1
    assert isinstance(errors[0], RuntimeError)


def test_handle_returns_empty_string_when_content_none():
    client = make_client([make_response(content=None)])
    a = WeatherAgent(client, "gpt-5-mini")
    assert a.handle("你好") == ""


def test_handle_tolerates_malformed_tool_arguments(monkeypatch):
    captured = {}

    def fake_dispatch(name, args):
        captured["args"] = args
        return {"ok": True}

    monkeypatch.setattr(agent_module.tools, "dispatch", fake_dispatch)
    responses = [
        make_response(tool_calls=[make_tool_call("c1", "get_weather", "not json")]),
        make_response(content="好的。"),
    ]
    client = make_client(responses)
    a = WeatherAgent(client, "gpt-5-mini")
    reply = a.handle("北京天气")
    assert reply == "好的。"
    assert captured["args"] == {}  # 非法 JSON 退化为空参数，不崩


def test_handle_max_iterations(monkeypatch):
    monkeypatch.setattr(agent_module.tools, "dispatch",
                        lambda name, args: {"ok": True})
    responses = [
        make_response(tool_calls=[
            make_tool_call(f"c{i}", "get_weather", '{"city": "北京"}')])
        for i in range(agent_module.MAX_TOOL_ITERATIONS)
    ]
    client = make_client(responses)
    a = WeatherAgent(client, "gpt-5-mini")
    reply = a.handle("北京天气")
    assert "工具调用次数过多" in reply
