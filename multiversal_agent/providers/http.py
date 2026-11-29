"""Requisicoes HTTP JSON minimalistas, sem dependencias externas."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ProviderHTTPError(RuntimeError):
    pass


def _request(url: str, payload: dict | None, headers: dict[str, str], timeout: float) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        url,
        data=data,
        headers={"Accept": "application/json", **headers},
        method="POST" if data is not None else "GET",
    )
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        # Nunca inclui a URL em mensagens de erro: provedores como o Gemini
        # costumam levar a chave de API na propia URL.
        raise ProviderHTTPError(f"HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise ProviderHTTPError(f"falha de rede: {exc}") from exc
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as exc:
        raise ProviderHTTPError(f"resposta nao-JSON: {body[:200]}") from exc
    if not isinstance(parsed, dict):
        raise ProviderHTTPError("resposta inesperada do provedor")
    return parsed


def post_json(url: str, payload: dict, headers: dict[str, str], timeout: float = 30.0) -> dict:
    return _request(url, payload, headers, timeout)


def get_json(url: str, headers: dict[str, str], timeout: float = 30.0) -> dict:
    return _request(url, None, headers, timeout)
