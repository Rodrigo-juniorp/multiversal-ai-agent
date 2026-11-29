"""Acesso a API do GitHub e clonagem controlada de repositorios."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

API_BASE = "https://api.github.com"
USER_AGENT = "multiversal-ai-agent/1.0"

# Apenas repositorios publicos/privados de github.com via HTTPS. Nada de ssh,
# file:// ou caminhos locais: isso evita que uma URL maliciosa vire execucao.
REPO_RE = re.compile(
    r"^https?://(?:www\.)?github\.com/([A-Za-z0-9][A-Za-z0-9_.-]*)/"
    r"([A-Za-z0-9][A-Za-z0-9_.-]*?)(?:\.git)?/?(?:[/?#].*)?$",
    re.IGNORECASE,
)


class GitHubError(RuntimeError):
    """Erro base de comunicacao com o GitHub."""


class InvalidRepoURL(GitHubError):
    """A URL nao aponta para um repositorio valido do GitHub."""


class RepoNotFound(GitHubError):
    """Repositorio inexistente ou sem acesso."""


class RateLimited(GitHubError):
    """Limite de requisicoes da API atingido."""


class CloneError(GitHubError):
    """Falha ao clonar."""


@dataclass(frozen=True)
class RepoInfo:
    owner: str
    name: str
    full_name: str
    default_branch: str
    description: str
    private: bool
    url: str

    @property
    def clone_url(self) -> str:
        # URL limpa: nunca embutimos token nela (isso vazaria para .git/config).
        return f"https://github.com/{self.owner}/{self.name}.git"


def parse_repo_url(url: str) -> tuple[str, str]:
    """Extrai (owner, repo) de uma URL GitHub, rejeitando qualquer outro alvo."""
    raw = (url or "").strip()
    match = REPO_RE.match(raw)
    if not match:
        raise InvalidRepoURL(f"URL invalida: {url!r}. Use https://github.com/usuario/repositorio")
    owner, repo = match.group(1), match.group(2)
    if repo.endswith(".git"):
        repo = repo[:-4]
    if repo in {".", ".."} or owner in {".", ".."} or len(repo) > 100:
        raise InvalidRepoURL(f"URL invalida: {url!r}")
    return owner, repo


class GitHubClient:
    """Cliente minimo da API REST, usando apenas a biblioteca padrao."""

    def __init__(self, token: str | None = None, timeout: float = 20.0) -> None:
        self.token = (token or "").strip()
        self.timeout = timeout

    def _headers(self, accept: str) -> dict[str, str]:
        headers = {
            "Accept": accept,
            "User-Agent": USER_AGENT,
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _get(self, path: str, raw: bool = False) -> str | dict:
        accept = "application/vnd.github.raw+json" if raw else "application/vnd.github+json"
        request = Request(API_BASE + path, headers=self._headers(accept), method="GET")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8", errors="replace")
        except HTTPError as exc:
            if exc.code == 404:
                raise RepoNotFound(f"Nao encontrado ou sem acesso: {path}") from exc
            if exc.code in (403, 429):
                raise RateLimited(
                    "Limite da API do GitHub atingido. Defina GITHUB_TOKEN e tente novamente."
                ) from exc
            raise GitHubError(f"GitHub HTTP {exc.code}: {path}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise GitHubError(f"Falha de rede ao acessar {path}: {exc}") from exc

        if raw:
            return body
        try:
            data = json.loads(body)
        except json.JSONDecodeError as exc:
            raise GitHubError(f"Resposta invalida do GitHub: {path}") from exc
        return data if isinstance(data, dict) else {}

    def get_repo(self, owner: str, repo: str) -> RepoInfo:
        data = self._get(f"/repos/{owner}/{repo}")
        return RepoInfo(
            owner=owner,
            name=repo,
            full_name=str(data.get("full_name") or f"{owner}/{repo}"),
            default_branch=str(data.get("default_branch") or "main"),
            description=str(data.get("description") or ""),
            private=bool(data.get("private")),
            url=str(data.get("html_url") or f"https://github.com/{owner}/{repo}"),
        )

    def get_tree(self, info: RepoInfo) -> tuple[list[dict], bool]:
        data = self._get(
            f"/repos/{info.owner}/{info.name}/git/trees/{quote(info.default_branch, safe='')}?recursive=1"
        )
        tree = data.get("tree", [])
        return (tree if isinstance(tree, list) else []), bool(data.get("truncated"))

    def get_file(self, owner: str, repo: str, path: str, ref: str) -> str:
        encoded_path = quote(path, safe="/")
        encoded_ref = quote(ref, safe="")
        return str(
            self._get(
                f"/repos/{owner}/{repo}/contents/{encoded_path}?ref={encoded_ref}",
                raw=True,
            )
        )


def clone_repo(info: RepoInfo, dest_root: str | Path, timeout: float = 300.0) -> Path:
    """Clona com profundidade 1 em uma pasta derivada de owner__repo.

    O destino nunca e sobrescrito e nenhum codigo baixado e executado.
    """
    root = Path(dest_root).expanduser()
    target = root / f"{info.owner}__{info.name}"
    if target.exists():
        raise CloneError(f"Destino ja existe: {target}. Escolha outro com --dest.")
    root.mkdir(parents=True, exist_ok=True)

    command = [
        "git",
        "-c",
        "protocol.file.allow=never",
        "clone",
        "--depth",
        "1",
        "--",
        info.clone_url,
        str(target),
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise CloneError("git nao encontrado no PATH. Instale o Git.") from exc
    except subprocess.TimeoutExpired as exc:
        raise CloneError(f"Tempo esgotado ao clonar {info.full_name}") from exc

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()[-600:]
        raise CloneError(f"Falha ao clonar {info.full_name}: {detail}")
    return target
