from weather_agent import colors


def test_colorize_wraps_when_supported(monkeypatch):
    monkeypatch.setattr(colors, "supports_color", lambda: True)
    assert colors.colorize("hi", "green") == "\033[92mhi\033[0m"


def test_colorize_plain_when_not_supported(monkeypatch):
    monkeypatch.setattr(colors, "supports_color", lambda: False)
    assert colors.colorize("hi", "green") == "hi"


def test_start_returns_open_code_when_supported(monkeypatch):
    monkeypatch.setattr(colors, "supports_color", lambda: True)
    assert colors.start("green") == "\033[92m"


def test_start_empty_when_not_supported(monkeypatch):
    monkeypatch.setattr(colors, "supports_color", lambda: False)
    assert colors.start("green") == ""


def test_colors_has_expected_keys():
    assert {"green", "yellow", "blue", "red"} <= set(colors.COLORS)


def test_enable_windows_ansi_is_safe_off_windows(monkeypatch):
    # 非 Windows 平台应直接返回、不抛异常
    monkeypatch.setattr(colors.sys, "platform", "linux")
    colors.enable_windows_ansi()
