"""Minimal OpenAI-compatible client used by the model benchmark."""

from __future__ import annotations

import json
import os
import threading
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, ClassVar
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .local_env import load_local_model_env
from .models import ModelUsage


class ModelClientError(RuntimeError):
    """Raised when a model request cannot produce a usable response."""


class BudgetExceededError(ModelClientError):
    """Raised before another model call would exceed the configured budget."""


class CostBudget:
    """Thread-safe CNY spending ledger shared by a model suite."""

    def __init__(self, limit_cny: float | None = None):
        if limit_cny is not None and limit_cny <= 0:
            raise ValueError("budget limit must be positive")
        self.limit_cny = limit_cny
        self.spent_cny = 0.0
        self._lock = threading.Lock()

    def check_available(self) -> None:
        with self._lock:
            if (
                self.limit_cny is not None
                and self.spent_cny >= self.limit_cny
            ):
                raise BudgetExceededError(
                    f"model budget exhausted: spent CNY {self.spent_cny:.4f} "
                    f"of CNY {self.limit_cny:.2f}"
                )

    def add(self, cost_cny: float | None) -> float:
        if cost_cny is None:
            return self.spent_cny
        with self._lock:
            self.spent_cny += float(cost_cny)
            return self.spent_cny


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


def _normalize_responses_url(base_url: str) -> str:
    value = base_url.rstrip("/")
    if value.endswith("/responses"):
        return value
    if value.endswith("/chat/completions"):
        return value.removesuffix("/chat/completions") + "/responses"
    return f"{value}/responses"


def _extract_content(payload: Mapping[str, Any]) -> str:
    choices = payload.get("choices") or []
    if choices:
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

    parts = []
    for item in payload.get("output") or []:
        if not isinstance(item, Mapping):
            continue
        for content in item.get("content") or []:
            if (
                isinstance(content, Mapping)
                and content.get("type") in {"text", "output_text"}
                and content.get("text")
            ):
                parts.append(str(content["text"]))
    if parts:
        return "".join(parts)
    if isinstance(payload.get("output_text"), str) and payload["output_text"].strip():
        return str(payload["output_text"])
    raise ModelClientError("response choice has no text content")


def _extract_usage(payload: Mapping[str, Any]) -> ModelUsage:
    usage = payload.get("usage") or {}
    prompt_details = (
        usage.get("prompt_tokens_details")
        or usage.get("input_tokens_details")
        or {}
    )
    completion_details = (
        usage.get("completion_tokens_details")
        or usage.get("output_tokens_details")
        or {}
    )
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
        extra_body: Mapping[str, Any] | None = None,
        send_seed: bool = True,
        wire_api: str = "chat_completions",
        budget: CostBudget | None = None,
        sleep=time.sleep,
    ):
        load_local_model_env()
        self.model = model
        self.base_url = (
            base_url
            or os.getenv("MOLHANDS_MODEL_BASE_URL")
            or os.getenv("PARATERA_BASE_URL")
            or os.getenv("OPENAI_BASE_URL")
        )
        if not self.base_url:
            raise ModelClientError(
                "missing model endpoint; set MOLHANDS_MODEL_BASE_URL or "
                "OPENAI_BASE_URL"
            )
        if wire_api not in {"chat_completions", "responses"}:
            raise ModelClientError(
                "wire_api must be either 'chat_completions' or 'responses'"
            )
        self.wire_api = wire_api
        self.chat_url = (
            _normalize_responses_url(self.base_url)
            if wire_api == "responses"
            else _normalize_chat_url(self.base_url)
        )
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
        if (
            budget is not None
            and budget.limit_cny is not None
            and (
                input_cost_per_million is None
                or output_cost_per_million is None
            )
        ):
            raise ModelClientError(
                "a model budget requires known input and output token prices"
            )
        self.budget = budget
        self.extra_body = dict(extra_body or {})
        self.send_seed = send_seed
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
        if self.budget is not None:
            self.budget.check_available()
        if self.wire_api == "responses":
            body: dict[str, Any] = {
                "model": self.model,
                "input": [dict(message) for message in messages],
                "max_output_tokens": max_tokens,
                "temperature": temperature,
                "stream": False,
            }
            if response_format is not None:
                body["text"] = {"format": dict(response_format)}
        else:
            body = {
                "model": self.model,
                "messages": [dict(message) for message in messages],
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False,
            }
            if response_format is not None:
                body["response_format"] = dict(response_format)
        body.update(self.extra_body)
        if seed is not None and self.send_seed:
            body["seed"] = seed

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
                    choices[0].get("finish_reason")
                    if choices
                    else payload.get("status")
                    or (payload.get("incomplete_details") or {}).get("reason")
                )
                completion = ModelCompletion(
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
                if self.budget is not None:
                    self.budget.add(completion.estimated_cost)
                return completion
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
