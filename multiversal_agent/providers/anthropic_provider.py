"""Provedor Anthropic (API de mensagens)."""

from __future__ import annotations

from ..config import env_value
from .base import AIProvider
from .http import post_json

DEFAULT_SYSTEM = "Voce e um assistente tecnico conciso e responde em portugues do Brasil."


class AnthropicProvider(AIProvider):
    name = "anthropic"
    env_vars = ("ANTHROPIC_API_KEY",)
    default_model = "claude-3-5-haiku-latest"

    def is_available(self) -> bool:
        return bool(self.model and env_value("ANTHROPIC_API_KEY"))

    def complete(self, prompt: str, system: str = "") -> str:
        key = env_value("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY nao configurada")
        payload = {
            "model": self.model,
            "max_tokens": 1200,
            "temperature": 0.2,
            "system": system or DEFAULT_SYSTEM,
            "messages": [{"role": "user", "content": prompt}],
        }
        data = post_json(
            "https://api.anthropic.com/v1/messages",
            payload,
            {
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
            },
            self.timeout,
        )
        try:
            return str(data["content"][0]["text"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"resposta Anthropic inesperada: {str(data)[:200]}") from exc
