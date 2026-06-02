# 天气预报 Agent

命令行天气助手：用自然语言问某城市天气，通过 Azure OpenAI function calling
调用 Open-Meteo（免密钥）返回当前实时天气。

## 配置

1. 复制 `.env.example` 为 `.env`，填入你的 Azure OpenAI API key：

   ```
   AZURE_OPENAI_API_KEY=<你的-key>
   AZURE_OPENAI_ENDPOINT=https://hgzch-mfb0pfgz-eastus2.cognitiveservices.azure.com/
   AZURE_OPENAI_API_VERSION=2024-12-01-preview
   AZURE_OPENAI_DEPLOYMENT=gpt-5-mini
   ```

   `.env` 已被 `.gitignore` 排除，不会进 git。

## 安装

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 运行

```powershell
python -m weather_agent.cli
```

> 注：`python -m weather_agent.cli` 需要包在导入路径上。若直接运行报找不到模块，
> 可设置 `PYTHONPATH=src` 后运行：
> PowerShell：`$env:PYTHONPATH="src"; python -m weather_agent.cli`

## 测试

```powershell
python -m pytest -v
```

## 示例

```
你> 北京今天天气怎么样？
助手> 北京当前晴，气温 28.3°C（体感 30.1°C），湿度 45%，风速 12.5 km/h。
```
