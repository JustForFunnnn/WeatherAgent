"""终端 ANSI 颜色工具：仅在输出到真实终端时上色。

与日志/hook 逻辑解耦——hooks 只决定"哪种事件用哪种颜色"，上色机制（TTY 检测、
ANSI 包裹、Windows 控制台启用）都集中在这里。
"""
import sys

RESET = "\033[0m"
COLORS = {
    "green": "\033[92m",   # 浅绿色
    "yellow": "\033[93m",  # 浅黄色
    "blue": "\033[94m",    # 浅蓝色
    "red": "\033[91m",     # 红色
}


def supports_color():
    """仅在输出到真实终端时上色，避免管道/文件里出现 ANSI 乱码。"""
    return sys.stderr.isatty()


def colorize(text, color):
    """用指定颜色包裹文本；终端不支持上色时原样返回。"""
    if not supports_color():
        return text
    return f"{COLORS[color]}{text}{RESET}"


def start(color):
    """返回颜色起始码（不带 reset），用于需要"持续上色"的场景（如输入提示符）。

    终端不支持上色时返回空串。用完后需自行写入 RESET 关闭。
    """
    return COLORS[color] if supports_color() else ""


def enable_windows_ansi():
    """在 Windows 旧版控制台里启用 ANSI 转义（Windows Terminal 默认已支持）。"""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-12)  # STD_ERROR_HANDLE
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VT_PROCESSING
    except Exception:
        pass
