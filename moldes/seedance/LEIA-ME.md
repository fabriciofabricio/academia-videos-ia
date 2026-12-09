# Molde Seedance (método do ia11)

Estas são as ferramentas do ia11 (O Aristocrata, desodorante natural Frescor da Mata, comédia estilo Pixar de ~2 min),
o melhor vídeo feito com o método. Elas vêm **preenchidas com o ia11** de propósito: são o exemplo que o Claude Code segue ao
adaptar para o seu roteiro. `python kit/novo.py NOME --formato seedance` copia tudo para `projetos/NOME/ferramentas/`.

Receita completa: `receitas/seedance.md`. Operação do Dreamina: `seedance/LEIA-ME.md`.

| Arquivo | O que trocar | Etapa |
|---|---|---|
| `filme.py` | `TAKES` (planos com tempo, fala, lugar `cen`, ambiente `amb`), `EFEITOS` e os lugares | roteiro e trilha-guia |
| `estilo_imagens.py` | bloco de estilo (`UP`/`UP_LUGAR`, tabela do §8 da receita), personagens, lugares e objetos | imagens |
| `trilhas_guia.py` | normalmente nada: lê o `filme.py` e as falas, e gera os efeitos que faltam | trilha-guia |
| `plano_takes.py` | `ELEMENTOS`, `IMAGENS`, blocos de estado (no ia11: `FEDOR`, `LIMPO`, `LIMPO2`) e a lista `SEQS` | prompt dos takes |
| `fila.py` | nada | geração |
| `trilha.py` | os temas da música (um por ato) | música |
| `montar.py` | `TAKE`, `ATO`, `CORTES`, `EXTRAS`, `HOLD`, `FIM`, `ECO` e a cartela (claims só do site) | montagem |

As falas são gravadas pelo `elevenlabs/eleven.py falas NOME`. Elas saem em `audio/falas/<id>.wav`, com o tempo de cada
palavra em `audio/palavras.json`. O `trilhas_guia.py` e o `montar.py` leem esses arquivos.

## Ordem dos comandos
```
python elevenlabs/eleven.py falas NOME && python elevenlabs/eleven.py conferir NOME
python projetos/NOME/ferramentas/trilhas_guia.py                 # audio/guia/tNN.wav
python projetos/NOME/ferramentas/estilo_imagens.py               # lotes de imagem -> python chatgpt/chatgpt.py lote ...
python projetos/NOME/ferramentas/plano_takes.py                  # seedance/takes.json
python seedance/dreamina.py preparar projetos/NOME/seedance/takes.json --ids u01
python projetos/NOME/ferramentas/fila.py projetos/NOME/seedance/takes.json u01      # take 1 até ficar perfeito
python projetos/NOME/ferramentas/fila.py projetos/NOME/seedance/takes.json u02 u03 ...
python projetos/NOME/ferramentas/trilha.py
python projetos/NOME/ferramentas/montar.py --parcial             # prévia com os takes já prontos
python projetos/NOME/ferramentas/montar.py                       # entregas/NOME_v1.mp4
```
Depois de cada take, faça a folha de quadros e olhe antes de seguir:
`ffmpeg -i take.mp4 -vf "fps=12/DUR,scale=220:-1,tile=6x2" -frames:v 1 folha.jpg` (troque DUR pela duração em segundos).

## O que não muda nunca
- Takes por referência, sem quadro inicial.
- A voz do ElevenLabs é a voz final, deslocada sobre a boca do take.
- Um take por vez, `seedance_2.5_draft` 480p.
- O produto sai da foto real do site.
