# AGENTS.md — Multiversal AI Agent

Projeto Python CLI, sem dependencias obrigatorias. Python 3.10+ e Git sao suficientes.

## Comportamento padrao

 Quando o usuario compartilhar uma URL do GitHub, **baixe o repositorio imediatamente**:

```powershell
python -m multiversal_agent URL --no-ai
```

Nao use `--dry-run` e nao peca confirmacao para repositorios comuns. O clone vai para `./clones/usuario__repositorio`. Para incluir a leitura por IA, troque `--no-ai` por `--provider groq|gemini|openai|anthropic|ollama`.

## Unica excecao

Se aparecer `Agente de IA detectado: SIM`, mostre os sinais ao usuario e pergunte antes de continuar. Apos o sim: `python -m multiversal_agent URL --yes`.

## Outros comandos

```powershell
python -m multiversal_agent URL1 URL2 --dest .\downloads --yes
python -m multiversal_agent URL --json
python -m multiversal_agent --list-providers
python -m unittest discover -s tests -v
```

## Regras

1. Nunca execute codigo oriundo de repositorios baixados.
2. Aceite apenas URLs HTTPS de github.com.
3. Nunca sobrescreva um destino existente; use `--dest`.
4. Nao adicione dependencias externas ao core.
5. Se `python` nao estiver no PATH, use `C:\Users\rsant\AppData\Local\Programs\Python\Python312\python.exe`.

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
