"""Carregamento de variaveis de ambiente e utilitarios de configuracao."""

from __future__ import annotations

import os
from pathlib import Path

DOTENV_CANDIDATES = (
    Path.cwd() / ".env",
    Path(__file__).resolve().parent.parent / ".env",
    Path.home() / ".env",
)


def load_dotenv(path: str | Path | None = None) -> Path | None:
    """Carrega KEY=VALUE de um arquivo .env sem sobrescrever o ambiente real."""
    candidates = [Path(path)] if path else list(DOTENV_CANDIDATES)
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            text = candidate.read_text(encoding="utf-8")
        except OSError:
            continue
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if key and key not in os.environ:
                os.environ[key] = value
        return candidate
    return None


def has_env(*names: str) -> bool:
    return any(bool(os.environ.get(name, "").strip()) for name in names)


def env_value(*names: str, default: str = "") -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return default


def status(configured: bool) -> str:
    return "configurada" if configured else "ausente"
