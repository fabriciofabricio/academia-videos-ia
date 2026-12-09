---
name: vozes
description: Vozes no Voice Design, gravação e conferência das falas, efeitos sonoros e música pelo ElevenLabs. Use nas etapas 3, 4 e 10.
---

# /vozes

Tudo passa pelo `elevenlabs/eleven.py` (rode `python elevenlabs/eleven.py ajuda` para ver os comandos).

## Vozes (etapa 3)
1. Para cada papel, escreva a descrição da voz em inglês (idade, timbre, energia, sotaque brasileiro, jeito de falar). Mostre ao
   aluno e explique: a voz é criada do zero no Voice Design; vozes prontas da biblioteca soaram amadoras.
2. `python elevenlabs/eleven.py desenhar <nome> <papel> "descrição"`: gera 3 prévias, já medidas. Só vale a marcada LIMPA
   (ruído ≤ −70 dB e banda ≥ 12,5 kHz).
3. O aluno ouve (`audio/vozes/<papel>_N.mp3`) e escolhe. `python elevenlabs/eleven.py salvar <nome> <papel> N`.
4. Aviso que vale para o filme todo: esta voz é a voz final. Trocar depois obriga a refazer as falas, a trilha-guia e os takes.

## Falas (etapa 4)
1. `python elevenlabs/eleven.py falas <nome>`: uma chamada por fala, no `eleven_v4`, com as marcações de emoção. Sai
   `audio/falas/<id>.wav` nivelada e o tempo de cada palavra em `audio/palavras.json`.
2. `python elevenlabs/eleven.py conferir <nome>`: transcreve cada fala e compara com o texto. Toda linha CONFERIR: ouvir e,
   se for o caso, ajustar a grafia em `projeto.json > pronuncia` e refazer com `--so f07 --refazer`.
3. Formatos com lip-sync no Colab (realista, ps2): `python elevenlabs/eleven.py colar <nome> --pausa 0.2 --ritmo 1.1`
   gera `audio/voz.wav` e `tempos.json`.

## Efeitos e música (etapa 10)
- `python elevenlabs/eleven.py efeito <nome> batida_porta 1.5 "three soft knocks on a wooden office door"`.
- `python elevenlabs/eleven.py musica <nome> ato1 40 "warm playful pixar score; pizzicato strings; light percussion"`.
  Uma música por ato. Ela entra baixa, abaixando sob a fala.

Para ensinar o caminho manual: o mesmo pode ser feito no site (Voice Design, Text to Speech, Sound Effects, Music) colando
o texto que você escreveu. O repositório faz em lote, mede a qualidade e salva tudo no lugar certo.
