"""Unified Multi-LLM Provider Router (Claude, OpenAI, Gemini, Ollama, Offline)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

import httpx
from dotenv import load_dotenv

ProviderName = Literal["claude", "openai", "gemini", "ollama", "offline"]


@dataclass
class LLMResponse:
    provider: str
    model: str
    text: str


class LLMRouter:
    """Routes prompts to Anthropic, OpenAI, Google Gemini, Ollama, or offline mode."""

    def __init__(self, provider: ProviderName = "offline", model: str | None = None, timeout: float = 60.0):
        load_dotenv()
        self.provider = provider
        self.timeout = timeout
        self.model = model or self._default_model(provider)

    @staticmethod
    def _default_model(provider: ProviderName) -> str:
        defaults = {
            "claude": os.getenv("TASKFACTORY_CLAUDE_MODEL", "claude-3-7-sonnet-latest"),
            "openai": os.getenv("TASKFACTORY_OPENAI_MODEL", "gpt-4o-mini"),
            "gemini": os.getenv("TASKFACTORY_GEMINI_MODEL", "gemini-2.5-flash"),
            "ollama": os.getenv("TASKFACTORY_OLLAMA_MODEL", "qwen2.5-coder:7b"),
            "offline": "deterministic-ast-synthesizer-v1",
        }
        return defaults[provider]

    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        if self.provider == "offline":
            return LLMResponse(provider="offline", model=self.model, text="")
        if self.provider == "claude":
            return self._call_claude(system_prompt, user_prompt)
        if self.provider == "openai":
            return self._call_openai(system_prompt, user_prompt)
        if self.provider == "gemini":
            return self._call_gemini(system_prompt, user_prompt)
        if self.provider == "ollama":
            return self._call_ollama(system_prompt, user_prompt)
        raise ValueError(f"Unsupported provider: {self.provider}")

    def _call_claude(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set in environment or .env")
        resp = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 4096,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return LLMResponse("claude", self.model, data["content"][0]["text"])

    def _call_openai(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set in environment or .env")
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.2,
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return LLMResponse("openai", self.model, data["choices"][0]["message"]["content"])

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set in environment or .env")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={api_key}"
        resp = httpx.post(
            url,
            json={
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": user_prompt}]}],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return LLMResponse("gemini", self.model, text)

    def _call_ollama(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        resp = httpx.post(
            f"{base_url}/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        return LLMResponse("ollama", self.model, data["message"]["content"])
