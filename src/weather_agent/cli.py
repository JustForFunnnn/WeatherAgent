from weather_agent.agent import WeatherAgent
from weather_agent.config import load_config
from weather_agent.hooks import create_logging_hooks, setup_logging

EXIT_WORDS = ("exit", "quit", "退出")


def run_repl(agent, input_fn=input, output_fn=print):
    output_fn("天气助手已启动。问我某个城市的天气，输入 exit / quit / 退出 结束。")
    while True:
        try:
            user_input = input_fn("你> ").strip()
        except (EOFError, KeyboardInterrupt):
            output_fn("再见！")
            break
        if not user_input:
            continue
        if user_input.lower() in EXIT_WORDS:
            output_fn("再见！")
            break
        try:
            reply = agent.handle(user_input)
            output_fn(f"助手> {reply}")
        except Exception:
            output_fn("助手> 抱歉，AI 服务暂时不可用，请稍后再试。")


def main():
    setup_logging()
    config = load_config()
    hooks = create_logging_hooks()
    agent = WeatherAgent.from_config(config, hooks=hooks)
    run_repl(agent)


if __name__ == "__main__":
    main()
