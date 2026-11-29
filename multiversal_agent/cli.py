"""Interface de linha de comando do Multiversal AI Agent."""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .analysis import analyze
from .config import load_dotenv
from .detector import DetectionResult, detect
from .github_client import GitHubClient, GitHubError, InvalidRepoURL, clone_repo, parse_repo_url
from .providers.base import AIProvider
from .providers.registry import build_provider, provider_table

EPILOG = """Exemplos:
  python -m multiversal_agent https://github.com/psf/requests
  python -m multiversal_agent URL1 URL2 --dest ./downloads
  python -m multiversal_agent URL --provider groq
  python -m multiversal_agent URL --dry-run --json
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="multiversal-agent",
        description=(
            "Baixa repositorios do GitHub, mas avisa e pede confirmacao "
            "quando o repositorio ja contem um agente de IA."
        ),
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("urls", nargs="*", help="URL(s) de repositorio GitHub")
    parser.add_argument(
        "--dest", default="./clones", help="pasta base dos clones (padrao: ./clones)"
    )
    parser.add_argument(
        "--provider",
        help="provedor de IA: groq, gemini, openai, anthropic, ollama",
    )
    parser.add_argument(
        "--no-ai", action="store_true", help="desativa a analise por IA (so heuristica)"
    )
    parser.add_argument(
        "--yes", "-y", action="store_true", help="aceita baixar mesmo se detectar agente"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="apenas analisa, nao clona e nao pergunta"
    )
    parser.add_argument(
        "--json", action="store_true", help="relatorio em JSON: somente analise, nao clona"
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=12,
        help="maximo de arquivos lidos na varredura de conteudo (padrao: 12)",
    )
    parser.add_argument(
        "--list-providers", action="store_true", help="mostra o status dos provedores"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="mostra informacoes adicionais"
    )
    return parser


def print_report(
    result: DetectionResult,
    ai: dict[str, str] | None,
    truncated: bool,
    detailed: bool = False,
) -> None:
    verdict = "SIM" if result.is_agent else "NAO"
    print(f"\nRepositorio: {result.owner}/{result.repo}")
    print(f"Agente de IA detectado: {verdict} (score {result.score}/{result.threshold})")
    if truncated:
        print("  [aviso] arvore do GitHub truncada; analise parcial.")
    if detailed or result.is_agent:
        for signal in result.signals[:30]:
            print(f"  - [{signal.kind}] {signal.label} em {signal.path or '?'} (+{signal.weight})")
        if len(result.signals) > 30:
            print(f"  ... e mais {len(result.signals) - 30} sinais")
    if ai:
        print(
            f"  IA ({ai.get('provider', '?')}): {ai.get('verdict', '?')} - "
            f"{ai.get('reason', '')} [risco: {ai.get('risk', '?')}]"
        )


def ask_decision(result: DetectionResult) -> str:
    """Retorna download, skip ou cancel."""
    print("\n>>> Este repositorio parece conter um agente de IA.")
    while True:
        print("O que deseja fazer?")
        print("  1) Baixar (clonar) agora")
        print("  2) Ver os sinais detectados")
        print("  3) Pular este repositorio")
        print("  4) Cancelar tudo")
        try:
            choice = input("Escolha [1/2/3/4]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return "cancel"
        if choice == "1":
            return "download"
        if choice == "2":
            print_report(result, None, result.check_incomplete, detailed=True)
            continue
        if choice == "3":
            return "skip"
        if choice == "4":
            return "cancel"
        print("Opcao invalida. Tente novamente.")


def _json_record(
    result: DetectionResult,
    truncated: bool,
    ai: dict[str, str] | None,
) -> dict:
    return {
        "repo": f"{result.owner}/{result.repo}",
        "is_agent": result.is_agent,
        "score": result.score,
        "threshold": result.threshold,
        "needs_confirmation": result.needs_confirmation,
        "tree_truncated": truncated,
        "signals": [
            {
                "kind": s.kind,
                "label": s.label,
                "path": s.path,
                "weight": s.weight,
            }
            for s in result.signals
        ],
        "ai": ai,
        "cloned": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_providers:
        print("Provedores de IA e suas variaveis de ambiente:")
        for name, env_names, state in provider_table():
            print(f"  {name:<10} {env_names:<42} {state}")
        return 0

    if not args.urls:
        parser.print_help()
        return 2

    env_path = load_dotenv()
    if args.verbose and env_path:
        print(f"[info] variaveis carregadas de {env_path}")

    try:
        provider: AIProvider | None = build_provider(
            args.provider, enabled=not args.no_ai, timeout=30.0
        )
    except ValueError as exc:
        print(f"[erro] {exc}", file=sys.stderr)
        return 2
    if args.verbose:
        print(f"[info] provedor de IA: {provider.name if provider else 'nenhum (heuristica)'}")

    client = GitHubClient(token=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    exit_code = 0
    records: list[dict] = []

    for raw_url in args.urls:
        try:
            owner, repo = parse_repo_url(raw_url)
        except InvalidRepoURL as exc:
            print(f"[erro] {exc}", file=sys.stderr)
            exit_code = 1
            continue

        try:
            info = client.get_repo(owner, repo)
            tree, truncated = client.get_tree(info)
        except GitHubError as exc:
            print(f"[erro] {owner}/{repo}: {exc}", file=sys.stderr)
            exit_code = 1
            continue

        result = detect(
            owner,
            repo,
            tree,
            lambda path: client.get_file(owner, repo, path, info.default_branch),
            max_files=args.max_files,
        )
        result.check_incomplete = truncated

        ai: dict[str, str] | None = None
        if provider:
            ai = analyze(provider, result, truncated)
            ai["provider"] = provider.name

        if args.json:
            records.append(_json_record(result, truncated, ai))
            continue

        print_report(result, ai, truncated)
        if args.dry_run:
            print("  dry-run: nada foi baixado.")
            continue

        if result.needs_confirmation and not args.yes:
            if not sys.stdin.isatty():
                print(
                    "  [aviso] terminal nao interativo e --yes nao informado; pulando.",
                    file=sys.stderr,
                )
                continue
            decision = ask_decision(result)
            if decision == "cancel":
                print("Operacao cancelada.")
                break
            if decision == "skip":
                continue
        else:
            decision = "download"

        try:
            target = clone_repo(info, args.dest)
        except GitHubError as exc:
            print(f"[erro] {exc}", file=sys.stderr)
            exit_code = 1
            continue
        print(f"  Baixado em: {target}")

    if args.json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
    return exit_code
