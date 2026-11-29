"""Provedores de IA plugaveis (Groq, Gemini, OpenAI, Anthropic, Ollama)."""

from .base import AIProvider
from .registry import build_provider, provider_table

__all__ = ["AIProvider", "build_provider", "provider_table"]
