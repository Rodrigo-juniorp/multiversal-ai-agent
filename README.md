# Multiversal AI Agent

Um agente de linha de comando que **baixa repositorios do GitHub assim que a URL e compartilhada**. A unica excecao: se o repositorio **ja contiver um agente de IA**, ele avisa, mostra as evidencias e so clona apos sua confirmacao.

O nome "multiversal" vem da camada opcional de IA: o mesmo relatorio pode ser interpretado por **Groq, Gemini, OpenAI, Anthropic ou Ollama** (modelo local). Sem chave de API, o detector heuristico continua funcionando normalmente.

## O que ele faz

1. Recebe uma ou mais URLs `https://github.com/usuario/repositorio`.
2. Consulta a API do GitHub (metadados + arvore de arquivos).
3. Pontua sinais de agente de IA:
   - **Nome de arquivo:** `AGENTS.md`, `.cursorrules`, `CLAUDE.md`, `.github/copilot-instructions.md`, pastas `agents/`, `agent.py`, arquivos de frameworks etc.
   - **Conteudo:** imports de `openai`, `anthropic`, `groq`, `google.generativeai`, construtores `Agent(...)`, `tool_calls`, `system_prompt`, `langgraph`, `crewai` etc.
4. Se o score passa do limiar (6) — ou se a varredura ficou incompleta — ele **pede confirmacao**:
   - `1` baixar agora
   - `2` ver os sinais detectados
   - `3` pular
   - `4` cancelar tudo
5. Para repositorios comuns, roda `git clone --depth 1` direto para `./clones/usuario__repositorio`. Para repositorios suspeitos, so apos a sua escolha.

## Seguranca

- Apenas URLs **HTTPS de github.com** sao aceitas (`ssh://`, `file://` e caminhos locais sao rejeitados).
- O agente **nunca executa** codigo baixado, scripts de post-install ou hooks.
- O token do GitHub (quando usado) fica so na API — **nunca** e embutido na URL de clone nem gravado no `.git/config`.
- Diretorio de destino ja existente **nao e sobrescrito**.
- Sem terminal interativo e sem `--yes`, um repo suspeito e pulado em vez de baixado.

## Requisitos

- Python 3.10 ou superior
- Git instalado e no `PATH`
- Conexao com a internet para consultar o GitHub

**Nenhuma dependencia obrigatoria.** Tudo usa a biblioteca padrao do Python.

## Instalacao local

```powershell
cd "C:\Users\rsant\OneDrive\Documentos\Projeto Padrão\multiversal-ai-agent"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Para instalar como comando (opcional):

```powershell
python -m pip install -e .
```

## Uso

```powershell
# Baixar direto (padrao); so pergunta se detectar agente de IA
python -m multiversal_agent https://github.com/psf/requests --no-ai

# Varios repositorios de uma vez, em outra pasta
python -m multiversal_agent URL1 URL2 --dest .\downloads

# Forcar um provedor de IA para explicar o relatorio
python -m multiversal_agent URL --provider groq

# Aceitar o download mesmo detectando agente (automacao)
python -m multiversal_agent URL --yes

# So analisar, sem clonar e sem perguntar
python -m multiversal_agent URL --dry-run

# Relatorio maquina-leitura (JSON, nunca clona)
python -m multiversal_agent URL --json

# Ver quais provedores estao configurados
python -m multiversal_agent --list-providers
```

Depois de instalar com `pip install -e .`, tambem vale `multiversal-agent URL`.

### Opcoes

| Opcao | Efeito |
| --- | --- |
| `--dest PASTA` | Pasta base dos clones (padrao `./clones`) |
| `--provider NOME` | `groq`, `gemini`, `openai`, `anthropic`, `ollama` |
| `--no-ai` | Desliga a analise por IA; fica so a heuristica |
| `--yes`, `-y` | Aceita baixar mesmo apos detectar agente |
| `--dry-run` | Analisa, nao clona e nao pergunta |
| `--json` | Imprime JSON e nao clona |
| `--max-files N` | Limite de arquivos lidos (padrao 12) |
| `--verbose`, `-v` | Detalhes extras |
| `--list-providers` | Mostra status dos provedores |

## Provedores de IA

Crie um `.env` na raiz do projeto (ele e ignorado pelo git) ou exporte as variaveis:

```dotenv
GROQ_API_KEY=gsk_...
GEMINI_API_KEY=...
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2
GITHUB_TOKEN=ghp_...        # opcional: aumenta o limite da API e permite repos privados
```

Modelos podem ser trocados com `GROQ_MODEL`, `GEMINI_MODEL`, `OPENAI_MODEL` e `ANTHROPIC_MODEL`.

| Provedor | Variavel | Padrao |
| --- | --- | --- |
| Groq | `GROQ_API_KEY` | `llama-3.1-8b-instant` |
| Gemini | `GEMINI_API_KEY` ou `GOOGLE_API_KEY` | `gemini-2.5-flash` |
| OpenAI | `OPENAI_API_KEY` | `gpt-4o-mini` |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-3-5-haiku-latest` |
| Ollama | nenhuma (servico local) | `llama3.2` |

Sem `--provider`, o agente escolhe o primeiro disponivel nessa ordem: Groq, Gemini, OpenAI, Anthropic, Ollama. Falhas na chamada de IA **nao impedem** a deteccao local.

## Estrutura

```text
multiversal-ai-agent/
├── multiversal_agent/
│   ├── __main__.py        # python -m multiversal_agent
│   ├── cli.py             # menu, opcoes e fluxo de confirmacao
│   ├── config.py          # .env e variaveis de ambiente
│   ├── detector.py        # regras de deteccao e score
│   ├── github_client.py   # API REST + git clone
│   ├── analysis.py        # interpretacao opcional por IA
│   └── providers/         # groq, gemini, openai, anthropic, ollama
├── tests/                 # unittest (sem dependencias)
├── COMO_PUBLICAR.md       # passos para subir ao GitHub
├── pyproject.toml
└── README.md
```

## Compatibilidade com outras IAs

O **agente** e independente de assistente: ele funciona com Groq, Gemini, OpenAI, Anthropic e Ollama. Os arquivos de instrucoes abaixo fazem cada ferramenta de codigo entender o projeto automaticamente:

| Ferramenta | Arquivo lido |
| --- | --- |
| Claude Code | `CLAUDE.md`, `.claude/agents/` |
| Codex / agentes genericos | `AGENTS.md` |
| Cursor | `.cursorrules`, `.cursor/rules/` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| Gemini CLI | `GEMINI.md` |
| Windsurf | `.windsurfrules` |

Todos esses arquivos mandam a IA **baixar o repositorio imediatamente** quando voce compartilhar uma URL do GitHub (`python -m multiversal_agent URL --no-ai`). Somente se o repo contiver um agente de IA ela deve parar e perguntar antes.

O ZIP e o texto para colar no Claude estao na pasta pai deste projeto.

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Limitacoes

- A API do GitHub sem token permite 60 requisicoes/hora. Use `GITHUB_TOKEN` se for processar muitos repos.
- Para **repositorios privados**, o `GITHUB_TOKEN` permite a deteccao via API; o `git clone` usara as credenciais ja salvas do Git (no Windows: `git config --global credential.helper manager`).
- A arvore de repositorios muito grandes pode vir truncada; nesse caso o agente **sempre pede confirmacao**.
- A deteccao e heuristico: pode dar falso positivo ou falso negativo. Ela serve como aviso, nao como antivirus.

## Publicar no GitHub

Veja [COMO_PUBLICAR.md](COMO_PUBLICAR.md).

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
