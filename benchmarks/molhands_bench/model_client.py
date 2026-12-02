"""Minimal OpenAI-compatible client used by the model benchmark."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .models import ModelUsage


class ModelClientError(RuntimeError):
    """Raised when a model request cannot produce a usable response."""


@dataclass(frozen=True)
class ModelCompletion:
    response_id: str | None
    content: str
    usage: ModelUsage
    latency_seconds: float
    finish_reason: str | None
    estimated_cost: float | None
    attempts: int
    raw_response: Mapping[str, Any] = field(default_factory=dict, repr=False)


def _normalize_chat_url(base_url: str) -> str:
    value = base_url.rstrip("/")
    if value.endswith("/chat/completions"):
        return value
    return f"{value}/chat/completions"


def _extract_content(payload: Mapping[str, Any]) -> str:
    choices = payload.get("choices") or []
    if not choices:
        raise ModelClientError("response contains no choices")
    message = choices[0].get("message") or {}
    content = message.get("content")
    if isinstance(content, str) and content.strip():
        return content
    if isinstance(content, list):
        parts = [
            str(part.get("text", ""))
            for part in content
            if isinstance(part, Mapping)
            and part.get("type") in {"text", "output_text"}
        ]
        if parts:
            return "".join(parts)
    reasoning = message.get("reasoning_content")
    if isinstance(reasoning, str) and reasoning.strip():
        return reasoning
    raise ModelClientError("response choice has no text content")


def _extract_usage(payload: Mapping[str, Any]) -> ModelUsage:
    usage = payload.get("usage") or {}
    prompt_details = usage.get("prompt_tokens_details") or {}
    completion_details = usage.get("completion_tokens_details") or {}
    return ModelUsage(
        input_tokens=int(
            usage.get("prompt_tokens", usage.get("input_tokens", 0)) or 0
        ),
        output_tokens=int(
            usage.get("completion_tokens", usage.get("output_tokens", 0)) or 0
        ),
        cached_tokens=int(
            prompt_details.get("cached_tokens", usage.get("cached_tokens", 0))
            or 0
        ),
        reasoning_tokens=int(
            completion_details.get(
                "reasoning_tokens",
                usage.get("reasoning_tokens", 0),
            )
            or 0
        ),
    )


class OpenAICompatibleModelClient:
    """Call an OpenAI-compatible chat-completions endpoint.

    Credentials are read only from process environment variables. The client
    deliberately does not load project files or persist authorization headers.
    """

    retry_statuses: ClassVar[set[int]] = {408, 409, 429, 500, 502, 503, 504}

    def __init__(
        self,
        *,
        model: str,
        base_url: str | None = None,
        api_key_env: str = "MOLHANDS_MODEL_API_KEY",
        fallback_api_key_envs: Sequence[str] = ("OPENAI_API_KEY", "CODEX_API_KEY"),
        timeout_seconds: float = 120.0,
        max_attempts: int = 3,
        input_cost_per_million: float | None = None,
        output_cost_per_million: float | None = None,
        sleep=time.sleep,
    ):
        self.model = model
        self.base_url = (
            base_url
            or os.getenv("MOLHANDS_MODEL_BASE_URL")
            or os.getenv("OPENAI_BASE_URL")
        )
        if not self.base_url:
            raise ModelClientError(
                "missing model endpoint; set MOLHANDS_MODEL_BASE_URL or "
                "OPENAI_BASE_URL"
            )
        self.chat_url = _normalize_chat_url(self.base_url)
        self.api_key_env = api_key_env
        self.api_key = os.getenv(api_key_env)
        if not self.api_key:
            for fallback in fallback_api_key_envs:
                value = os.getenv(fallback)
                if value:
                    self.api_key = value
                    self.api_key_env = fallback
                    break
        if not self.api_key:
            names = ", ".join((api_key_env, *fallback_api_key_envs))
            raise ModelClientError(
                f"missing model API key; set one of these environment variables: {names}"
            )
        self.timeout_seconds = float(timeout_seconds)
        self.max_attempts = max(1, int(max_attempts))
        self.input_cost_per_million = input_cost_per_million
        self.output_cost_per_million = output_cost_per_million
        self.sleep = sleep

    def complete(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        max_tokens: int = 1200,
        temperature: float = 0.0,
        seed: int | None = None,
        response_format: Mapping[str, Any] | None = None,
    ) -> ModelCompletion:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [dict(message) for message in messages],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
        }
        if seed is not None:
            body["seed"] = seed
        if response_format is not None:
            body["response_format"] = dict(response_format)

        encoded = json.dumps(body, ensure_ascii=False).encode("utf-8")
        last_error: Exception | None = None
        started = time.perf_counter()
        for attempt in range(1, self.max_attempts + 1):
            request = Request(
                self.chat_url,
                data=encoded,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "molhands-benchmark/0.1",
                },
                method="POST",
            )
            try:
                with urlopen(request, timeout=self.timeout_seconds) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                usage = _extract_usage(payload)
                latency = time.perf_counter() - started
                choices = payload.get("choices") or []
                finish_reason = (
                    choices[0].get("finish_reason") if choices else None
                )
                return ModelCompletion(
                    response_id=(
                        str(payload["id"]) if payload.get("id") is not None else None
                    ),
                    content=_extract_content(payload),
                    usage=usage,
                    latency_seconds=latency,
                    finish_reason=(
                        str(finish_reason) if finish_reason is not None else None
                    ),
                    estimated_cost=self._estimate_cost(usage),
                    attempts=attempt,
                    raw_response=payload,
                )
            except HTTPError as exc:
                last_error = exc
                retryable = exc.code in self.retry_statuses
                if not retryable or attempt == self.max_attempts:
                    detail = exc.read().decode("utf-8", errors="replace")
                    raise ModelClientError(
                        f"model request failed with HTTP {exc.code}: {detail[:800]}"
                    ) from exc
            except (URLError, TimeoutError) as exc:
                last_error = exc
                if attempt == self.max_attempts:
                    break
            if attempt < self.max_attempts:
                self.sleep(min(8.0, 0.5 * (2 ** (attempt - 1))))

        raise ModelClientError("model request failed after retries") from last_error

    def _estimate_cost(self, usage: ModelUsage) -> float | None:
        if (
            self.input_cost_per_million is None
            or self.output_cost_per_million is None
        ):
            return None
        return (
            usage.input_tokens * self.input_cost_per_million
            + usage.output_tokens * self.output_cost_per_million
        ) / 1_000_000
