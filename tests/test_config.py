import pytest
from weather_agent import config

ENV = {
    "AZURE_OPENAI_API_KEY": "k",
    "AZURE_OPENAI_ENDPOINT": "https://example.com/",
    "AZURE_OPENAI_API_VERSION": "2024-12-01-preview",
    "AZURE_OPENAI_DEPLOYMENT": "gpt-5-mini",
}


def test_load_config_success(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", lambda *a, **k: None)
    for k, v in ENV.items():
        monkeypatch.setenv(k, v)
    cfg = config.load_config()
    assert cfg.api_key == "k"
    assert cfg.endpoint == "https://example.com/"
    assert cfg.api_version == "2024-12-01-preview"
    assert cfg.deployment == "gpt-5-mini"


def test_load_config_missing_raises(monkeypatch):
    monkeypatch.setattr(config, "load_dotenv", lambda *a, **k: None)
    for k in ENV:
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(SystemExit):
        config.load_config()
