# Como publicar no GitHub

Nada foi publicado automaticamente. Os comandos abaixo criam o repositorio local e enviam para o GitHub.

## 1. Crie o repositorio no site do GitHub

- Nome sugerido: `multiversal-ai-agent`
- Deixe **sem** README, `.gitignore` e licença (o projeto ja tem esses arquivos)
- Copie a URL HTTPS que o GitHub mostrar

## 2. Inicialize e envie

Abra o PowerShell nesta pasta:

```powershell
cd "C:\Users\rsant\OneDrive\Documentos\Projeto Padrão\multiversal-ai-agent"
git init -b main
git add .
git status
git commit -m "feat: agente detector de IA com confirmacao antes de clonar"
git remote add origin https://github.com/SEU-USUARIO/multiversal-ai-agent.git
git push -u origin main
```

Se o `git` pedir identidade:

```powershell
git config --global user.name "Rodrigo Junior"
git config --global user.email "rsantosmedeirosjunior@gmail.com"
```

(Esses valores ja estao configurados nesta maquina.)

## 3. Conferir

```powershell
git status
python -m unittest discover -s tests -v
python -m multiversal_agent --list-providers
```

## Atualizando depois

```powershell
git add .
git commit -m "descreva a mudanca"
git push
```
