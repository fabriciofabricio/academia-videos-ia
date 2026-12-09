# Comece aqui

Do zero até o primeiro comando, em uns 30 minutos. Você só digita os comandos abaixo; o resto o Claude Code faz com você.
Este guia é o mesmo da aula "O repositório: instalar e conectar as contas" (Trilha 0).

## 1. Programas (uma vez por computador)
Abra o **PowerShell** e rode, um por vez:
```
winget install Python.Python.3.12
winget install Git.Git
winget install Gyan.FFmpeg
winget install Google.Chrome
```
Só para a animação 3D (Trilha 6): `winget install OpenJS.NodeJS.LTS`.
Feche e abra o PowerShell de novo (para ele achar os programas novos).

## 2. Claude Code
```
irm https://claude.ai/install.ps1 | iex
```
Depois rode `claude` e entre com a sua conta do Claude (plano Pro ou Max). Se preferir, use a extensão do Claude Code no
VS Code: é o mesmo Claude, dentro do editor.

## 3. Baixar o repositório
```
cd $HOME\Documents
git clone https://github.com/fabriciofabricio/academia-videos-ia.git
cd academia-videos-ia
python doutor.py --instalar
```
O `doutor.py --instalar` instala os pacotes Python, baixa o modelo de rosto e cria o seu `.env`. No fim, ele mostra uma
lista com ✅ e ❌: cada ❌ vem com o comando que conserta.

## 4. Abrir o Claude Code na pasta
```
claude
```
Na primeira mensagem, digite `/configurar`. O Claude conecta as suas contas com você, uma por vez (veja o guia completo de cada uma em [INTEGRACOES.md](INTEGRACOES.md)):
- **ElevenLabs**: a chave da API vai no `.env` (você cola lá, nunca no chat);
- **ChatGPT** e **Gemini**: login no Chrome próprio do repositório, para gerar imagens em lote pela sua conta;
- **Suno** (formato cantado): pelo site (`suno.com`, modo Custom) ou pelo conector MCP do Suno no Claude, se você tiver ligado;
- **Google Colab** (+ **RunPod** opcional): o login da sua conta com o Colab Pro para vídeo open source (Wan 2.2, LTX-2.5, InfiniteTalk, LatentSync);
- **Dreamina** (formato Seedance 2.5): CLI `dreamina-canvas` + login no Chrome próprio para gerar em `seedance_2.5_draft` (480p) antes de promover para 1080p.

Ele também pergunta o seu plano do Claude e grava o modo: `economico` (Pro) ou `completo` (Max).

## 5. Primeiro vídeo
Digite `/novo-video` e diga o produto e o formato. Para retomar outro dia, abra o `claude` na pasta e digite `/continuar`.

## Segurança
- Chave, senha e cookie nunca vão no chat. O `.env` e as pastas de login ficam só no seu computador.
- Nada de gravar a tela com o `.env`, e-mails ou nomes de contas aparecendo.
