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
