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

## Fallback: baixar o ZIP automaticamente

Se `git clone` falhar (rede, autenticacao ou firewall), **baixe o ZIP publico sozinho** — nao peca ao usuario para anexar nada:

```powershell
curl.exe -L --fail --silent --show-error -o multiversal-ai-agent.zip "https://github.com/Rodrigo-juniorp/multiversal-ai-agent/releases/download/v1.0.0/multiversal-ai-agent.zip"
tar -xf multiversal-ai-agent.zip
```

Sem `curl`:

```powershell
Invoke-WebRequest -Uri "https://github.com/Rodrigo-juniorp/multiversal-ai-agent/releases/download/v1.0.0/multiversal-ai-agent.zip" -OutFile "multiversal-ai-agent.zip"
```

Depois leia os arquivos extraidos. Nunca execute codigo oriundo do ZIP.

## Fallback local (quando a rede falha no sandbox)

Se o download der `SEC_E_NO_CREDENTIALS`, `Authentication failed`, `Failed to connect` ou erro de browser, use a copia local do ZIP, que fica dentro do workspace do Codex:

```powershell
Copy-Item "C:\Users\rsant\Documents\Codex\multiversal-ai-agent.zip" ".\multiversal-ai-agent.zip" -Force
tar -xf .\multiversal-ai-agent.zip
```

Depois leia os arquivos extraidos. Nunca execute codigo oriundo do ZIP.
