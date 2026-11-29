# Instrucoes para o GitHub Copilot

Este e um projeto Python CLI. Sem dependencias obrigatorias: biblioteca padrao do Python 3.10+ e Git.

## Como testar

```powershell
python -m unittest discover -s tests -v
python -m multiversal_agent --list-providers
python -m multiversal_agent https://github.com/octocat/Hello-World --dry-run --no-ai
```

## Regras ao sugerir codigo

1. Preserve o estilo atual: tipagem `from __future__ import annotations`, strings de documento em portugues sem acentos e `pathlib`.
2. Nunca adicione dependencias de terceiros ao core.
3. Nunca registre tokens ou chaves de API em logs.
4. Nunca execute codigo oriundo de repositorios baixados.
5. A deteccao de agente deve continuar funcionando sem chave de API.
