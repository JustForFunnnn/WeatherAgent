import os
from dataclasses import dataclass

from dotenv import load_dotenv

REQUIRED_VARS = [
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_VERSION",
    "AZURE_OPENAI_DEPLOYMENT",
]


@dataclass(frozen=True)
class AzureConfig:
    api_key: str
    endpoint: str
    api_version: str
    deployment: str


def load_config() -> AzureConfig:
    """从环境变量（含 .env）加载 Azure 配置。缺失必需变量时退出。"""
    load_dotenv()  # 无 .env 时是 no-op；不覆盖已存在的环境变量
    missing = [v for v in REQUIRED_VARS if not os.environ.get(v)]
    if missing:
        raise SystemExit(
            "缺少必需的环境变量: " + ", ".join(missing) +
            "\n请参考 .env.example 配置 .env 文件。"
        )
    return AzureConfig(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_version=os.environ["AZURE_OPENAI_API_VERSION"],
        deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
    )
