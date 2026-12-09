# Acabamento de cinema: vídeo open source com "cara de Seedance"

Validado em 30/11/2026 na novela `cr01/seedance/` (cena S2: a porta do casamento se abre e o Lucas entra). O usuário
achou o resultado "muito melhor" e pediu que vire o **padrão para todos os vídeos com IA**. Vale para todo clipe gerado no
Colab (Wan 2.2 / LTX-2.5), sozinho ou montado ao lado de takes do Seedance.

**O problema:** ao lado do Seedance, o Wan cru parecia amador.
- Sai a **16 fps**, então o movimento é picotado.
- Sai em **480p**, então falta detalhe.
- A câmera fica parada.
- A cor é diferente da do Seedance.

**A solução tem 5 camadas.** Cada uma resolve uma parte, e no teste lado a lado só a soma das cinco chegou no nível do Seedance.

| # | Camada | Ferramenta | Custo |
|---|---|---|---|
| 1 | Quadros de início e fim certos | ChatGPT/Gemini (lote) | 2 imagens |
| 2 | Wan 2.2 **completo** em **720p nativo** com 1º + último quadro | `ia1_pipeline.py cenas` | ~11 min de A100 a cada 3 s |
| 3 | **RIFE x3**: de 16 para 48 fps | `ia1_pipeline.py polir` | ~1 min por clipe |
| 4 | Pós local: 24 fps com desfoque de movimento, câmera na mão, cor e grão | `ferramentas/polir_local.py` | segundos, sem GPU |
| 5 | Som em camadas: ambiente, ação e reação das pessoas | ElevenLabs SFX + `ferramentas/sfx_mix.py` | crédito desprezível |

As ferramentas estão nos moldes `moldes/colab-base/` (geral) e `moldes/colab-realista/` (diálogo realista e PS2). O `novo_projeto.py`
já copia tudo.

---

## 1. Quadros: o primeiro mostra o ANTES, o último mostra o DEPOIS
**O que deu errado:** a referência mostrava a porta **já aberta** com o Lucas **parado** nela. O Seedance "chegou" nessa
imagem fechando a porta, e o Lucas não andou.

**Regra:**
- Para uma ação (porta que abre, pessoa que entra, objeto que cai), o **1º quadro é o estado de ANTES**: porta fechada, ninguém no corredor.
- O **último quadro é o estado de DEPOIS, com a ação ainda em curso**: porta aberta e o Lucas já 4 passos para dentro, **no meio do passo**.
- Nunca use como referência uma imagem em que a ação já terminou e a pessoa está parada.

**No prompt da imagem:**
- Anexe a imagem aprovada do mesmo plano e escreva "the SAME wide shot ... a few seconds EARLIER / about three seconds after
  image 1", para copiar o enquadramento.
- Exemplo: `cr01/seedance/lote_porta.py`.

## 2. Wan 2.2 HQ em 720p nativo, com 1º e último quadro
No `cenas.json`, a cena tem `"ultimo": "<id do quadro final>"` e `"modelo": "wan22_hq"`. A imagem da cena tem o mesmo id da cena.

```
bash ferramentas/colab_rodar.sh "cenas --so PORTA_HQ --takes 1 --seed 5000 --res 720x1280" "polir --so PORTA_HQ_t1"
```
- `wan22_hq` é o modelo completo: 20 passos, CFG 3,5, sem a LoRA de 4 passos. Ele é mais fiel ao movimento.
- `--res 720x1280` gera em 720p nativo, sem ampliar depois. Na A100 levou 675 s para 53 quadros (3,3 s).
- **1 take basta.** Os quadros de início e fim prendem o resultado, e o HQ erra pouco.
- O Wan rápido (4 passos, 480p) com o mesmo pós (camadas 3 e 4) ficou **atrás** no teste lado a lado. Use o HQ.
- **Prompt:** descreva a ação inteira na ordem, por exemplo "starts CLOSED, then swings open... steps through... walks
  forward... the guests turn". Inclua também a câmera ("pushes slowly forward") e "Nobody speaks" se for cena sem fala.

## 3. RIFE x3: o movimento fluido
É o passo que mais muda a sensação de "vídeo profissional".
- O comando `polir` do `ia1_pipeline.py` instala o ComfyUI-Frame-Interpolation (rife47) e multiplica os quadros por 3,
  de 16 para 48 fps.
- O resultado sai em `saida/cenas/<nome>_rife.mp4`. O `colab_rodar.sh` baixa sozinho.
- Rode no **mesmo lote** da geração, como no comando acima, para não pagar outro setup de máquina.
- **Para polir um clipe que já existe** (sem gerar de novo): ponha o arquivo no zip em `polir/<nome>.mp4` e rode
  `polir --so <nome>`. Foi assim no projeto nv1 da casa.
- `--mult 2` serve para clipes de 24 fps (LTX), que passam a 48 fps.

## 4. Pós local (`ferramentas/polir_local.py`)
```
python ferramentas/polir_local.py saida/cenas/X_t1_rife.mp4 final/X.mp4 --ref <clipe vizinho aprovado>.mp4
```
O script faz quatro coisas:
- **48 para 24 fps** misturando os quadros de 2 em 2. Isso dá o desfoque de movimento de câmera de cinema; o Seedance também é 24 fps.
- **Câmera:** aproximação suave de 7% (`--zoom`) e balanço de câmera na mão (`--balanco`, 0 = tripé). O movimento é em
  subpixel, sem tremer, e a imagem é ampliada em Lanczos para 720x1280.
- **Cor:** aproxima a média e o contraste (em LAB) de um clipe de referência (`--ref`, força `--cor 0.6`). Use o clipe do
  Seedance da mesma cena ou, num vídeo só de Colab, um plano já aprovado.
- **Grão:** grão leve (`--grao 5`) e nitidez suave, em H.264 CRF 14.

## 5. Som: a cena só parece real com som
O usuário reprovou duas coisas. Primeiro, "falta os soundeffects". Depois, "o sound effect está muito alto e falta o
murmurinho das pessoas".

**Regras:**
- **Toda ação na tela tem som.** Porta: rangido. Pessoas reagindo: murmúrio crescente e um suspiro. Passos. Mais a cama de
  ambiente do lugar.
- **Posicione pelo que aparece na imagem, não pelo prompt.** Na porta, medi o brilho no centro do quadro: ela abre entre
  0,4 e 1,6 s, então o rangido entra em 0,3 s.
- **Distância:** o que está longe soa abafado e com um pouco de eco de lugar aberto (`"longe": true`).
- **Volume por loudness, bem abaixo da voz.** Os níveis aprovados estão abaixo. O trecho só de efeitos fica em ~-29 LUFS;
  a fala fica em ~-22.
- **Abaixe a plateia quando alguém fala** (`"abaixar": [t, 0.3]`).

| Camada | LUFS | Observação |
|---|---:|---|
| Ambiente do lugar (brisa, pássaros, plateia quieta) | -36 | o clipe todo, com entrada de 0,4 s |
| Ação principal longe (porta) | -31 | `longe` |
| Reação de muita gente (murmúrio que cresce) | -29 | entrada de 1 s; abaixa sob a fala |
| Reação de uma pessoa perto (suspiro) | -33 | |
| Passos longe | -42 | `longe`, com entrada e saída |

**Comandos:**
- Gerar os efeitos (ElevenLabs Sound Effects): `cr01/seedance/sfx.py`, ou o bloco `audio_extra.efeitos` do `audio_extra.py`.
  Texto em inglês, sem música e sem vozes claras.
- Mixar: `python ferramentas/sfx_mix.py camadas.json`. Exemplo em `cr01/seedance/sfx_S2.json`. No fim, o script mostra os
  LUFS do trecho de efeitos e do trecho de fala.

## 6. Emendar o Colab com Seedance: procure as FUSÕES
O Seedance às vezes **não corta seco** entre os planos de um clipe. Ele faz uma **fusão** de ~0,3 a 0,5 s, que nem sempre
cai no tempo do prompt.
- Na S2, a emenda em 2,2 s (o tempo do prompt) deixou meio segundo da porta antiga aparecendo.
- **Antes de cortar qualquer pedaço**, rode:
  ```
  python ferramentas/achar_cortes.py takes/S2_seedance_2.0.mp4
  ```
  Ele compara o histograma de cor, então a câmera na mão não engana. Mostra corte seco ou fusão, com o tempo em que o plano
  novo fica limpo. Corte depois desse tempo.
- **Fala que começa na emenda:** corte a imagem no plano limpo e puxe o áudio do mesmo clipe uns 0,3 a 0,4 s antes, como um
  corte J. A boca continua sincronizada, porque a imagem e o áudio vêm do mesmo instante do clipe original.

## Checklist (antes de entregar qualquer plano do Colab)
- [ ] O 1º quadro é o ANTES da ação, e o último é a ação em curso (ninguém parado no fim)?
- [ ] O plano foi gerado em `wan22_hq` com `--res 720x1280` (ou LTX com `--res-ltx 704x1280`)?
- [ ] Passou pelo `polir` (RIFE) no mesmo lote do Colab?
- [ ] Passou pelo `polir_local.py` com `--ref` de um clipe aprovado?
- [ ] Toda ação na tela tem som, com reação das pessoas e ambiente, nos níveis da tabela (`sfx_mix.py`)?
- [ ] Rodou o `achar_cortes.py` em cada clipe de vários planos antes de cortar?
