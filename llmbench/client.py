"""Talk to a local model server (LM Studio, Ollama, llama.cpp, any OpenAI-compatible API).

Uses only the standard library. Streams every reply so we can measure
time-to-first-token and generation speed, not just the final text.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

DEFAULT_BASE_URL = "http://localhost:1234/v1"


class ClientError(Exception):
    """The model server could not be reached or sent something unusable."""


@dataclass
class Reply:
    text: str
    reasoning: str = ""  # thinking text, when the server returns it separately
    finish_reason: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    ttft_s: float = 0.0  # seconds until the first token (thinking included)
    total_s: float = 0.0
    error: str = ""

    @property
    def tokens_per_s(self) -> float:
        gen_time = self.total_s - self.ttft_s
        if self.completion_tokens <= 1 or gen_time <= 0:
            return 0.0
        return (self.completion_tokens - 1) / gen_time

    @property
    def truncated(self) -> bool:
        return self.finish_reason == "length"


@dataclass
class ChatClient:
    base_url: str = DEFAULT_BASE_URL
    api_key: str = ""
    timeout: float = 900.0

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def list_models(self) -> list:
        """Model ids the server offers (LM Studio lists downloaded models here)."""
        request = urllib.request.Request(self.base_url.rstrip("/") + "/models", headers=self._headers())
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as exc:
            raise ClientError(f"Could not list models at {self.base_url}: {exc}") from exc
        return [m["id"] for m in payload.get("data", []) if "id" in m]

    def chat(self, model: str, messages: list, max_tokens: int = 4096, temperature: float = 0.0,
             seed: int = 0) -> Reply:
        body = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "seed": seed,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        request = urllib.request.Request(
            self.base_url.rstrip("/") + "/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        start = time.perf_counter()
        first = None
        text, reasoning = [], []
        reply = Reply(text="")
        chunks = 0
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                for raw in response:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        event = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    usage = event.get("usage") or {}
                    if usage:
                        reply.prompt_tokens = usage.get("prompt_tokens", 0) or 0
                        reply.completion_tokens = usage.get("completion_tokens", 0) or 0
                    for choice in event.get("choices") or []:
                        delta = choice.get("delta") or {}
                        piece = delta.get("content") or ""
                        think = delta.get("reasoning_content") or delta.get("reasoning") or ""
                        if (piece or think) and first is None:
                            first = time.perf_counter()
                        if piece or think:
                            chunks += 1
                        text.append(piece)
                        reasoning.append(think)
                        if choice.get("finish_reason"):
                            reply.finish_reason = choice["finish_reason"]
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            reply.error = f"HTTP {exc.code}: {detail}"
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            reply.error = f"{type(exc).__name__}: {exc}"
        end = time.perf_counter()
        reply.text = "".join(text)
        reply.reasoning = "".join(reasoning)
        reply.total_s = end - start
        reply.ttft_s = (first - start) if first else reply.total_s
        if not reply.completion_tokens:
            reply.completion_tokens = chunks  # servers stream about one token per chunk
        return reply


@dataclass
class ScriptedClient:
    """Offline stand-in for tests and the demo. `answer(messages)` returns the reply text."""

    answer: object
    speed: float = 40.0
    calls: list = field(default_factory=list)

    def list_models(self) -> list:
        return ["scripted-model"]

    def chat(self, model: str, messages: list, max_tokens: int = 4096, temperature: float = 0.0,
             seed: int = 0) -> Reply:
        self.calls.append(messages)
        text = self.answer(messages)
        tokens = max(1, len(text) // 4)
        return Reply(text=text, finish_reason="stop", prompt_tokens=50, completion_tokens=tokens,
                     ttft_s=0.2, total_s=0.2 + tokens / self.speed)
