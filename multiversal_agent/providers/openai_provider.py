"""Provedor OpenAI (API de chat completions)."""

from __future__ import annotations

from ..config import env_value
from .base import AIProvider
from .http import post_json

DEFAULT_SYSTEM = "Voce e um assistente tecnico conciso e responde em portugues do Brasil."


class OpenAIProvider(AIProvider):
    name = "openai"
    env_vars = ("OPENAI_API_KEY",)
    default_model = "gpt-4o-mini"

    def is_available(self) -> bool:
        return bool(self.model and env_value("OPENAI_API_KEY"))

    def complete(self, prompt: str, system: str = "") -> str:
        key = env_value("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY nao configurada")
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system or DEFAULT_SYSTEM},
                {"role": "user", "content": prompt},
            ],
        }
        data = post_json(
            "https://api.openai.com/v1/chat/completions",
            payload,
            {"Authorization": f"Bearer {key}"},
            self.timeout,
        )
        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"resposta OpenAI inesperada: {str(data)[:200]}") from exc
