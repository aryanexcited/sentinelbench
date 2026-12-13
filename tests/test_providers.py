import pytest
from pydantic import ValidationError

from sentinelbench.providers import Message, ModelAdapter, ModelConfig, MockAdapter, OpenAICompatAdapter, AdapterError


def make_config(**overrides):
    data = {"provider": "mock", "model": "mock-1"}
    data.update(overrides)
    return ModelConfig(**data)


def test_message_rejects_unknown_role():
    with pytest.raises(ValidationError):
        Message(role="robot", content="hi")


def test_config_defaults_to_temperature_zero():
    assert make_config().temperature == 0.0


def test_adapter_base_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ModelAdapter(make_config())


def test_mock_returns_canned_reply_and_records_calls():
    adapter = MockAdapter(make_config(), replies={"Capital of France?": "Paris"})
    messages = [Message(role="user", content="Capital of France?")]
    assert adapter.generate(messages) == "Paris"
    assert len(adapter.calls) == 1


def test_mock_uses_default_for_unknown_question():
    adapter = MockAdapter(make_config(), default="no idea")
    assert adapter.generate([Message(role="user", content="???")]) == "no idea"

def test_openai_adapter_builds_request_and_parses_reply(monkeypatch):
    captured = {}

    def fake_post(url, headers, payload, **kwargs):
        captured.update(url=url, headers=headers, payload=payload)
        return {"choices": [{"message": {"content": "Canberra."}}]}

    monkeypatch.setattr("sentinelbench.providers._post_json", fake_post)
    monkeypatch.setenv("TEST_KEY", "secret")
    config = ModelConfig(
        provider="openai", model="m",
        base_url="https://example.com/v1", api_key_env="TEST_KEY",
    )
    reply = OpenAICompatAdapter(config).generate([Message(role="user", content="Q?")])

    assert reply == "Canberra."
    assert captured["url"] == "https://example.com/v1/chat/completions"
    assert captured["payload"]["model"] == "m"
    assert captured["payload"]["messages"] == [{"role": "user", "content": "Q?"}]
    assert captured["headers"]["Authorization"] == "Bearer secret"


def test_openai_adapter_rejects_malformed_response(monkeypatch):
    monkeypatch.setattr("sentinelbench.providers._post_json", lambda *a, **k: {"oops": 1})
    config = ModelConfig(provider="openai", model="m", base_url="https://example.com/v1")
    with pytest.raises(AdapterError):
        OpenAICompatAdapter(config).generate([Message(role="user", content="Q?")])