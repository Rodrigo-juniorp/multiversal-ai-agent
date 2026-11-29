"""Interface comum a todos os provedores de IA."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..config import env_value, has_env


class AIProvider(ABC):
    name: str = "base"
    env_vars: tuple[str, ...] = ()
    default_model: str = ""

    def __init__(self, model: str | None = None, timeout: float = 30.0) -> None:
        self.model = model or self.default_model
        self.timeout = timeout

    @classmethod
    def from_env(cls, timeout: float = 30.0) -> "AIProvider | None":
        if not has_env(*cls.env_vars):
            return None
        return cls(
            model=env_value(f"{cls.name.upper()}_MODEL", default=cls.default_model),
            timeout=timeout,
        )

    @abstractmethod
    def is_available(self) -> bool:
        """Indica se ha chave/servico disponivel sem fazer chamada cara."""

    @abstractmethod
    def complete(self, prompt: str, system: str = "") -> str:
        """Envia o prompt e devolve apenas o texto da resposta."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}(model={self.model!r})"
