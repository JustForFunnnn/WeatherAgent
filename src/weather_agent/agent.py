import json

from openai import AzureOpenAI

from weather_agent import tools
from weather_agent.config import AzureConfig

SYSTEM_PROMPT = (
    "你是一个天气助手。当用户询问某个城市的天气时，调用 get_weather 工具获取"
    "当前天气，并用简洁友好的中文回答。如果工具返回 error，请根据错误类型礼貌"
    "地告知用户（例如城市未找到、服务暂时不可用）。"
)

MAX_TOOL_ITERATIONS = 5


class WeatherAgent:
    def __init__(self, client, deployment: str):
        self.client = client
        self.deployment = deployment
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    @classmethod
    def from_config(cls, config: AzureConfig) -> "WeatherAgent":
        client = AzureOpenAI(
            api_version=config.api_version,
            azure_endpoint=config.endpoint,
            api_key=config.api_key,
        )
        return cls(client, config.deployment)

    def handle(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})
        for _ in range(MAX_TOOL_ITERATIONS):
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=self.messages,
                tools=tools.TOOLS,
            )
            msg = response.choices[0].message
            self.messages.append(self._assistant_message(msg))
            if not msg.tool_calls:
                return msg.content or ""
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments or "{}")
                result = tools.dispatch(tc.function.name, args)
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result, ensure_ascii=False),
                })
        return "抱歉，处理你的请求时出现了问题（工具调用次数过多）。"

    @staticmethod
    def _assistant_message(msg) -> dict:
        out = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            out["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in msg.tool_calls
            ]
        return out
