from weather_agent import cli


class FakeAgent:
    def __init__(self, reply=None, error=False):
        self.reply = reply
        self.error = error
        self.seen = []

    def handle(self, msg):
        self.seen.append(msg)
        if self.error:
            raise RuntimeError("boom")
        return self.reply


def scripted_input(lines):
    it = iter(lines)
    return lambda prompt="": next(it)


def test_run_repl_normal_exchange():
    agent = FakeAgent(reply="北京是晴天")
    outputs = []
    cli.run_repl(agent,
                 input_fn=scripted_input(["北京天气", "exit"]),
                 output_fn=outputs.append)
    assert agent.seen == ["北京天气"]
    assert any("北京是晴天" in o for o in outputs)


def test_run_repl_handles_agent_error():
    agent = FakeAgent(error=True)
    outputs = []
    cli.run_repl(agent,
                 input_fn=scripted_input(["北京天气", "exit"]),
                 output_fn=outputs.append)
    assert any("暂时不可用" in o for o in outputs)


def test_run_repl_skips_empty_input():
    agent = FakeAgent(reply="x")
    outputs = []
    cli.run_repl(agent,
                 input_fn=scripted_input(["", "exit"]),
                 output_fn=outputs.append)
    assert agent.seen == []


def test_run_repl_colors_assistant_reply_green(monkeypatch):
    monkeypatch.setattr("weather_agent.colors.supports_color", lambda: True)
    agent = FakeAgent(reply="北京是晴天")
    outputs = []
    cli.run_repl(agent,
                 input_fn=scripted_input(["北京天气", "exit"]),
                 output_fn=outputs.append)
    # 助手回复整行被绿色包裹
    assert any("\033[92m" in o and "北京是晴天" in o for o in outputs)


def test_run_repl_user_prompt_is_yellow(monkeypatch):
    monkeypatch.setattr("weather_agent.colors.supports_color", lambda: True)
    seen_prompts = []

    def capture_input(prompt=""):
        seen_prompts.append(prompt)
        return "exit"

    cli.run_repl(FakeAgent(), input_fn=capture_input, output_fn=lambda *_: None)
    assert any("\033[93m" in p for p in seen_prompts)  # 你> 提示符为黄色
