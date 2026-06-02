import sys

from weather_agent import colors
from weather_agent.agent import WeatherAgent
from weather_agent.config import load_config
from weather_agent.hooks import create_logging_hooks, setup_logging

EXIT_WORDS = ("exit", "quit", "退出")


def _green(text):
    return colors.colorize(text, "green")


def _reset_terminal():
    """用户输入完成后关闭绿色，避免污染后续（无色）日志。仅在终端上色时执行。"""
    if colors.supports_color():
        sys.stdout.write(colors.RESET)
        sys.stdout.flush()


def run_repl(agent, input_fn=input, output_fn=print):
    output_fn(_green("天气助手已启动。问我某个城市的天气，输入 exit / quit / 退出 结束。"))
    while True:
        try:
            # 提示符与用户输入显示为黄色（持续上色，读完输入后再 reset）
            user_input = input_fn(colors.start("yellow") + "你> ")
        except (EOFError, KeyboardInterrupt):
            _reset_terminal()
            output_fn(_green("再见！"))
            break
        _reset_terminal()
        user_input = user_input.strip()
        if not user_input:
            continue
        if user_input.lower() in EXIT_WORDS:
            output_fn(_green("再见！"))
            break
        try:
            reply = agent.handle(user_input)
            output_fn(_green(f"助手> {reply}"))
        except Exception:
            output_fn(_green("助手> 抱歉，AI 服务暂时不可用，请稍后再试。"))


def main():
    setup_logging()
    config = load_config()
    hooks = create_logging_hooks()
    agent = WeatherAgent.from_config(config, hooks=hooks)
    run_repl(agent)


if __name__ == "__main__":
    main()
