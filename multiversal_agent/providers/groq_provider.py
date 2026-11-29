"""Provedor Groq (endpoint compativel com OpenAI)."""

from __future__ import annotations

from ..config import env_value
from .base import AIProvider
from .http import post_json

DEFAULT_SYSTEM = "Voce e um assistente tecnico conciso e responde em portugues do Brasil."


class GroqProvider(AIProvider):
    name = "groq"
    env_vars = ("GROQ_API_KEY",)
    default_model = "llama-3.1-8b-instant"

    def is_available(self) -> bool:
        return bool(self.model and env_value("GROQ_API_KEY"))

    def complete(self, prompt: str, system: str = "") -> str:
        key = env_value("GROQ_API_KEY")
        if not key:
            raise RuntimeError("GROQ_API_KEY nao configurada")
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system or DEFAULT_SYSTEM},
                {"role": "user", "content": prompt},
            ],
        }
        data = post_json(
            "https://api.groq.com/openai/v1/chat/completions",
            payload,
            {"Authorization": f"Bearer {key}"},
            self.timeout,
        )
        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"resposta Groq inesperada: {str(data)[:200]}") from exc
