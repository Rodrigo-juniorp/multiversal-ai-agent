"""Selecao e status dos provedores disponiveis."""

from __future__ import annotations

import os

from ..config import status
from .anthropic_provider import AnthropicProvider
from .base import AIProvider
from .gemini_provider import GeminiProvider
from .groq_provider import GroqProvider
from .ollama_provider import OllamaProvider
from .openai_provider import OpenAIProvider

# Ordem de preferencia: opcoes com camada gratuita vem primeiro.
PROVIDER_CLASSES = (
    GroqProvider,
    GeminiProvider,
    OpenAIProvider,
    AnthropicProvider,
    OllamaProvider,
)
_BY_NAME = {cls.name: cls for cls in PROVIDER_CLASSES}


def build_provider(
    name: str | None = None, enabled: bool = True, timeout: float = 30.0
) -> AIProvider | None:
    """Escolhe um provedor explicito ou o primeiro disponivel na ordem."""
    if not enabled:
        return None

    if name:
        key = name.strip().lower()
        cls = _BY_NAME.get(key)
        if cls is None:
            raise ValueError(
                f"Provedor desconhecido: {name!r}. "
                f"Disponiveis: {', '.join(_BY_NAME)}"
            )
        provider = cls.from_env(timeout=timeout)
        if provider is None or not provider.is_available():
            print(f"[aviso] provedor {key!r} indisponivel; usando apenas deteccao local.")
            return None
        return provider

    for cls in PROVIDER_CLASSES:
        provider = cls.from_env(timeout=timeout)
        if provider is not None and provider.is_available():
            return provider
    return None


def provider_table() -> list[tuple[str, str, str]]:
    """Linhas (nome, variaveis, situacao) para o comando --list-providers."""
    rows: list[tuple[str, str, str]] = []
    for cls in PROVIDER_CLASSES:
        env_names = ", ".join(cls.env_vars) or "(nenhuma)"
        if cls.name == "ollama":
            configured = True
            env_names = "OLLAMA_HOST / OLLAMA_MODEL (opcionais)"
        else:
            configured = any(
                bool(os.environ.get(name, "").strip()) for name in cls.env_vars
            )
        rows.append((cls.name, env_names, status(configured)))
    return rows
