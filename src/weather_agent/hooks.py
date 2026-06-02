"""轻量 hook 机制：在 agent 生命周期点触发回调，用于日志 / 监控 / 观测。

只做"观测"：hook 接收事件名与数据，不能改变控制流。hook 抛异常不会影响
主流程（被捕获并记录），保证可观测性代码永远不会拖垮 agent。

上色逻辑见 weather_agent.colors；这里只决定每个事件用哪种颜色。
"""
import logging

from weather_agent import colors

logger = logging.getLogger("weather_agent")

# 支持的生命周期事件
EVENTS = (
    "before_llm_call",
    "after_llm_call",
    "before_tool_call",
    "after_tool_call",
    "on_error",
)


class HookManager:
    """注册回调并在事件点触发。回调签名为 callback(event: str, data: dict)。"""

    def __init__(self):
        self._hooks = {}

    def register(self, event, callback):
        self._hooks.setdefault(event, []).append(callback)
        return callback  # 便于作为装饰器使用

    def emit(self, event, data):
        for callback in self._hooks.get(event, []):
            try:
                callback(event, data)
            except Exception:  # hook 失败绝不影响主流程
                logger.warning("hook 处理 %s 时出错", event, exc_info=True)


def logging_hook(event, data):
    """把每个生命周期事件打印成可读日志——含 LLM 状态与函数调用。

    普通 log 浅绿色，函数调用浅黄色，错误红色。
    """
    if event == "before_llm_call":
        logger.info(colors.colorize("→ 调用 LLM（第 %s 轮，%s 条消息）", "green"),
                    data.get("iteration"), data.get("message_count"))
    elif event == "after_llm_call":
        tool_calls = data.get("tool_calls") or []
        if tool_calls:
            logger.info(colors.colorize("← LLM 请求函数调用: %s", "yellow"),
                        ", ".join(tool_calls))
        else:
            logger.info(colors.colorize("← LLM 返回最终回答", "green"))
    elif event == "before_tool_call":
        logger.info(colors.colorize("  ⚙ 执行函数 %s(%s)", "yellow"),
                    data.get("name"), data.get("arguments"))
    elif event == "after_tool_call":
        logger.info(colors.colorize("  ✓ 函数 %s 返回 %s", "yellow"),
                    data.get("name"), data.get("result"))
    elif event == "on_error":
        logger.error(colors.colorize("✗ 出错: %s", "red"), data.get("error"))


def create_logging_hooks():
    """返回一个已注册 logging_hook（监听全部事件）的 HookManager。"""
    manager = HookManager()
    for event in EVENTS:
        manager.register(event, logging_hook)
    return manager


def setup_logging(level=logging.INFO):
    """配置日志输出（默认 INFO，写到 stderr），并在 Windows 上启用 ANSI 颜色。"""
    colors.enable_windows_ansi()
    logging.basicConfig(level=level, format="%(asctime)s [%(levelname)s] %(message)s")
