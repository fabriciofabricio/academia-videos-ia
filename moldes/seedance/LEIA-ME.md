# Molde Seedance (método do ia11)

> Animação 3D estilo Pixar: use o molde `moldes/pixar/` (`--formato pixar`), padrão desde 24/12/2026. Este serve para os outros estilos.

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
| `auditar_prompts.py` | nada: varre o `takes.json` atrás de todo erro que já obrigou a regerar (sem SET MAP, plano sem CAMERA/IN FRAME/ACTION, frase negativa, toque no corpo, celular sem lado da tela, olhar para a lente, lugar social sem gente...) | antes de mandar ao canvas |
| `blocos_hook.py` | os blocos prontos do hook de conflito em grupo (`receitas/seedance-hook.md`) | prompt do hook |
| `trilha_unica.py` | `GLOBAL` e `SECOES`: uma composição contínua para o filme todo, com uma seção por ato (no lugar do `trilha.py`) | música |
| `mixar.py` | nada: junta diálogo e música abaixando a trilha por conversa, e mede a diferença | montagem |
| `sincronia.py`, `varrer.py` | nada: boca × voz no filme pronto; sobra de tela verde e quadro invertido | conferência |
| `folha_real.py` | nada: folha dos planos REAIS do take (detecta os cortes); revise por ela, não pelos tempos previstos | depois de cada take |
| `exemplos/` | NÃO copie: são os arquivos reais de vídeos aprovados para ler e imitar (veja `exemplos/LEIA-ME.md`) | consulta |

As falas são gravadas pelo `elevenlabs/eleven.py falas NOME`. Elas saem em `audio/falas/<id>.wav`, com o tempo de cada
palavra em `audio/palavras.json`. O `trilhas_guia.py` e o `montar.py` leem esses arquivos.

## Ordem dos comandos
```
python elevenlabs/eleven.py falas NOME && python elevenlabs/eleven.py conferir NOME
python projetos/NOME/ferramentas/trilhas_guia.py                 # audio/guia/tNN.wav
python projetos/NOME/ferramentas/estilo_imagens.py               # lotes de imagem -> python chatgpt/chatgpt.py lote ...
python projetos/NOME/ferramentas/plano_takes.py                  # seedance/takes.json
python projetos/NOME/ferramentas/auditar_prompts.py             # todo achado resolvido antes de gerar
python seedance/dreamina.py preparar projetos/NOME/seedance/takes.json --ids u01
python projetos/NOME/ferramentas/fila.py projetos/NOME/seedance/takes.json u01      # take 1 até ficar perfeito
python projetos/NOME/ferramentas/fila.py projetos/NOME/seedance/takes.json u02 u03 ...
python projetos/NOME/ferramentas/trilha.py
python projetos/NOME/ferramentas/montar.py --parcial             # prévia com os takes já prontos
python projetos/NOME/ferramentas/montar.py                       # entregas/NOME_v1.mp4
```
Conta com Ilimitado e site recusando o Chrome de automação (20046)? Gere pelo seu Chrome normal:
`python seedance/fila_uia.py projetos/NOME/seedance/takes.json projetos/NOME/seedance/fila.txt` (um id por linha).

Depois de cada take, `python projetos/NOME/ferramentas/folha_real.py <id>` (folha dos cortes reais) ou a folha de quadros, e olhe antes de seguir:
`ffmpeg -i take.mp4 -vf "fps=12/DUR,scale=220:-1,tile=6x2" -frames:v 1 folha.jpg` (troque DUR pela duração em segundos).

## O que não muda nunca
- Takes por referência, sem quadro inicial.
- A voz gravada no ElevenLabs ANTES de tudo é a voz do filme: ela vai na trilha-guia e o Seedance a recria na boca. Na montagem
  use o áudio do PRÓPRIO take (trocar pela gravação + Demucs soou comprimido) e corte o ar morto; o Seedance às vezes
  atrasa uma fala (até +4 s), então a legenda sai da transcrição do take (exemplo: `exemplos/ia13/conferir_audio.py`).
- Um take por vez, `seedance_2.5_draft` 480p.
- O produto sai da foto real do site.

## Antes de escrever qualquer prompt (obrigatório)
1. `receitas/seedance-copy.md` e `receitas/seedance-roteiros-base.md`: a copy e a estrutura das novelas-base que convertem.
2. `receitas/seedance-direcao.md`: planta do lugar (SET MAP) no take e CAMERA / IN FRAME / ACTION em todo plano; checklist §7.
3. `receitas/seedance-erros.md`: todo erro que já obrigou a regerar, com o conserto. A cada falha nova, procure ali primeiro.
4. Hook ou cena de conflito em grupo num lugar só: `receitas/seedance-hook.md` + `blocos_hook.py`.
5. Lugar social (festa, bar, café, salão, loja, rua, espera) nunca vazio: cenário `<LUGAR>_VIVO` (`FIM_LUGAR_VIVO` no
   `estilo_imagens.py`) e bloco "BACKGROUND LIFE" no prompt, com o fundo reagindo nas cenas de escândalo.
6. Rode `auditar_prompts.py` e só mande ao canvas sem achado grave.
