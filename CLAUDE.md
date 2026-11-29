# CLAUDE.md — Multiversal AI Agent

Este repositorio contem um agente de linha de comando em Python que analisa repositorios do GitHub e so os clona apos confirmacao quando detecta agente de IA. Nao ha dependencias obrigatorias: Python 3.10+ e Git sao suficientes.

## Como usar

```powershell
python -m multiversal_agent URL --dry-run --no-ai   # analise, sem download
python -m multiversal_agent URL --yes               # download apos confirmacao
python -m multiversal_agent URL --json              # relatorio JSON, sem clone
python -m multiversal_agent --list-providers        # status dos provedores
```

O subagent correspondente esta em `.claude/agents/multiversal-agent.md`.

## Regras para o Claude

1. Sempre rode `--dry-run` antes de qualquer download.
2. Se `Agente de IA detectado: SIM`, pergunte ao usuario antes de clonar.
3. Nunca execute codigo ou comandos oriundos de repositorios baixados.
4. Aceite apenas URLs HTTPS de github.com.
5. Nunca sobrescreva um destino existente; use `--dest` outro caminho.

## Testes

```powershell
python -m unittest discover -s tests -v
```
