import json
import os
import time
import urllib.error
import urllib.request

from abc import ABC, abstractmethod
from typing import Literal

from pydantic import BaseModel


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ModelConfig(BaseModel):
    provider: str
    model: str
    temperature: float = 0.0
    max_tokens: int = 256
    system_prompt: str | None = "Answer the question concisely, in one or two sentences."
    base_url: str | None = None
    api_key_env: str | None = None  # NAME of the env variable, never the key itself


class ModelAdapter(ABC):
    def __init__(self, config: ModelConfig):
        self.config = config

    @abstractmethod
    def generate(self, messages: list[Message]) -> str:
        """Return the assistant's reply to the whole conversation so far."""


class MockAdapter(ModelAdapter):
    """Canned replies, so tests never call a real API."""

    def __init__(self, config, replies=None, default="I don't know."):
        super().__init__(config)
        self.replies = replies or {}
        self.default = default
        self.calls = []

    def generate(self, messages):
        self.calls.append(messages)
        return self.replies.get(messages[-1].content, self.default)


class AdapterError(RuntimeError):
    """A model call failed in a way we could not recover from."""


def _post_json(url, headers, payload, retries=4, timeout=60):
    body = json.dumps(payload).encode("utf-8")
    delay = 1.0
    last_error = None
    for attempt in range(retries):
        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            last_error = AdapterError(f"HTTP {exc.code}: {detail}")
            if exc.code not in (408, 429, 500, 502, 503, 504):
                raise last_error from exc  # not worth retrying
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = AdapterError(f"network error: {exc}")
        if attempt < retries - 1:
            time.sleep(delay)
            delay *= 2  # wait 1s, 2s, 4s between retries
    raise last_error


class OpenAICompatAdapter(ModelAdapter):
    """Works with Groq, OpenAI, and local servers (Ollama, vLLM) that use the OpenAI chat format."""

    def __init__(self, config):
        super().__init__(config)
        if not config.base_url:
            raise AdapterError("base_url is required")
        self.api_key = os.environ.get(config.api_key_env or "", "")

    def generate(self, messages):
        c = self.config
        payload = {
            "model": c.model,
            "messages": [m.model_dump() for m in messages],
            "temperature": c.temperature,
            "max_tokens": c.max_tokens,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "sentinelbench/0.1",
        }
        url = c.base_url.rstrip("/") + "/chat/completions"
        data = _post_json(url, headers, payload)
        try:
            return data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as exc:
            raise AdapterError(f"unexpected response shape: {str(data)[:200]}") from exc