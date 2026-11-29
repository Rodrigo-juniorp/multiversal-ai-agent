"""Provedor local Ollama (sem chave de API, sem dados enviados para fora)."""

from __future__ import annotations

from ..config import env_value
from .base import AIProvider
from .http import get_json, post_json

DEFAULT_SYSTEM = "Voce e um assistente tecnico conciso e responde em portugues do Brasil."


class OllamaProvider(AIProvider):
    name = "ollama"
    env_vars = ("OLLAMA_MODEL",)
    default_model = "llama3.2"

    @classmethod
    def from_env(cls, timeout: float = 30.0) -> "OllamaProvider":
        # Ollama nao exige variavel de ambiente: se o servico local estiver
        # ativo, ele e uma opcao valida mesmo sem OLLAMA_MODEL definido.
        return cls(model=env_value("OLLAMA_MODEL", default=cls.default_model), timeout=timeout)

    @property
    def host(self) -> str:
        return env_value("OLLAMA_HOST", default="http://127.0.0.1:11434").rstrip("/")

    def is_available(self) -> bool:
        try:
            get_json(f"{self.host}/api/tags", {}, timeout=2.0)
            return True
        except Exception:
            return False

    def complete(self, prompt: str, system: str = "") -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "prompt": f"{system or DEFAULT_SYSTEM}\n\n{prompt}".strip(),
            "options": {"temperature": 0.2},
        }
        data = post_json(f"{self.host}/api/generate", payload, {}, self.timeout)
        try:
            return str(data["response"]).strip()
        except (KeyError, TypeError) as exc:
            raise RuntimeError(f"resposta Ollama inesperada: {str(data)[:200]}") from exc
