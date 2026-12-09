# Processo: vídeo CINEMATOGRÁFICO realista (vídeo só open source) — receita do ia7 "O Reencontro"

> **Como ler esta receita:** ela conta como o vídeo de exemplo foi feito, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). O passo a passo resumido de cada etapa está no `CLAUDE.md` e nas skills; aqui fica o detalhe e o porquê.

Validado de 30/11 a 01/12/2026 (ia7, Faciality, ~26 s; 7 rodadas de Colab até a v4). Imagens no ChatGPT, vozes e trilha no
ElevenLabs, **vídeo 100% open source** no Colab. Exemplo completo: `projetos/<nome>/` (`ferramentas/colab_cine.py`, `montar_cine.py`,
`vozes_v3.py`, `sfx.py`). Entrega: `entregas/2026-12-01_faciality-o-reencontro_ia7_v4.mp4`.
Antes de tudo: `receitas/acertar-de-primeira.md`. Modelos: `receitas/modelos-por-cena.md`.
Plano-sequência (câmera seguindo um objeto de uma pessoa a outra, sem corte): `receitas/plano-sequencia.md`.

## 1. O que faz parecer filme (cada item custou uma rodada no ia7)
| Regra | Erro que ela evita |
|---|---|
| **Transição dentro da imagem + corte no movimento/olhar.** Nada de xfade (dissolve entre rostos = fantasma; borrão, tela branca e zoom = efeito barato). Pontes: mesmo enquadramento entre planos, time-lapse gerado (Wan 1º+último quadro), som do próximo plano entrando 0,3 s antes (J-cut). Só escurecer no fim. | v1 reprovada: "todas as transições extremamente não naturais" |
| **Velocidade real:** planos sem fala a 1,15-1,5x na montagem; nunca "slowly" no prompt. | "pessoas em câmera lenta" |
| **Sem câmera falsa no polimento** (`polir_local.py --zoom 0 --balanco 0 --sem-borrao`). | balanço somado ao movimento gerado + fantasma da mistura de quadros |
| **Corte antes do erro do modelo** (ex.: Wan contorce o corpo ao levantar: cortar no começo da ação). | corpo deformado |
| **Um lugar = uma aparência**; se dois cenários parecem iguais (mesa com toalha em casa x restaurante), tire um. | "uma hora restaurante, na outra mesa de casa" |
| **Mesmo enquadramento seguido = aproxime** o segundo (`"aprox": 1.28` + nitidez). | corte "pulando" no mesmo plano |
| **Texto pequeno no topo**, nunca sobre o rosto. App na tela verde ANTES do polimento (ganha grão/cor). | "DIA" na testa; app "colado" |
| **Cor igualada por cena** (`--ref` de um plano do mesmo lugar; nunca entre lugares diferentes). | cada plano de uma cor |

## 2. Fala e lip-sync (open source)
- **InfiniteTalk** (comando `falas` sem `motor: ltx`) foi o melhor: boca 0,6-0,7 de correlação com a voz, sem texto.
- **LTX-2.5 A2V queimou legendas falsas** em vários planos (e "no subtitles" no prompt piora). Conferir os quadros; se houver texto, InfiniteTalk.
- Rosto muito inclinado (olhando para cima) = nenhum motor sincronizou: **fala em off sobre o plano de quem ouve** (técnica de cinema).
- `labios` (LatentSync 1.6) existe no pipeline para refazer boca de um vídeo pronto.
- Medir boca x voz **dentro do vídeo final** (MediaPipe x volume, só na janela da fala) e corrigir o atraso (`ATRASO_FIXO`).

## 3. Som de filme
- Vozes: **ElevenLabs v3 com marcações** (`[surprised, hesitant]`) soa natural; medir ruído e transcrever antes de usar
  (`vozes_v3.py`). Nem toda voz melhora no v3 (Rafael piorou: ruído -45 dB e palavra trocada) — comparar.
- Mixagem em numpy (o `adelay`/`amix` do ffmpeg adiantou todo o áudio em 2,83 s). Vozes normalizadas a -18 LUFS cada;
  ambientes -33 a -36 LUFS; trilha (ElevenLabs Music, sem voz) -31 LUFS com 9 dB de ducking sob as falas; foley onde há
  ação (risadas, taça, flash). Final com ganho único + limitador (o `loudnorm` dinâmico achatava a dinâmica).
- Resultado de referência: diálogo -15/-16 LUFS, trechos sem fala ~-27 LUFS, total -16,5 LUFS, pico -1,4 dBTP.

## 4. Conferência obrigatória antes de entregar
Quadros a cada 0,4 s do vídeo final; nitidez por plano (variância do Laplaciano — planos destoantes recebem nitidez);
sincronismo boca x voz no final; posição de cada fala por correlação; LUFS por trecho.
