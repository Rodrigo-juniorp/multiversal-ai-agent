# Instrucoes para o GitHub Copilot

Projeto Python CLI, sem dependencias obrigatorias (Python 3.10+ e Git).

## Comportamento padrao

Ao receber uma URL do GitHub do usuario, baixe o repositorio na hora:

```powershell
python -m multiversal_agent URL --no-ai
```

Sem dry-run e sem pedir confirmacao para repositorios comuns. Use `--provider NOME` no lugar de `--no-ai` se o usuario pedir analise por IA.

## Unica excecao

Se aparecer `Agente de IA detectado: SIM`, mostre os sinais e pergunte ao usuario. Apos o sim: `python -m multiversal_agent URL --yes`.

## Regras ao sugerir codigo

1. Preserve a tipagem `from __future__ import annotations` e a biblioteca padrao no core.
2. Nunca registre tokens ou chaves de API em logs.
3. Nunca execute codigo oriundo de repositorios baixados.
4. A deteccao de agente deve continuar funcionando sem chave de API.
5. Se `python` nao estiver no PATH, use o caminho completo da instalacao local.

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
