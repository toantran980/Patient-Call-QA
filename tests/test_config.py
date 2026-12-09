import pytest

from caller.config import load_settings


def _set_required_env(monkeypatch):
    values = {
        "LIVEKIT_URL": "wss://example.livekit.cloud",
        "LIVEKIT_API_KEY": "test-key",
        "LIVEKIT_API_SECRET": "test-secret",
        "SIP_OUTBOUND_TRUNK_ID": "test-trunk",
        "CALLER_NUMBER": "+15551234567",
        "DEEPGRAM_API_KEY": "test-deepgram-key",
        "CARTESIA_API_KEY": "test-cartesia-key",
        "OPENAI_API_KEY": "test-openai-key",
    }
    for name, value in values.items():
        monkeypatch.setenv(name, value)


def test_load_settings_uses_pipeline_provider_config(monkeypatch):
    _set_required_env(monkeypatch)
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4.1-mini")

    settings = load_settings()

    assert settings.openai_api_key == "test-openai-key"
    assert settings.openai_model == "gpt-4.1-mini"
    assert settings.max_call_seconds == 180


@pytest.mark.parametrize("value", ["0", "-1"])
def test_load_settings_rejects_nonpositive_call_duration(monkeypatch, value):
    _set_required_env(monkeypatch)
    monkeypatch.setenv("MAX_CALL_SECONDS", value)

    with pytest.raises(RuntimeError, match="greater than zero"):
        load_settings()


def test_load_settings_rejects_noninteger_call_duration(monkeypatch):
    _set_required_env(monkeypatch)
    monkeypatch.setenv("MAX_CALL_SECONDS", "unlimited")

    with pytest.raises(RuntimeError, match="must be an integer"):
        load_settings()
