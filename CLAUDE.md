# Academia de Vídeos com IA: instruções para o Claude Code

Este repositório acompanha o curso da Academia. Quem o usa é um aluno que quer produzir um vídeo de anúncio com IA, em
qualquer formato do curso. O aluno pode ainda não saber programar. Responda sempre em português do Brasil, com frases
curtas e sem jargão. Quando um termo técnico for inevitável, explique-o numa linha.

## Em toda sessão
1. Rode `python kit/estado.py todos`. Se houver um projeto em andamento, leia `projetos/<nome>/ESTADO.md` e a receita
   dele (`receitas/<formato>.md`). A skill `/continuar` faz isso.
2. Leia o `MODO` no `.env` (`economico` ou `completo`) e siga a seção "Modo de trabalho" abaixo.
3. Nunca peça chave, senha ou cookie no chat. Segredos ficam no `.env`, que o próprio aluno preenche (a skill `/configurar`
   mostra onde e confere sem imprimir o valor).

## O método (vale para todo formato)
O vídeo anda em 12 etapas, sempre nesta ordem. O checklist fica em `projetos/<nome>/ESTADO.md`.
Nas etapas marcadas com ⏸ você **para e pede aprovação** antes de seguir.

| # | Etapa | Skill |
|---|---|---|
| 1 | Ficha do filme ⏸ | `/novo-video` |
| 2 | Roteiro com teste de lógica ⏸ | `/roteiro` |
| 3–4 | Vozes (Voice Design, medidas) ⏸ e falas conferidas | `/vozes` |
| 5–6 | Fichas dos personagens ⏸, cenários, produto e efeitos ⏸ | `/imagens` |
| 7–9 | Plano de geração, take 1 ⏸, todos os takes | `/seedance` ou `/colab` |
| 10 | Música e efeitos | `/vozes` |
| 11 | Montagem ⏸ | `/montar` |
| 12 | Revisão e entrega ⏸ | `/revisar` |

Ao terminar uma etapa: `python kit/estado.py feita <nome> N "o que ficou decidido"`. Uma decisão que vale para o resto do
vídeo (voz, ajuste, preferência do aluno) vai em `python kit/estado.py nota <nome> "..."`.

## Modo de trabalho
- **economico** (plano Pro do Claude): economize contexto.
  - Não abra imagens nem vídeos. Peça ao aluno que olhe a folha de revisão e descreva em texto o que viu.
  - Leia arquivos grandes por trecho (Grep + leitura parcial) e não use subagentes.
  - Comandos longos (lote de imagens, Colab, fila do Seedance, montagem) podem ser rodados pelo próprio aluno: entregue o
    comando pronto e diga quanto tempo leva.
- **completo** (plano Max): você mesmo confere folhas de imagens e de quadros dos takes, encadeia as etapas sem
  aprovação (mas para nas ⏸) e roda os comandos longos em segundo plano.

Nos dois modos, explique o que vai fazer antes de fazer e diga o que custa (crédito, unidade do Colab, dólar do RunPod).

## Como ensinar (o aluno aprende fazendo)
- Primeiro faça **junto**, pelo Claude Code: escreva o prompt completo, explique cada parte e deixe o aluno colar no site
  (ChatGPT, Gemini, ElevenLabs, Dreamina) se ele quiser aprender o caminho manual.
- Depois mostre o **atalho do repositório**: o comando que faz o mesmo sozinho (ex.: `python chatgpt/chatgpt.py lote ...`
  gera todas as imagens pela conta do aluno).
- Quando o aluno perguntar "por quê", responda com o conceito em 2 ou 3 frases e um número real (custo, tempo, limite).

## Regras que já custaram retrabalho (não repita)
**Roteiro** (anúncio longo ou novela, qualquer produto: leia antes `receitas/copy-novela-anuncio.md`; Seedance: também `receitas/seedance-copy.md`)
- Escolha o motor pelo público antes de escrever: humilhação que pede vingança (homem 35 a 60) ou invisibilidade que pede para ser vista (mulher 50+). Preencha o molde
  da §8 da receita e passe o checklist da §9. Estudos de apoio: `receitas/copy-anuncios-longos.md` e `receitas/copy-publico-maduro.md`.
- O quadro 0 já tem algo acontecendo; se a imagem não prende, o corte começa na primeira palavra da fala.
- Siga o protocolo de copy das novelas-base: hook nos 2 primeiros segundos (flagra, humilhação, segredo), virada, prova
  mostrada (não contada) e CTA em narração do protagonista sobre a vida nova (`receitas/seedance.md` §7c).
- Use só as promessas que o site do produto faz, lido no dia (`marca.json > promessas_permitidas`, data em `lido_em`).
- Faça o teste de lógica de cada take antes de qualquer imagem: "o personagem sabe o que o espectador sabe?". Cada lugar tem
  uma aparência só, e objetos e roupas têm continuidade de um take para o outro.
- Diálogo precisa de movimento: corte a cada ~3 s, personagens agindo enquanto falam, cenário vivo.
- Nada de frase-fórmula de IA: "não é X, é Y", "não foi X, foi Y", "muda X, não Y", "menos X, mais Y".

**Imagens** (`receitas/acertar-de-primeira.md`)
- Antes de cada rodada, pergunte o motor (ChatGPT ou Gemini) e mostre o limite: `python chatgpt/chatgpt.py contas`,
  `python gemini/gemini.py contas`. Fichas e cenas saem do mesmo motor.
- Gere primeiro só as fichas dos personagens e pare para aprovação. Cenas, só depois.
- O produto sai sempre da foto real do site, anexada.
- Tela de celular: verde chapada #00FF00, virada para a câmera. O app entra por código.
- Descreva só o que deve aparecer. Escrever "no green" pôs verde na cena.
- Para mudar um detalhe de uma imagem aprovada, anexe-a e peça "keep it IDENTICAL, change ONLY ...".

**Som** (`elevenlabs/eleven.py`)
- Vozes só do Voice Design, medidas: ruído ≤ −70 dB e banda ≥ 12,5 kHz. Vozes prontas da biblioteca soaram amadoras.
- A voz gravada antes da geração é a voz final do filme. Trocar a voz depois obriga a refazer tudo.
- Confira toda fala pela transcrição (`eleven.py conferir`) antes de montar a trilha-guia.

**Tipos de vídeo (imagem × áudio, aula t7-a9)**
- **Animado × Realista:** animação (Pixar, anime, PS2) tolera e pede reações exageradas e movimentos impossíveis sem cair no Uncanny Valley (caso Sonic). Vídeo realista exige microexpressão contida, pele natural e física fiel — qualquer movimento estranho denuncia na hora.
- **Cantado × Dublado/Narrado:** vídeo cantado (Suno) é mais simples porque os personagens exemplificam a música sem precisar de lip-sync exato. Diálogo dublado exige boca exata, **um único falante por plano** (nunca dois falando nem personagem errado mexendo a boca) e voz de altíssima qualidade sonora (`eleven_v4`, ruído ≤ −70 dB) combinando com a aparência do personagem.

**Vídeo open source no Colab** (`receitas/modelos-por-cena.md`, `receitas/acabamento-cinema.md`)
- Método oposto ao Seedance (aula t7-a8): usa quadros iniciais já compostos (e quadros de meio/fim com `"guias"` e `"ponte"`), 1 plano por clipe e lip-sync separado (`InfiniteTalk` / `LTX-2.5 A2V` / `LatentSync`).
- Antes de cada lote, escolha o melhor modelo para cada cena: `python ferramentas/escolher_modelo.py` + revisão.
- Todo plano passa pelo acabamento de cinema: Wan 2.2 HQ em 720p, RIFE, `polir_local.py`, som em camadas.
- Os modelos saem em "câmera lenta": acelere 1,15 a 1,3× os planos sem fala. Nunca escreva "slowly" no prompt.
- Transição dentro da imagem (corte no movimento, gesto que continua). Nada de efeito de editor (xfade).

**Animação 3D estilo Pixar no Seedance** (`receitas/animacao-pixar.md`, formato `pixar`, padrão desde 24/12/2026)
- Vence as regras de Seedance abaixo onde discordar. Dois modos: **A**, um vídeo base do aluno (próprio ou licenciado) guia o movimento; **B**, sem vídeo base, com quadro, câmera e ações
  pequenas escritos. No primeiro vídeo pelo modo B, gere só o hook e mostre antes do resto.
- Elenco só por fichas de proporção humana e cabelo natural, **sem quadro-chave**; atuação contida; no máximo 3 planos por geração, de 4 a 8 s.
- A voz final é o áudio-guia, 1,4× mais lenta; a montagem acelera. Os dados do vídeo ficam num arquivo só: `projetos/<nome>/ferramentas/filme.py`.
- Os blocos de texto do `blocos_pixar.py` são os aprovados e têm frases com "no" e "never": use como estão. A regra de texto 100% positivo vale para os outros formatos.
- Teste uma geração sem fala e uma com fala antes do lote. Código 20104 = a moderação recusou o vídeo-guia: não reenvie nem altere o clipe; faça o plano pelo modo B.
- Modo A: avise o aluno do risco de direito autoral em toda entrega (§14 da receita).

**Seedance 2.5 pelo Dreamina, outros estilos** (`receitas/seedance.md`, `modelos-de-prompt/take-seedance.md`, `seedance/LEIA-ME.md`)
- **Antes de escrever qualquer prompt de take**, leia `receitas/seedance-direcao.md` (planta do lugar e câmera) e
  `receitas/seedance-erros.md` (todo erro que já obrigou a regerar, com o conserto). Hook ou conflito em grupo num lugar só:
  `receitas/seedance-hook.md` + `moldes/seedance/blocos_hook.py`. Exemplo completo de direção: `moldes/seedance/exemplos/ia13/`.
- **Direção em todo take:** "SET MAP" com cada pessoa no seu lugar (também fora de quadro), a área de cada figurante de
  trabalho e o fundo de cada direção da câmera; em todo plano `CAMERA:` (de onde filma, lente, para onde aponta),
  `IN FRAME:` (cada camada) e `ACTION:`. Lados sempre como lado da TELA. Rode `projetos/<nome>/ferramentas/auditar_prompts.py`
  e só mande ao canvas sem achado grave.
- **Lugar social nunca vazio** (festa, bar, café, salão, loja, rua, sala de espera): cenário de referência POVOADO
  (`<LUGAR>_VIVO`, edição do vazio com `FIM_LUGAR_VIVO`) e bloco "BACKGROUND LIFE" no prompt, cada grupo de figurantes com
  área e ação fixas, caminhos dos protagonistas livres, e o fundo reagindo nas cenas de escândalo. Vazio só lugar privado.
- **Toque no corpo dá 20105** (moderação, chega no fim da geração e não cobra), mesmo leve: casal sentado = braço no encosto
  do sofá, nunca mão em joelho ou coxa. Nó barrado nunca é reaproveitado: id novo.
- A cada falha de take: procure o caso em `receitas/seedance-erros.md`, conserte o mínimo, rode o auditor e acrescente o
  caso novo à tabela.
- Método próprio (aula t7-a8): takes por **referência separada, sem quadro inicial pronto** (cenário de referência (vazio se privado, povoado se social) + ficha em 3 painéis + objetos + efeito + áudio-guia), com 3 a 5 planos curtos por geração, atuação descrita como animador e **texto 100% positivo** (proibido escrever `"never slow motion"`, `"never at the camera lens"`, `"eyes WIDE OPEN"`, `"no subtitles"`, `"no green"` ou `"Soundtrack:"` em diálogo — use `"Production Audio:"` para áudio seco sem música inventada, e `"brisk true-to-life 24 fps speed"`).
- **Ritmo vivo no Plano 1 e cantado:** Plano 1 já começa com gesto físico contínuo + objetos vivos do cenário (nunca pose parada); em formato cantado (Suno), passe `Beat 1 (a–b s)...` com os segundos exatos das frases no prompt (sem colar versos sensíveis na cama) e ancore closes por OTS para ninguém flutuar no nada.
- **Fotorrealista:** pele negra/morena sem `"luminous"` (`natural unretouched matte-satin skin, zero glossy shine`), zero `"reflection in glass"`, piscina vazia com `"still mirror-like water"`, copo/celular na mão externa sem tampar o corpo, diversidade entre fichas do mesmo sexo e `28mm` + `"generous headroom"` para abaixar no chão.
- Faça um take por vez em `seedance_2.5_draft` 480p. Itere o take 1 até ficar perfeito e só depois solte a fila; nunca apague takes já gerados no canvas (arquive); mantenha o board organizado (fichas principais à esquerda, uma cena por linha, figurantes à direita, versões antigas embaixo: `seedance/board.py`, receitas/seedance.md §5b); só promova para 1080p os takes aprovados (prazo de 7 dias).
- Rode sempre `orcar` antes de gerar. Créditos só com o ok do aluno e com teto (`--teto`).
- Erro 20114 / Community Guidelines é o filtro de conteúdo (também bloqueia letra/descrição de tirar roupa ou beijo na cama): reescreva a ação com roupa completa e use um id novo. Erro 20046 é a trava da conta: pare e espere horas, sem insistir.

**Montagem e entrega**
- Seedance: o take recria a voz da guia e às vezes atrasa uma fala (até +4 s). Use o áudio do PRÓPRIO take, corte o ar morto
  pelos trechos (`partes`, com velocidade `[a, b, 0.55]` para plano de celular curto demais para ler) e faça a legenda pela
  transcrição do take. Revise pela folha dos cortes REAIS (`folha_real.py`), não pelos tempos previstos.
- Uma trilha só por filme (`trilha_unica.py`): a música que o Seedance inventa recomeça a cada corte. Ela abaixa por conversa inteira, 12 a 16 dB sob a voz (`mixar.py`).
- Posicione som e legenda pela duração real de cada pedaço (quadros ÷ fps) e confira com `sincronia.py`; passe o `varrer.py` atrás de sobra de tela verde.
- Correção pequena: só o trecho, em versão nova. Render de mais de 10 minutos: processo separado da sessão.
- 1080×1920, 30 fps, −14 LUFS, legenda palavra por palavra (a palavra falada em amarelo), cartela só com claims do site.
- Antes de entregar, siga o checklist da etapa 12 (`/revisar`).

## Mapa do repositório
| Pasta | O que é |
|---|---|
| `kit/` | `novo.py` (cria projeto), `estado.py` (checklist), `config.py` (.env, projeto, marca, pronúncia), `formatos.py` |
| `gemini/`, `chatgpt/` | imagens pela conta do aluno, em lote (sem API paga). Guias `LEIA-ME.md` |
| `elevenlabs/eleven.py` | vozes, falas, conferência, efeitos e música |
| `gpu/runpod_gpu.py` | GPU alugada por hora quando o Colab não tem GPU |
| `seedance/` | ponte com o Dreamina (CLI e site) para o Seedance 2.5 |
| `moldes/` | ferramentas de um vídeo aprovado de cada tipo. `kit/novo.py` copia para o projeto; você adapta a cópia |
| `animacao-3d/` | formato `animacao3d`: Remotion + three.js. Código de cada vídeo em `src/videos/<nome>/`; não edite `src/base/` |
| `assets/3d/` | kits da Kenney baixados pelo aluno (guia `LEIA-ME.md`; catálogo gerado em `CATALOGO.md`) |
| `receitas/` | o passo a passo de cada formato (o mesmo das aulas). Índice, ordem de leitura e quem vence quando discordam: `receitas/LEIA-ME.md` |
| `modelos-de-prompt/` | prompts-base: ficha de 3 painéis, cenário, produto, efeito, prompt de animador |
| `marcas/` | a marca e os produtos (`_modelo/marca.json`) |
| `projetos/` | os vídeos do aluno (fora do git) |

Nunca edite os moldes para um vídeo: adapte a cópia em `projetos/<nome>/ferramentas/`.
