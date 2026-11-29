"""Deteccao heuristico de agentes de IA em repositorios GitHub.

Funciona sem rede e sem chaves de API: a analise por IA e opcional e apenas
complementa o relatorio gerado aqui.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

FILENAME_RULES: tuple[tuple[str, int, str], ...] = (
    (r"(^|/)AGENTS\.md$", 5, "instrucoes AGENTS.md"),
    (r"(^|/)\.cursorrules$", 5, "regras Cursor"),
    (r"(^|/)\.github/copilot-instructions\.md$", 5, "instrucoes Copilot"),
    (r"(^|/)\.windsurfrules$", 4, "regras Windsurf"),
    (r"(^|/)\.cursor/rules/", 4, "regras Cursor"),
    (r"(^|/)CLAUDE\.md$", 4, "instrucoes Claude"),
    (r"(^|/)(agents?|\.agent)(/|$)", 4, "pasta de agentes"),
    (r"(^|/)[^/]*agent[^/]*\.(py|ts|js|mjs|rs|go)$", 4, "codigo de agente"),
    (
        r"(^|/)(langchain|llama_?index|autogen|crewai|langgraph|openai|anthropic|groq)[^/]*\.(py|ts|js)$",
        3,
        "codigo de framework de IA",
    ),
    (r"(^|/)\.env(\.example|\.sample)?$", 1, "exemplo de chaves de API"),
)

CONTENT_RULES: tuple[tuple[str, int, str], ...] = (
    (r"\bfrom\s+openai\s+import|\bimport\s+openai|\bOpenAI\s*\(", 3, "SDK OpenAI"),
    (r"\bfrom\s+anthropic\s+import|\bimport\s+anthropic|\bAnthropic\s*\(", 3, "SDK Anthropic"),
    (r"google\.generativeai|from\s+google\s+import\s+genai|\bgenai\.Client\b", 3, "SDK Gemini"),
    (r"\bfrom\s+groq\s+import|\bimport\s+groq|\bGroq\s*\(", 3, "SDK Groq"),
    (r"\bAgent\s*\(|AgentExecutor|create_react_agent|Assistant\s*\(", 3, "construtor de agente"),
    (r"\btool_calls\b|\bfunction_call\b|@tool\b|\bTool\s*\(", 2, "chamada de ferramentas"),
    (r"system_prompt|system_message|SYSTEM_PROMPT", 2, "prompt de sistema"),
    (r"\b(MULTIVERSAL_PROVIDER|AIProvider|multiversal_agent)\b", 4, "agente multiversal"),
    (r"\b(langgraph|autogen|crewai|llama_index|reAct|ReAct)\b", 2, "framework de agente"),
)

COMPILED_FILENAMES = [(re.compile(p, re.I), w, label) for p, w, label in FILENAME_RULES]
COMPILED_CONTENT = [(re.compile(p, re.I), w, label) for p, w, label in CONTENT_RULES]

# Markdown fica fora da varredura de conteudo: um README que menciona "OpenAI"
# nao deve transformar um projeto comum em "agente detectado".
CODE_EXTENSIONS = {".py", ".ts", ".js", ".mjs", ".jsx", ".tsx", ".go", ".rs", ".java", ".json", ".toml", ".yaml", ".yml"}
MAX_SCAN_FILES = 12
MAX_FILE_BYTES = 200_000
MAX_SAMPLE_CHARS = 80_000
DEFAULT_THRESHOLD = 6


@dataclass(frozen=True)
class Signal:
    kind: str
    label: str
    pattern: str
    weight: int
    path: str = ""


@dataclass
class DetectionResult:
    owner: str
    repo: str
    score: int = 0
    threshold: int = DEFAULT_THRESHOLD
    is_agent: bool = False
    check_incomplete: bool = False
    signals: list[Signal] = field(default_factory=list)
    scanned_files: list[str] = field(default_factory=list)
    candidate_files: list[str] = field(default_factory=list)

    @property
    def needs_confirmation(self) -> bool:
        return self.is_agent or self.check_incomplete


def score_paths(paths: Iterable[str]) -> tuple[int, list[Signal]]:
    """Pontua apenas os caminhos dos arquivos (sem ler conteudo)."""
    score = 0
    signals: list[Signal] = []
    for path in paths:
        for regex, weight, label in COMPILED_FILENAMES:
            if regex.search(path):
                score += weight
                signals.append(Signal("arquivo", label, regex.pattern, weight, path))
    return score, signals


def _extension(path: str) -> str:
    return "." + path.rsplit(".", 1)[-1].lower() if "." in path.rsplit("/", 1)[-1] else ""


def select_files(tree: list[dict], limit: int = MAX_SCAN_FILES) -> list[dict]:
    """Escolhe os arquivos de codigo mais promissores para ler o conteudo.

    Markdown fica de fora de proposito: um README que cita "OpenAI" ou "Agent"
    nao pode fazer um projeto comum ser classificado como agente.
    """
    files = [
        item
        for item in tree
        if item.get("type") == "blob"
        and 0 <= int(item.get("size") or 0) <= MAX_FILE_BYTES
        and _extension(item.get("path", "")) in CODE_EXTENSIONS
    ]

    def priority(item: dict) -> tuple[int, int, str]:
        path = item.get("path", "")
        bonus = sum(weight for regex, weight, _ in COMPILED_FILENAMES if regex.search(path))
        return (-bonus, len(path), path)

    files.sort(key=priority)
    return files[: max(0, limit)]


def scan_content(
    files: list[dict], fetcher: Callable[[str], str]
) -> tuple[int, list[Signal], list[str]]:
    """Le uma amostra limitada de cada arquivo e procura padroes de agente."""
    score = 0
    signals: list[Signal] = []
    scanned: list[str] = []
    for item in files:
        path = item.get("path", "")
        try:
            text = fetcher(path) or ""
        except Exception:
            continue
        if not text:
            continue
        scanned.append(path)
        sample = text[:MAX_SAMPLE_CHARS]
        for regex, weight, label in COMPILED_CONTENT:
            match = regex.search(sample)
            if match:
                score += weight
                signals.append(Signal("conteudo", label, match.group(0)[:80], weight, path))
    return score, signals, scanned


def detect(
    owner: str,
    repo: str,
    tree: list[dict],
    fetcher: Callable[[str], str],
    threshold: int = DEFAULT_THRESHOLD,
    max_files: int = MAX_SCAN_FILES,
) -> DetectionResult:
    """Combina sinais de nome de arquivo e de conteudo em um veredito."""
    all_paths = [item.get("path", "") for item in tree if item.get("type") == "blob"]
    score, signals = score_paths(all_paths)

    selected = select_files(tree, max_files)
    content_score, content_signals, scanned = scan_content(selected, fetcher)
    score += content_score
    signals.extend(content_signals)

    return DetectionResult(
        owner=owner,
        repo=repo,
        score=score,
        threshold=threshold,
        is_agent=score >= threshold,
        signals=signals,
        scanned_files=scanned,
        candidate_files=[item.get("path", "") for item in selected],
    )
