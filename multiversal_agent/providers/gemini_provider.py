"""Provedor Google Gemini (API generateContent)."""

from __future__ import annotations

from ..config import env_value
from .base import AIProvider
from .http import post_json

DEFAULT_SYSTEM = "Voce e um assistente tecnico conciso e responde em portugues do Brasil."


class GeminiProvider(AIProvider):
    name = "gemini"
    env_vars = ("GEMINI_API_KEY", "GOOGLE_API_KEY")
    default_model = "gemini-2.5-flash"

    def is_available(self) -> bool:
        return bool(self.model and env_value("GEMINI_API_KEY", "GOOGLE_API_KEY"))

    def complete(self, prompt: str, system: str = "") -> str:
        key = env_value("GEMINI_API_KEY", "GOOGLE_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_API_KEY / GOOGLE_API_KEY nao configurada")
        payload: dict = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2},
        }
        if system:
            payload["systemInstruction"] = {"parts": [{"text": system or DEFAULT_SYSTEM}]}

        # A chave vai no cabecalho, nunca na URL (evita vazamento em logs).
        data = post_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
            payload,
            {"x-goog-api-key": key},
            self.timeout,
        )
        try:
            return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"resposta Gemini inesperada: {str(data)[:200]}") from exc
