# Guia de Integrações e Motores (Seedance 2.5 × Open Source no Colab)

Este guia resume **como conectar cada uma das 6 ferramentas** ensinadas na Academia ao repositório, tanto pelo **caminho manual** quanto pela **automação do Claude Code** — além das regras que separam o **Seedance 2.5** dos **modelos open source no Google Colab**.

Antes de começar, rode na raiz:
```
python doutor.py --rede
```
E use `/configurar` no Claude Code para conectar uma conta por vez sem nunca expor chaves, senhas ou cookies no chat.

---

## Parte 1 · Seedance 2.5 × Open Source no Colab: métodos opostos (Aulas t7-a8 e t7-a9)

O erro mais comum é aplicar no Seedance 2.5 o que foi criado para modelos open source no Colab (e vice-versa).

| Aspecto | Seedance 2.5 (`dreamina`) | Open Source no Colab (`Wan 2.2` / `LTX-2.5` / `InfiniteTalk`) |
|---|---|---|
| **Como entra na cena** | **Contexto separado, sem quadro inicial pronto**: cenário vazio (`{IMG:...}`), ficha em 3 painéis (`{EL:...}`), objetos, efeito e trilha-guia (`{AUD}`). | **Quadros compostos da cena pronta**: você gera o 1º quadro (e, em ações longas, meio e fim como edição do 1º via `"guias"` e `"ponte"`). |
| **Planos por geração** | **3 a 5 planos curtos** cronometrados por segundo no mesmo take (`[0.0-2.5s] Shot 1...`), câmera e velocidade nativas. | **1 plano curto por clipe**, câmera simples e previsível. |
| **Texto do prompt** | **100% positivo**: descreva só o que deve aparecer (`plain pink skin`); citar `"no green"` ou `"no smoke"` desenha verde/fumaça. | Descreve ação única e o que fica estável (`modelos-de-prompt/cena-colab.md`); nunca peça `"slowly"`. |
| **Fluxo de custo** | Sempre **rascunho barato primeiro** (`seedance_2.5_draft` 480p); só promova para 1080p os takes aprovados (prazo de 7 dias). | Alugue GPU por hora no **Colab Pro** (unidades) ou **RunPod** (~US$ 1–2/h); `escolher_modelo.py` escolhe o modelo por cena (`receitas/modelos-por-cena.md`). |
| **Pós e lip-sync** | Voz final do **ElevenLabs** deslocada sobre a boca do take na montagem (`montar.py`). | Lip-sync separado (**InfiniteTalk** ou **LTX-2.5 A2V**, ajuste fino com **LatentSync 1.6**), planos sem fala a **1,15–1,3×**, **RIFE** + `polir_local.py` (`receitas/acabamento-cinema.md`). |

### Tipos de vídeo: imagem e áudio (Aula t7-a9)
- **Imagem — Animado (Pixar 3D, anime, PS2):** muito mais tolerante e fácil de acertar. Como o cérebro já entende que não é real, **reações exageradas** e movimentos impossíveis valorizam o vídeo e evitam o **Uncanny Valley** (como no caso clássico do Sonic).
- **Imagem — Realista:** exige cuidado extremo. Qualquer erro de microexpressão, pele ou movimento mecânico cai no **Uncanny Valley**. Use atuação contida, respiração e física natural.
- **Áudio — Cantado (Suno):** mais simples porque **não exige lip-sync exato** em cada sílaba; os personagens interpretam a música.
- **Áudio — Narrado / Novela dublada:** exige precisão máxima: **lip-sync** exato nas sílabas, **um único falante por plano** (para o personagem errado não mexer a boca nem os dois falarem juntos), além de **voz limpa de alta qualidade** (`eleven_v4`, ruído ≤ −70 dB, banda ≥ 12,5 kHz) e timbre compatível com a aparência do personagem.

---

## Parte 2 · Como integrar as 6 ferramentas

### 1. ElevenLabs (Vozes, Falas, Scribe, Efeitos e Música)
- **Guia completo:** [elevenlabs/LEIA-ME.md](elevenlabs/LEIA-ME.md) · **Skill:** `/vozes`
- **Como conectar:**
  1. Gere uma API Key em `elevenlabs.io > Developers > API Keys` com permissões: `Text to Speech`, `Voices (write)`, `Sound Effects`, `Music`, `Speech to Text` e `User (read)`.
  2. Cole em `ELEVENLABS_API_KEY=` no `.env`.
  3. Teste sem gastar: `python elevenlabs/eleven.py testar`.
- **Caminho manual vs repositório:** no site dá para usar Voice Design, TTS, Sound Effects e Music manualmente; pelo repositório (`eleven.py desenhar/salvar/falas/conferir/efeito/musica`), tudo sai padronizado em 48 kHz mono (−16 LUFS), medido quanto a ruído/banda e conferido pelo Scribe com marcação de palavra para legenda e trilha-guia.

### 2. ChatGPT (Geração de Imagens pela Conta, sem API)
- **Guia completo:** [chatgpt/LEIA-ME.md](chatgpt/LEIA-ME.md) · **Skill:** `/imagens`
- **Como conectar:**
  1. Login pelo Chrome próprio do repositório:
     ```
     python chatgpt/chatgpt.py conta login principal
     ```
     (ou importe cookies com `conta importar principal "cookies-chatgpt.json"`, se preferir).
  2. Confira limite restante (Pro: ~1.000 imagens / 24 h):
     ```
     python chatgpt/chatgpt.py contas
     ```
- **Caminho manual vs repositório:** manualmente você anexa as fichas no `chatgpt.com` e cola um prompt por vez; com `python chatgpt/chatgpt.py lote projetos/<nome>/lote-imagens.json`, o script envia dezenas de imagens em sequência/abas paralelas usando a mesma assinatura, recorta de 2:3 para 9:16 e registra o histórico.

### 3. Gemini (Geração de Imagens pela Conta, sem API)
- **Guia completo:** [gemini/LEIA-ME.md](gemini/LEIA-ME.md) · **Skill:** `/imagens`
- **Como conectar:**
  1. Cadastre uma ou mais contas Google (Pro faz ~95 imagens/5 h; Grátis ~8 imagens/5 h):
     ```
     python gemini/gemini.py conta login principal
     ```
  2. Confira contas livres:
     ```
     python gemini/gemini.py contas
     ```
  3. Preencha também `CONTA_GOOGLE=` e `EMAIL_GOOGLE=` no `.env` (o Colab CLI reaproveita esse perfil).
- **Caminho manual vs repositório:** manualmente você cria chats separados por cenário no `gemini.google.com`; com `python gemini/gemini.py lote projetos/<nome>/lote-imagens.json --esperar`, ele envia os lotes e troca de conta automaticamente se atingir o limite.

### 4. Suno (Música Cantada para o Formato `cantado`)
- **Receita:** [receitas/cantado.md](receitas/cantado.md) · **Skill:** `/musica-cantada`
- **Dois jeitos de usar:**
  1. **Manual pelo site (`suno.com`) — não exige chave no `.env`:**
     - Peça ao Claude para gerar o **Style**, o **Negative Style** e a **Letra** com tags em inglês por ato (`[Intro]`, `[Verse 1]`, `[Chorus]`, `[Beat Switch]`, etc.) e história em pt-BR.
     - No Suno, selecione modo **Custom**, cole os campos e gere (cada clique cria 2 versões). Ouça as duas, escolha a melhor e baixe o MP3 para `projetos/<nome>/audio/trilha/musica.mp3`.
  2. **Automático pelo conector MCP no Claude (se você tiver o conector `claude_ai_suno_musica` habilitado no Claude):**
     - O Claude consulta créditos (`account-usage`), cria as 2 versões (`audio-create` em modo custom), acompanha até concluir (`audio-wait`), pede confirmação antes de gastar download (`audio-download` → `musica.mp3`) e extrai os tempos exatos de cada palavra (`audio-lyrics-alignment` → `audio/palavras_suno.txt`).
- **Atenção:** antes de baixar, confira créditos/downloads do seu plano (ex.: plano Pro inclui créditos mensais e cota de downloads). Sempre corte a introdução instrumental na montagem em número inteiro de quadros para o vídeo já começar cantando.

### 5. Google Colab + RunPod (Vídeo Open Source e GPU Remota)
- **Guias:** [receitas/colab-cli.md](receitas/colab-cli.md), [receitas/modelos-por-cena.md](receitas/modelos-por-cena.md), [gpu/LEIA-ME.md](gpu/LEIA-ME.md) · **Skill:** `/colab`
- **Como conectar o Google Colab:**
  1. Assine o **Colab Pro** na mesma conta do `CONTA_GOOGLE` / `EMAIL_GOOGLE` no `.env`.
  2. Instale a CLI oficial (`python doutor.py --instalar` já inclui `google-colab-cli`, ou `python -m pip install google-colab-cli`).
  3. Dentro de um projeto Colab, autentique uma vez no navegador da conta:
     ```
     python ferramentas/colab_auth.py
     ```
  4. Para **LTX-2.5** (formatos `realista`, `cinematico` e cenas longas): aceite a licença em `huggingface.co/Lightricks/LTX-2.5`, crie um token de leitura em `huggingface.co/settings/tokens` e cole em `HF_TOKEN=` no `.env`.
- **Como conectar o RunPod (reserva automática quando o Colab estiver sem GPU):**
  1. Crie conta com crédito em `runpod.io` e crie uma API Key (leitura/escrita) em `Settings > API Keys`.
  2. Cole em `RUNPOD_API_KEY=` no `.env` e ajuste `GPU_MOTOR=auto` (ou `colab` / `runpod`) e `RUNPOD_MAX_HORA=3.0`.
  3. Teste sem gastar: `python gpu/runpod_gpu.py checar`.
- **Caminho manual vs repositório:** manualmente você subiria zip no Google Drive, abriria o `.ipynb` no Colab e executaria células à mão; pelo repositório, `escolher_modelo.py` + `empacotar.py` + `bash ferramentas/colab_rodar.sh` alugam a GPU (A100/L4 no Colab ou RunPod no `auto`), baixam cada clipe pronto e desligam a máquina no fim.

### 6. Dreamina / Seedance 2.5
- **Guia completo:** [seedance/LEIA-ME.md](seedance/LEIA-ME.md), [receitas/seedance-cli-e-contas.md](receitas/seedance-cli-e-contas.md) · **Skill:** `/seedance`
- **Como conectar:**
  1. Crie conta em `dreamina.capcut.com`.
  2. Instale a CLI oficial `dreamina-canvas` e faça login no perfil definido em `DREAMINA_PROFILE` no `.env` (padrão `principal`):
     ```
     dreamina-canvas auth login --profile principal --no-browser
     dreamina-canvas auth wait --profile principal --device-code <código> --timeout 5m
     ```
  3. Abra o Chrome próprio do Dreamina e faça login no site uma vez:
     ```
     python seedance/dreamina_web.py abrir
     ```
  4. Confira o saldo: `python seedance/dreamina.py saldo`.
- **Caminho manual vs repositório:** manualmente você sobe imagem por imagem, cria Elements e cola o prompt no Canvas do site; com `plano_takes.py` + `dreamina.py preparar/orcar` (grátis) + `fila.py` (ou `gerar --modelo seedance_2.5_draft --teto N`), todo o canvas é montado e validado em 480p take a take, com conferência automática de fala (`conferir_take.py`) e promoção para 1080p em até 7 dias.
- **Limites e códigos:** planeje ~20 gerações por dia por conta (erro **20046** = trava temporária da conta — pare e aguarde horas sem insistir; erro **20114** = filtro de conteúdo — reescreva a ação e use id novo).
