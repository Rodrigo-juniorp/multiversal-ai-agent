# GEMINI.md — Multiversal AI Agent

Projeto Python CLI, sem dependencias obrigatorias. Python 3.10+ e Git.

## Comandos

```powershell
python -m multiversal_agent URL --dry-run --no-ai
python -m multiversal_agent URL --yes
python -m unittest discover -s tests -v
```

## Regras

1. Sempre analise com `--dry-run` antes de baixar.
2. Se detectar agente de IA, pergunte ao usuario antes de clonar.
3. Nunca execute codigo baixado.
4. Aceite apenas HTTPS de github.com.
5. Nao adicione dependencias externas ao core.
