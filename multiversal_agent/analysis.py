"""Complemento opcional: um provedor de IA interpreta os sinais detectados."""

from __future__ import annotations

import json

from .detector import DetectionResult
from .providers.base import AIProvider

SYSTEM = "Voce analisa repositorios GitHub e responde em portugues do Brasil, de forma curta e objetiva."


def build_prompt(result: DetectionResult, truncated: bool) -> str:
    lines = [
        f"Repositorio: {result.owner}/{result.repo}",
        f"Score heurístico: {result.score} (limiar: {result.threshold})",
        f"Arvore completa do GitHub: {'nao' if truncated else 'sim'}",
        "Sinais encontrados:",
    ]
    if result.signals:
        for signal in result.signals[:25]:
            lines.append(f"- {signal.label} em {signal.path or '(caminho)'}")
    else:
        lines.append("- nenhum sinal de agente")
    lines.append(
        "Responda APENAS com JSON valido, sem markdown, com as chaves: "
        "verdict (sim/nao/talvez), reason (uma frase curta), risk (baixo/medio/alto)."
    )
    return "\n".join(lines)


def analyze(
    provider: AIProvider, result: DetectionResult, truncated: bool = False
) -> dict[str, str]:
    """Chama o provedor e devolve verdict/reason/risk mesmo se ele falhar."""
    fallback = {
        "verdict": "indisponivel",
        "reason": "a analise por IA nao pôde ser concluida",
        "risk": "desconhecido",
    }
    try:
        raw = provider.complete(build_prompt(result, truncated), system=SYSTEM)
    except Exception as exc:
        fallback["reason"] = f"falha ao consultar {provider.name}: {exc}"
        return fallback

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```", 2)[1]
        if cleaned.lstrip().startswith(("json", "JSON")):
            cleaned = cleaned.lstrip()[4:]
        cleaned = cleaned.strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return {"verdict": "ver texto", "reason": cleaned[:400], "risk": "desconhecido"}

    if not isinstance(data, dict):
        return fallback
    return {
        "verdict": str(data.get("verdict", fallback["verdict"])),
        "reason": str(data.get("reason", fallback["reason"])),
        "risk": str(data.get("risk", fallback["risk"])),
    }
