import logging

from weather_agent.hooks import HookManager, create_logging_hooks, logging_hook


def test_register_and_emit_calls_callback():
    mgr = HookManager()
    seen = []
    mgr.register("before_llm_call", lambda event, data: seen.append((event, data)))
    mgr.emit("before_llm_call", {"x": 1})
    assert seen == [("before_llm_call", {"x": 1})]


def test_emit_unregistered_event_is_noop():
    mgr = HookManager()
    mgr.emit("after_llm_call", {})  # no hooks registered -> must not raise


def test_multiple_hooks_run_in_registration_order():
    mgr = HookManager()
    order = []
    mgr.register("on_error", lambda e, d: order.append("a"))
    mgr.register("on_error", lambda e, d: order.append("b"))
    mgr.emit("on_error", {})
    assert order == ["a", "b"]


def test_hook_exception_does_not_propagate():
    mgr = HookManager()
    ran = []

    def boom(event, data):
        raise RuntimeError("hook failed")

    mgr.register("before_tool_call", boom)
    mgr.register("before_tool_call", lambda e, d: ran.append("ran"))
    mgr.emit("before_tool_call", {})  # must not raise
    assert ran == ["ran"]  # a later hook still runs after an earlier one throws


def test_logging_hook_reports_function_call(caplog):
    with caplog.at_level(logging.INFO, logger="weather_agent"):
        logging_hook("after_llm_call", {"tool_calls": ["get_weather"], "content": None})
    assert "get_weather" in caplog.text


def test_create_logging_hooks_emits_logs(caplog):
    mgr = create_logging_hooks()
    with caplog.at_level(logging.INFO, logger="weather_agent"):
        mgr.emit("before_tool_call", {"name": "get_weather", "arguments": {"city": "北京"}})
    assert "get_weather" in caplog.text
