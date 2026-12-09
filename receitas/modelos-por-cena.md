# Melhor modelo open source por cena (Colab) — criado em 25/11/2026

**Regra:** antes de gerar o Colab de qualquer vídeo, o Claude analisa **cena por cena** qual modelo open source
anima melhor aquela cena e grava a escolha no `cenas.json`. O Colab gera cada cena no modelo dela.
O `empacotar.py` **se recusa** a gerar o Colab se alguma cena i2v estiver sem modelo.

## Os modelos do kit (todos rodam no ComfyUI do mesmo notebook)

| `modelo` | O que é | Ponto forte | Ponto fraco | Saída |
|---|---|---|---|---|
| `wan22` | Wan 2.2 I2V 14B fp8 + LoRA lightx2v **4 passos** (Apache 2.0) | Rápido e barato (~1-2 min/clipe na A100), validado no ia1-ia5, ótimo no estilo 3D/cartoon | Erra física fina (líquido, vapor, objetos que caem/entram); perde qualidade depois de ~5 s | 480x864, 16 fps, até 121 quadros |
| `wan22` + `"ultimo"` | Wan 2.2 **primeiro + último quadro** | Transição contínua entre dois planos (validado no ia5) | — | idem |
| `wan22_hq` | Wan 2.2 I2V 14B **completo**: 20 passos, CFG 3.5, shift 8 (template oficial do ComfyUI) | Física e detalhe: líquidos, espuma, vapor, tecido, mãos, objeto escorregando/caindo | ~10x mais lento (~8-15 min/clipe, **estimativa**); por isso gera **1 take** (`--takes-hq`) | 480x864, 16 fps |
| `ltx25` | **LTX-2.5** 22B destilado int8 (Lightricks, ago/2026), duas etapas + upscaler latente | **Clipe longo (até 20 s)**, **áudio nativo** junto com o vídeo, várias tomadas num clipe, câmera e realismo | **Lip-sync validado no ia6** (modo A2V: voz pronta do ElevenLabs, `falas` com `"motor": "ltx"`; ver `receitas/realista.md`). Vícios: falante errado com vários rostos e rosto virando para a câmera (tratados com prompt + takes). Repositório "gated" (precisa de token); licença grátis só abaixo de US$ 10 mi/ano de faturamento | 576x1024, 24 fps, com áudio |
| (InfiniteTalk) | Wan 2.1 + InfiniteTalk | Lip-sync do apresentador/falas | — | comandos `doutor`/`falas` |
| `wan22_cam` | **Wan 2.2 Fun Camera** 14B (20 passos, CFG 3.5, shift 8). No `cenas.json`: `"camera": "Zoom In"` (Pan Left/Right/Up/Down, Zoom Out, Static…; lista real no `object_info`) e `"velocidade"` | **Movimento de câmera exato**, sem torcer pelo prompt (aproximação, panorâmica) | **Em teste (ia7, 30/11/2026)**; mais ~28 GB de modelos; lento como o HQ | 720x1280, 16 fps |
| `wan22_ctl` | **Wan 2.2 Fun Control** 14B + DWPose/Depth Anything (comfyui_controlnet_aux). `"controle": {"video": "x.mp4", "inicio": s, "tipo": "pose"\|"depth"}`; o vídeo vai em `controle/` no zip | **Copia a jogada de um vídeo de referência**: o corpo (pose) ou corpo + câmera (depth) a partir da NOSSA imagem | **Em teste (ia7)**; tampe com caixa preta quem não deve virar gente no controle (pose detecta todo mundo) | 720x1280, 16 fps |

Os dois caem para o `wan22_hq` se falharem (o lote não para). **Resultado no ia7:** `wan22_cam` bom; `wan22_ctl` com pose copiada DEFORMOU o corpo ao levantar (cortar o plano no começo da ação ou usar `wan22_hq` simples).

**Lições do ia7 (30/11-01/12/2026):**
- **LTX-2.5 A2V queima LEGENDAS FALSAS** na imagem (texto embaralhado) em alguns planos de fala, e escrever "no subtitles/captions" no prompt PIORA (10 de 10 takes). Conferir os quadros de toda fala do LTX; se aparecer texto, refazer no InfiniteTalk.
- **`labios` (LatentSync 1.6, ByteDance, Apache 2.0)**: novo comando do `ia1_pipeline.py` que refaz SÓ a boca de um vídeo pronto a partir da voz (`labios.json`: id, video, audio). Ambiente próprio Python 3.10 (uv) + `MPLBACKEND=Agg`; instala em ~1,5 min, ~1 min por fala na A100.
- Wan/LTX saem em "câmera lenta": nos planos sem fala, tocar a 1,15-1,3x na montagem e não pedir "slowly" no prompt.
- Montagem de referência: `projetos/<nome>/ferramentas/montar_cine.py` (cortes no movimento, sem xfade; som mixado em numpy, porque o adelay/amix do ffmpeg adiantou todo o áudio em 2,83 s). Exemplo completo: `projetos/<nome>/ferramentas/colab_cine.py`
(empacotador de cenas + falas) e `projetos/<nome>/ferramentas/montar_cine.py` (transições com som).

Ficaram de fora, de propósito: **Wan 2.5/2.6/2.7** (não têm pesos abertos; só API), **MiniMax H3** (33B, só 768p
aberto, licença restrita e pesado demais para o Colab), **HunyuanVideo 1.5** (não ganha do Wan 2.2/LTX-2.5 em nada que usamos).
Reavaliar quando sair modelo novo com pesos abertos.

## Como o Claude decide (ordem de prioridade)

`ferramentas/escolher_modelo.py` aplica estas regras ao `movimento`, à duração e aos campos da cena, e o Claude **confere a
tabela** com o roteiro na cabeça. A regra é um ponto de partida, não a palavra final.

1. Tem `"ultimo"` → **`wan22`** (1º + último quadro).
2. Tem `"som"` (som ambiente que a cena precisa: `"som": "rain on the window, distant thunder"`) → **`ltx25`**.
3. O movimento pede mais de uma tomada ("cut to", "shot 1 / shot 2") → **`ltx25`**.
4. Dura **mais de 7 s** (passa dos 121 quadros do Wan) → **`ltx25`**.
5. Tem física fina (pour, splash, drop of, foam, steam, smoke, melts, flows down, water falls, falls in slow motion,
   slides off, cloth, hair blows, hands apply/rub…) → **`wan22_hq`**.
6. Câmera elaborada (orbit, dolly, tracking, drone, FPV…) **em estilo realista** → **`ltx25`**.
7. Realismo fotográfico/UGC com mais de 5 s → **`ltx25`**.
8. O resto (personagem que vira, sorri, aponta; push-in; até ~5 s) → **`wan22`**.

> **Projeto fotorrealista com lip-sync no LTX (projetos/<nome>/ia6e3): as cenas de ação/cobertura SEM fala também vão no LTX-2.5, pelo
> modo A2V com SILÊNCIO** (plano `tipo: "acao"`, `motor: "ltx"`, `movimento` + `camera`; `empacotar.py` gera o áudio mudo).
> Validado no ia6e3 (26/11): 10 coberturas fotorrealistas com física (água espirrando, café com vapor, laser, faixa sendo
> amarrada, gente andando/abraçando, travelling e tilt) saíram boas em 2 takes, ~25 s/clipe na A100, 704×1280 — mesmo
> visual dos planos de fala e um modelo só no Colab. O caminho `cenas` + `ltx25` (I2V com áudio nativo) continua sem teste.

O que o Claude confere à mão (a regra não enxerga):
- **Falso positivo de física:** "his shoulders drop", "soap bar" (produto), "fire" no sentido de "despedir". Troque para `wan22`.
- **Física escondida:** "the cream spreads", "glitter swirls", "the box opens and the bottle pops out". Suba para `wan22_hq`.
- **Cena-chave** (gancho, transformação, final) com movimento difícil: vale `wan22_hq` mesmo curta.
- **Estilo do vídeo:** em 3D/cartoon (ia1-ia4) o Wan é o mais testado; o LTX-2.5 brilha mais no realista.
- **Custo:** se o lote passar de ~90 min de A100 (o script avisa), corte HQ/LTX onde o ganho for pequeno.
- Para travar uma escolha manual: `"modelo": "wan22_hq", "modelo_motivo": "...", "modelo_fixo": true` na cena.

## Fluxo

```
cd iaN
python ferramentas/escolher_modelo.py      # tabela + estimativa; grava "modelo" e "modelo_motivo" em cada cena
# Claude revisa a tabela, corrige com modelo_fixo e mostra ao usuário o resumo (modelos + unidades estimadas)
python ferramentas/empacotar.py            # recusa se faltar modelo; o notebook já sai com as células certas
```
No Colab: `setup` baixa **só** os modelos que o `cenas.json` pede (LTX-2.5 = ~38 GB a mais). `checar` confere os workflows
contra os nós do ComfyUI sem gastar GPU. `cenas` gera cada cena no seu modelo e registra o que rodou de verdade (modelo,
quadros, seed, tempo) em `saida/cenas/modelos_usados.txt`. **Use esse arquivo para trocar as estimativas de tempo do
`escolher_modelo.py` (MIN_CLIPE) pelos tempos medidos.**

## Acabamento "cara de Seedance" (aprovado em 30/11/2026, novela cr01) → receita completa: `receitas/acabamento-cinema.md`
Ao lado do Seedance, o Wan cru (16 fps, 480p) parecia menos fluido e amador. O usuário aprovou como **padrão de todo vídeo
com IA**. O documento acima traz também as camadas de quadros, som e emenda. Resumo da parte de vídeo:
1. **Wan 2.2 completo em 720p nativo**: `cenas --so X --modelo wan22_hq --res 720x1280 --takes 1` (com `"ultimo"` = 1º + último
   quadro). Na A100: ~11 min para 53 quadros (3,3 s).
2. **RIFE x3** (16 → 48 fps) no mesmo lote: `polir --so X_t1` (ComfyUI-Frame-Interpolation, rife47; ~1 min por clipe).
   Sai `saida/cenas/X_t1_rife.mp4`. Para polir um clipe antigo, ponha-o no zip em `polir/<nome>.mp4`.
3. **Pós local** (sem GPU): `python ferramentas/polir_local.py X_t1_rife.mp4 saida.mp4 --ref <seedance da mesma cena>.mp4`:
   48 → 24 fps com desfoque de movimento, aproximação suave + balanço de câmera na mão, cor puxada do Seedance, grão leve, 720x1280.
O Wan t1 rápido (4 passos, 480p) com o mesmo acabamento ficou atrás do HQ 720p no teste lado a lado.

## Redes de segurança (o lote nunca para por causa do LTX)
- Sem `HF_TOKEN`, download negado, nó do LTX diferente do esperado ou falha na geração: **a cena cai para o `wan22`**,
  com `AVISO` no log e o detalhe técnico em `saida/avisos.txt`.
- Os nós do LTX-2.5 são novos: antes de gerar, o pipeline lê os nós instalados (`/object_info`) e religa entradas com nome
  diferente pelo tipo; se faltar algo obrigatório, avisa e usa o Wan (sem gastar GPU com um workflow quebrado).
- Refação (`empacotar.py --so C05`): mantém o modelo da cena; dá para forçar outro com `cenas --so C05 --modelo wan22_hq --refazer`.

## LTX-2.5: liberar uma vez (usuário)
1. Entrar em huggingface.co/Lightricks/LTX-2.5 com a conta do Hugging Face e **aceitar a licença**.
2. Criar um token de leitura em huggingface.co/settings/tokens.
3. Colab pelo navegador: salvar como **segredo `HF_TOKEN`** (ícone de chave) e liberar para o notebook.
   Colab pela CLI (`colab_rodar.sh`): pôr `HF_TOKEN=...` no `.env` (fica fora do git).

## Primeira vez com o LTX-2.5 (validar antes de confiar)
> **01/12/2026 — piloto do ia8 (Pixar 3D, L4):** `wan22_hq` 720x1280 com 1º+último quadro = **8182 s (2,3 h) para 117 quadros**:
> inviável em lote, só em 1-2 planos-chave. LTX-2.5 A2V 704x1280: ~2 min/clipe (fala ou cobertura muda); InfiniteTalk 480x848:
> ~9 min/fala. No estilo Pixar o LTX deu lip-sync bom (corr 0,58-0,72) e mais expressão/câmera; vício: inventou uma 2ª pessoa
> entrando no quadro (prompt agora diz "No other person enters the frame" + 2 takes). Decisão do ia8: tudo LTX (falas e coberturas),
> Wan só nos planos com 1º+último quadro (`wan22` rápido 720p), InfiniteTalk só de reserva.

> **26/11/2026 — validado no ia6 para LIP-SYNC (A2V)**: ~30-60 s/clipe na A100, ~60-120 s na L4, 704×1280. As cenas de AÇÃO
> (`cenas` com `ltx25`, sem voz) continuam não testadas: siga o roteiro abaixo nelas.
Ainda não rodou num vídeo nosso. No 1º vídeo com cenas `ltx25`: rode `checar` logo depois do `setup`, gere só 1 cena
(`cenas --so C09 --takes 1`), compare com o Wan e registre aqui o tempo real, o uso de memória (A100 40 GB) e a qualidade.
Se não couber na A100 40 GB, use a A100 80 GB/H100 quando houver, ou mantenha `wan22`/`wan22_hq`.
