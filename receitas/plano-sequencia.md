# Plano-sequência com IA (câmera que segue a ação sem corte) — pesquisa de 01/12/2026

Exemplo-alvo: a mulher A joga o chinelo, a câmera acompanha o chinelo no ar e ele cai na mão da mulher B, tudo num take.
Status: **testada no seq1 (02/12/2026), ver 2b, e usada no seq2 v2 (05/12/2026).** O pipeline dos moldes
(`moldes/colab-base` e `moldes/colab-realista`, `colab/ia1_pipeline.py`) já tem tudo, e o `empacotar.py` leva as imagens-guia:
- cena (`cenas.json`): `"guias": [{"img": "K2", "t": 1.8, "forca": 0.7}, {"img": "K4", "t": "fim"}]`; o modelo `wan22_vace`
  ou `ltx25`. `"imagem": "K1"` usa uma imagem com outro código como primeiro quadro.
- plano de fala no LTX A2V (`planos.json`): os mesmos `"guias"` e `"ponte": {"de": "P12a", "quadros": 17}` (os últimos 17
  quadros do take anterior abrem este; o take anterior tem que estar no mesmo lote, antes).
- Quadro do meio: força 0,6 a 0,8 perto de 55% do clipe; abaixo de 0,4 o personagem "teleporta". Quadro do fim no LTX: ~1 s
  antes do último quadro (no último ele congela).

## 1. Por que o nosso jeito atual fica artificial
| Causa | Efeito na tela |
|---|---|
| Cada trecho nasce de uma imagem gerada à parte (A, chinelo, B) | Fundo, perspectiva e luz mudam na emenda; parece outro lugar |
| O modelo começa e termina cada clipe "parado" (acelera do zero e freia) | O chinelo/câmera desacelera na emenda: a velocidade dá um tranco |
| Wan 2.2 = 5 s e "câmera lenta"; o arco inteiro não cabe num clipe | A ação é picotada em pedaços que não se continuam |
| O pipeline só usa o 1º quadro no LTX-2.5 (`"ultimo"` cai para o Wan) | Não dá para dizer ao LTX "passe por aqui e termine ali" |
| A trajetória do objeto fica por conta do prompt | O chinelo some, troca de forma ou cai em lugar errado |

## 2. A receita (do mais barato ao mais controlado)

### Passo 0 — Roteiro em "estados-chave" + o fio condutor
- O **objeto é o fio** (chinelo). A câmera só se move porque ele se move (movimento motivado = parece filmado).
- Divida em 3-4 estados-chave, 3-5 s entre eles: K1 A arremessa → K2 chinelo no meio do voo, câmera em panorâmica rápida,
  fundo borrado → K3 chinelo chegando, B estende a mão → K4 B agarra.
- Marque o **ponto de corte escondido** (seguro): o quadro em que o chinelo passa colado à lente (tampa a tela) ou o meio
  da panorâmica-chicote (borrão real do movimento). Se uma emenda falhar, é ali que se corta: o corte some.
  Isso é o truque de *Festim Diabólico* e *1917*. A transição fica na imagem, não é efeito de editor
  (respeita a regra de `transicoes-suaves`).

### Passo 1 — Imagens-chave do MESMO mundo (o que mais pesa)
- Gere primeiro **uma imagem-mestra larga** (panorâmica 3:1 ou 21:9) do cenário com A à esquerda e B à direita, a luz certa.
- Os quadros-chave 9:16 são **recortes dessa mestra** em posições diferentes (o recorte desliza = a panorâmica da câmera),
  depois editados no ChatGPT/Gemini só para pôr o chinelo/pose ("mantenha tudo idêntico, só adicione…").
  Assim a geometria, o fundo e a luz batem entre os quadros-chave, e o modelo só tem que inventar o caminho entre eles.

### Passo 2 — Geração (escolher uma)
**A. LTX-2.5 com vários quadros-chave num clipe só (1ª tentativa; mais barato).**
Um clipe de 8-12 s (o LTX vai até 20 s) com guias `LTXVAddGuide` encadeadas: K1 no quadro 0 (força 1.0), K2/K3 no meio
(força 0,6-0,8: o modelo "passa perto", sem travar), K4 no fim (1.0). Prompt: *"one continuous take, no cuts, handheld
camera whip-pans following the flying slipper…"*. Cuidado: o LTX-2.5 tem multi-shot nativo, então não escrever
"then"/"cut to"/"shot 2" e conferir se não inseriu corte.
Tudo num só clipe = sem emenda nenhuma. Para LoRAs de câmera do LTX (dolly/jib), o alvo precisa estar no último quadro.

**B. Wan 2.2 por trechos + COSTURA VACE (mais controle, mais lento).**
Trechos 1º+último quadro (K1→K2, K2→K3, K3→K4); o quadro compartilhado garante a mesma imagem na emenda.
O tranco de velocidade se resolve com o **Wan VACE Clip Joiner**: ele descarta ~8-16 quadros de cada lado da emenda e
**regenera** esse trecho olhando os quadros antes e depois (contexto dos dois lados). O movimento flui, sem dissolve.
Usar o mesmo Wan na geração e na costura (senão muda a cor). Quadros em múltiplos de 4; janela máx. 81 quadros (16 fps).
Também serve para costurar clipes do LTX.

**C. Trajetória exata do objeto (quando A/B errarem o caminho do chinelo).**
- **Wan-Move** (Alibaba/Tongyi, NeurIPS 2025): pontos de trajetória sobre a imagem; template oficial no ComfyUI;
  5 s 480p em cima do Wan I2V 14B.
- **LTX-2.3 IC-LoRA Motion Track**: trajetórias esparsas em spline (pesos abertos, licença LTX). Confirmar se roda no 2.5.
- Vantagem para nós: a trajetória é **calculada por script** (parábola do arremesso + deslocamento da câmera) e vira
  JSON de pontos. Não precisa desenhar.

### Passo 3 — Montagem/acabamento como UM plano
- Mesma velocidade no plano todo (1,15-1,3x, regra `movimento-velocidade-real`), nunca trecho a trecho.
- **Um só ajuste de cor e um só grão** para o plano-sequência inteiro (`polir_local.py` no arquivo já costurado).
- RIFE depois da costura (não antes).
- Som contínuo: uma cama de ambiente sem cortes; o "vush" do chinelo panoramizado de A para B, acompanhando a imagem;
  o tapa na mão de B sincronizado ao quadro do contato. O som contínuo é metade da ilusão de take único.

## 2b. O que o teste seq1 (o chinelo, 01-02/12/2026) provou
- **Quadros-chave do meio são indispensáveis.** LTX só com 1º+último (A2) = chicote borrado, o chinelo não aparece voando.
  Com 3 guias (A1) = o chinelo voa visível e a câmera acompanha, num take só.
- **Boca fora de sincronia** quando o vídeo nasce sem a voz (o LTX fez um "AAAH" parado e o "Júlia!" entrou por cima).
  Conserto validado: **LTX-2.5 A2V + guias** (`falas.json` com `"guias"`): o grito e a risada vão no áudio-guia e o rosto
  nasce em volta deles. 1º quadro com a boca FECHADA (puxando o ar), não no meio do grito. Não acelerar o clipe (a boca adianta).
- **Objeto pequeno e rápido "se desfaz e reaparece"** no LTX (VAE 32x32 px x 8 quadros; medido: área de 186 a 5995 px entre
  quadros vizinhos). Ajuda: 704x1280 (área passou a 7.500-12.500 px). Resolve: **troca do objeto rastreado**
  (`seq1/ferramentas/chinelo.py`): rastreia pela cor, apaga o borrão (vizinhos alinhados só se o entorno bater; senão inpaint),
  cola o objeto limpo (imagem do ChatGPT em fundo branco) com giro, perspectiva e borrão de movimento de obturador 180°.
- Guia do meio fraca (0,4) = o objeto "teleporta"; 0,6-0,8 é o ponto. Gerar 2-3 seeds: o arremesso muda muito (de lado x por cima).
- Entregas: `entregas/2026-12-02_plano-sequencia-chinelo_seq1_v1.mp4` (LTX + guias) e `_v2.mp4` (A2V + guias + troca do chinelo).

## 2c. v3 (02/12/2026): câmera de cinema — o que cada peça faz e onde está
| Item | Como | Arquivo |
|---|---|---|
| Câmera que ANDA (paralaxe) | Depth Anything V2 (ONNX, CPU) → imagem vira 3D → quadros-chave re-renderizados de uma câmera física (dolly, arco, olha para o assunto); pontos 2x2 contra frestas; bordas de profundidade descartadas; buracos = fundo desfocado | `seq1/ferramentas/camera.py`, `profundidade.py` |
| Ritmo de operador | trajeto com respiro, empurra no grito, chicote com o chinelo, PASSA do ponto e volta, aproximação lenta no fim; áudio-guia com respiro/grito/grunhido/susto/tapa/risada (a voz guia as ações no A2V) | `camera.py` (CAM), `pacote_v3.py` (TEMPO) |
| Upscale real | SeedVR2 7B fp8 (CLI numz, ambiente uv com `--python-preference only-managed` + `uv pip --python`; torch cu128). Na L4: VAE em ladrilhos + offload (16 min/clipe). NÃO usar `--prepend_frames` (deixa os quadros invertidos no começo) | `ia1_pipeline.py upscale` |
| Câmera lenta no voo | RIFE x4 (96 fps) + rampa cosseno até 0,4x só entre soltura e pegada | `acabamento_v3.py` |
| Chinelo 3D | placa com espessura, cambalhota de ponta a ponta, sola de baixo lisa, cor do chinelo inteiro na mão (não do borrão) | `acabamento_v3.py` |
| Foco que acompanha | profundidade por quadro; foco no chinelo (sempre perto do rosto de quem age), desfoque em camadas | `acabamento_v3.py` |
| Câmera na mão + filme + som | balanço sutil + tranco na pegada; curva S/sombras frias/altas quentes/vinheta/grão; eco do quintal, Doppler no vush, ambiente abafa na câmera lenta | `acabamento_v3.py` |
Entregas: `..._seq1_v3.mp4` (com câmera lenta) e `..._seq1_v3_sem_lenta.mp4`. Take D3 (4 seeds; D1 de reserva com SeedVR2+RIFE prontos).
VACE (B1) comparado: contínuo também, mas 43 min/take na L4 e o chinelo some no borrão — LTX continua o caminho.

## 3. Por que o Seedance 2.5 faz múltiplos planos "sozinho"
Modelos comerciais como o Seedance 2.5 foram treinados com takes longos e continuam o clipe a partir do fim do anterior. Ainda assim,
os guias de quem trabalha com eles recomendam um movimento de câmera por trecho e aparar começo e fim de cada geração.
No open source, quem faz esse papel são os quadros-chave (A), a costura VACE (B) e a trajetória (C).

## 4. O que falta no pipeline (`moldes/colab-base/*/colab/ia1_pipeline.py`)
1. `gerar_ltx`: aceitar `"guias": [{"img": "K2", "quadro": 60, "forca": 0.7}, …]` (encadear `LTXVAddGuide`).
   Hoje `"ultimo"` força o Wan (linha ~705).
2. Comando `costura`: Wan 2.2 Fun VACE com contexto dos dois lados (`costura.json`: clipe A, clipe B, contexto, troca).
3. (Opcional) `wan_move`: trajetórias de pontos a partir de um JSON gerado por `ferramentas/trajetoria.py`.
4. Teste sugerido: o chinelo, com A e B (mesma imagem-mestra) rodando nas duas rotas, para comparar.

## Fontes
- LTX-2: quadros-chave, extensão para frente e para trás: github.com/Lightricks/LTX-Video, arxiv.org/html/2601.03233v1
- LTXVAddGuide (força 0-10; nós encadeados = várias guias): docs.comfy.org/built-in-nodes/LTXVAddGuide
- Força de guias intermediárias 0,6-0,8 (comunidade): comfy.icu/node/Difforum_LTXGuides
- Multi-shot do LTX-2.5: ltx.io/model/capabilities/multi-shot-video-generation
- Wan VACE Clip Joiner: civitai.com/models/2024299; nós VACE Prep: runcomfy.com/comfyui-nodes/ComfyUI-Wan-VACE-Prep
- Wan-Move: arxiv.org/abs/2512.08765, docs.comfy.org/tutorials/video/wan/wan-move
- LTX Motion Track IC-LoRA: docs.ltx.io/open-source-model/feature-guides/structural-control/motion-control
- Cortes escondidos e chicote: en.wikipedia.org/wiki/One-shot_film; medium.com/@Micheal-Lanham (Seedance, "Grammar of the Cut")
