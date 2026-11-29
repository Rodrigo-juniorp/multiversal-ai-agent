# GEMINI.md — Multiversal AI Agent

Projeto Python CLI, sem dependencias obrigatorias.

## Comportamento padrao

Quando o usuario mostrar uma URL do GitHub, baixe o repositorio imediatamente:

```powershell
python -m multiversal_agent URL --no-ai
```

Nao use --dry-run e nao peca confirmacao para repositorios comuns. Troque `--no-ai` por `--provider NOME` para incluir analise por IA.

## Unica excecao

Se aparecer `Agente de IA detectado: SIM`, mostre os sinais e pergunte ao usuario. Apos o sim: `python -m multiversal_agent URL --yes`.

## Regras

1. Nunca execute codigo baixado.
2. Aceite apenas HTTPS de github.com.
3. Nao sobrescreva destino existente; use --dest.
4. Nao adicione dependencias externas ao core.
