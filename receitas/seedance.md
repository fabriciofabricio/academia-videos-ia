# PADRÃO de todo vídeo no Seedance 2.5 — método do ia11 (exemplo: história estilo Pixar "Up")

> **Como ler esta receita:** ela conta como o vídeo de exemplo foi feito, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). O passo a passo resumido de cada etapa está no `CLAUDE.md` e nas skills; aqui fica o detalhe e o porquê.

> **Este é o modelo padrão de geração no Seedance desde 06/12/2026.** O ia11 (O Aristocrata, Desodorante Natural Frescor
> da Mata, comédia romântica de ~2 min, só diálogos) foi o melhor vídeo já feito no projeto. Todo vídeo novo no Seedance,
> em qualquer formato (realista, PS2, anime, VSL, diálogo, cantado), segue este método. Muda só o **bloco de estilo**
> (§8). O kit para copiar está em `moldes/seedance/` (§9).
> Para CLI, perfis e créditos, veja `receitas/seedance-cli-e-contas.md`.

Aqui está **o que funcionou na prática** e a ordem certa para acertar de primeira.

---

## 0. Resumo, método × Open Source (t7-a8) e tipos de vídeo (t7-a9)

### O que só funciona no Seedance 2.5 × o que só funciona no Open Source (Colab)
- **No Seedance 2.5 (Dreamina):** entregue os **ingredientes separados sem quadro inicial pronto**: cenário vazio (`{IMG:...}`), ficha em 3 painéis como elemento (`{EL:...}`), objetos/produto, referência de efeito e trilha-guia (`{AUD}`). Descreva **3 a 5 planos curtos por segundo** com atuação de animador e **texto 100% positivo** (nunca escreva "no green" ou "no smoke", senão o modelo desenha o que você negou). Levar quadro de cena composto do Colab para o Seedance trava os personagens e dá efeito de "foto andando".
- **No Open Source no Colab (Wan 2.2 / LTX-2.5 / InfiniteTalk):** é o oposto — você gera o **primeiro quadro já composto da cena** (e quadros de meio/fim como edição do primeiro para ações longas via `"guias"` e `"ponte"`), trabalha **1 plano curto por clipe**, acelera planos sem fala em **1,15–1,3×** na montagem, aplica **RIFE** + `polir_local.py` (`receitas/acabamento-cinema.md`) e faz **lip-sync separado** (InfiniteTalk ou LTX-2.5 A2V). Escolha o modelo por cena com `escolher_modelo.py` (`receitas/modelos-por-cena.md`).

### Tipos de vídeo quanto à imagem e ao áudio (aula t7-a9)
| Eixo | Tipo | Por que muda tudo na produção |
|---|---|---|
| **Imagem** | **Animado** (Pixar 3D, anime, PS2) | Muito mais fácil de acertar: o olho humano sabe que não é real, então perdoa e valoriza **reações exageradas** e movimentos impossíveis — foge fácil do **Uncanny Valley** (como no caso do Sonic: a versão realista caiu no vale da estranheza; ao voltar às origens animadas funcionou). |
| **Imagem** | **Realista** (live-action fotorrealista) | Exige controle rigoroso: qualquer movimento mecânico, pele plástica ou olhar vago cai no **Uncanny Valley** e denuncia IA na hora. Peça **atuação contida** (microexpressões, respiração, piscar natural, velocidade real). |
| **Áudio** | **Cantado** (Suno) | Muito mais fácil de produzir: **não exige lip-sync exato** sílaba a sílaba — os personagens apenas interpretam e exemplificam o clima da música. |
| **Áudio** | **Narrado / Novela dublada** | O mais exigente: boca precisa bater exatamente nas sílabas (**lip-sync**), **um único falante por plano** (cuidado para o personagem errado não mexer a boca nem os dois falarem juntos), além de **voz limpa de altíssima qualidade sonora** (`eleven_v4`, ruído ≤ −70 dB, banda ≥ 12,5 kHz) e **timbre compatível com a aparência/idade** do personagem. |

### Passo a passo em 6 etapas
1. **Roteiro com lógica fechada** (§1) e crítica de lógica ANTES de qualquer imagem.
2. **Vozes no Voice Design** (eleven_ttv_v3) → falas no `eleven_v4` → **trilha-guia** por take (fala + efeitos + ambiente).
3. **Imagens no ChatGPT** (§3): retrato de cada personagem → folha de 3 painéis → **cenários auditados take a take** →
   objetos reais (produto da foto do site) → referências de efeito (mancha de suor etc.).
4. **Prompt de animador** por take (`plano_takes.py`, §4): 3 a 5 planos curtos, atuação de desenho animado, cenário vivo.
5. `preparar` → **fila** (`fila.py`: um take por vez, modo humano, pausas de gente) → `conferir_take` → **folha de
   quadros** de cada take, que eu mesmo olho antes de seguir.
6. **Montagem** (`montar.py`, §6): voz original do ElevenLabs deslocada sobre o take, fundo do take sem voz (Demucs),
   ambiente, música por ato com ducking, cortes no meio do take, falas fora de quadro, cartela, legenda TikTok, −14 LUFS.

---

## 1. Roteiro (a parte que mais economiza retrabalho)
- Ficha do filme: objetivo, duração (~14 takes de 7–14 s → ~2 min), tom, e **só o que o site da marca promete**.
- Personagens com papel claro: herói (Lucas), interesse amoroso (Bia), mentor que traz o produto (Caio), "termômetro"
  cômico (Regina, a chefe).
- **Teste de lógica de cada take** (aprendido no ia11): pergunte "o personagem sabe o que o espectador sabe?".
  - Ex.: se a Bia sentisse o cheiro na reunião (T03), o "achei que você preferia espaço" (T05) não faria sentido. Quem
    reage ao cheiro é um terceiro (a chefe); o par romântico só vê o comportamento estranho.
  - Passagem de tempo sem texto na tela = **luz** (manhã fria, fim de tarde laranja, noite) e acessórios (bolsa, pasta).
  - Objetos entregues num take (café) continuam no seguinte; dedo verde no T01 → mãos limpas no T02 (dizer no prompt).
  - Cada lugar com UMA aparência; cada take num só lugar (montagem de tentativas toda no mesmo banheiro).
  - Porta "já aberta" quando alguém entra; som de entrada coerente (batidinha + "Ô, Lucas?", nunca campainha com porta aberta).
- Transições dentro da imagem (corte no movimento, match cut do gesto), nunca efeito de editor.

## 2. Vozes e trilha-guia
- Vozes criadas no **Voice Design** (só áudio limpo; nada de biblioteca) e salvas em `projetos/<nome>/audio/vozes.json`.
- Falas em `eleven_v4` com marcação de emoção → `audio/falas/<id>.wav` (−16 LUFS, sem silêncio nas pontas).
- `trilhas_guia.py`: por take, fala no tempo exato + efeitos + ambiente (fala −22, efeito −30, ambiente −38 LUFS).
  **A voz da guia é a voz do filme**: nunca troque depois (§4.9 do PROCESSO-SEEDANCE-25).

## 3. Imagens (ChatGPT, `chatgpt/chatgpt.py lote`)
Estilo "Up": formas caricatas (quadrado, círculo, triângulo), cabeças grandes, pele fosca de massinha, paleta quente de
livro de histórias (bloco `UP` em `projetos/<nome>/ferramentas/estilo_imagens.py`).
1. **Retrato** de cada personagem (meio corpo, fundo cinza) → **folha de 3 painéis** (frente/perfil/costas) usando o retrato.
   Uma ficha por roupa (Lucas no escritório ≠ Lucas em casa). Mocinha dentro do padrão de beleza.
2. **Cenários vazios 9:16**, um por lugar. **Auditoria take a take antes de qualquer vídeo**: liste o que cada take exige
   do lugar e confira na imagem. No ia11 isso faltou e custou rodadas:
   - banheiro da firma tem que ser **corporativo** e mostrar a **porta de entrada** (é nela que batem, e ela treme a cada batida);
   - a TV da reunião **ligada com o gráfico**;
   - porta do apartamento à vista e entreaberta; sofá da cor do roteiro.
3. **Produto real**: sempre gerar com a foto do site anexada (`marca/deo_1un.png`) e anexar a imagem em todo take em que aparece.
4. **Referência de efeito** quando o efeito é parte da piada. No ia11, a mancha de suor passou por 5 versões:
   - grande até a barriga → reprovada;
   - escura → "parece suja de merda";
   - fraca demais → reprovada;
   - **MANCHA5** (oval do tamanho da mão, só na axila, cor de algodão molhado) → aprovada.
   Faça a versão final como **edição** da anterior, nunca do zero.
5. Folha única com tudo (`revisao_up_tudo.jpg`) para aprovação em uma olhada.

## 4. Prompt do take (`projetos/<nome>/ferramentas/plano_takes.py`)
`take(id, título, duração, elementos, imagens, falas, regra, planos, extra, cantado_beats=None)` monta:
- **REFERENCE KEY**: `{EL:...}` para personagens e `{IMG:...}` para cenários, objetos e efeitos.
- **Áudio sem música inventada (`Production Audio:` vs `Soundtrack:`):** **nunca** escreva `"Soundtrack:"` em takes de diálogo/drama, porque essa palavra faz o Seedance compor trilha musical dramática por cima das falas. Use sempre **`Production Audio:`** (`"{AUD} is the exact dry un-scored Brazilian Portuguese boom-mic location recording... zero background music or musical score"`), mais a regra de lip-sync (só quem fala mexe a boca, sons vocais só onde estão na guia).
- **Vídeo cantado (Suno):** use **`Audio Track:`** com os **segundos exatos das frases musicais** (`Beat 1 (0.28-3.38 s), Beat 2 (3.76-6.06 s)...`), nunca apenas *"actions land on the beats"* genérico (senão o Seedance segue o piano em câmera lenta) e nunca colando versos sensíveis na cama (moderação).
- **Regra do lugar** (posições fixas na mesa, esquerda/direita por marcos físicos do cenário vazio; repetir ordem `1st/2nd/3rd` em planos médios com fundo compartilhado).
- **Planos** `[a–b s] Shot n:` com câmera, atuação e objetos. O que funcionou:
  - **texto 100% positivo:** nunca escreva `"never slow motion"`, `"slowly"`, `"never looking into the camera lens"`, `"eyes WIDE OPEN"`, `"no subtitles"` ou `"no music"` no prompt de vídeo. Escreva `"brisk true-to-life 24 fps speed"`, `"natural gentle blinks"`, `"clean borderless picture"`;
  - **Plano 1 já vivo desde 0.0 s:** nunca comece com pose estática (*"sits looking at him"*); dê micro-ações contínuas com objetos reais do cenário vazio (ventilador oscilando, cortina, copos, celular) + reação em cadeia **no mesmo plano** antes do corte;
  - **closes ancorados:** mantenha ombro desfocado do colega (OTS) ou borda da mesa/cama em primeiro plano para ninguém flutuar no vazio;
  - atuação de animador: antecipação, pose exagerada ("anda como brinquedo de corda", "pega o copo como um T-rex"), gota de suor, sorriso amarelo que treme;
  - **câmera assenta `>= 0,3 s` antes da fala** ("the camera settled") e só se mexe nos planos sem fala;
  - planos de ~1,5–4 s, 3 a 5 por geração;
  - termina com *"After the last shot holds, keep subtle natural breathing and gentle ambient life until the very end."* (positivo).
- **Efeito do fedor** (aprovado): vapor verde **contínuo e suave, como vapor de café**, só das axilas; nunca puff/jato
  ("parece que ele tá peidando pelo sovaco" foi reprovado). Depois do produto: bloco `LIMPO` (sem fumaça, camisa seca)
  e frescor = folhinhas e gotas, nunca névoa.
- **Mudou imagem ou prompt? Novo id** (u05b → u05c): o `estado.json` guarda `id@modelo`, e o upload é cacheado pelo sha. Nunca apagar take já gerado no canvas (arquive versões antigas fora da linha ativa).

## 5. Geração e conferência
```
python projetos/<nome>/ferramentas/plano_takes.py                       # -> projetos/<nome>/seedance/takes.json
python seedance/dreamina.py preparar projetos/<nome>/seedance/takes.json --ids u05c   # 1 id por chamada é o mais seguro
python projetos/<nome>/ferramentas/fila.py u05c u06c ...          # gerar_web (modo humano) -> esperar_no -> conferir_take
```
- Um take por vez, `seedance_2.5_draft` 480p, pausa aleatória de 60–150 s. Para no 1º problema (20046 ou envio não confirmado).
- `seedance/PARAR_GERACAO` trava tudo (é compartilhado com outros projetos; apague só se o usuário quiser seguir).
- **Folha de quadros de cada take**, que eu mesmo olho antes do próximo:
  `ffmpeg -i take.mp4 -vf "fps=12/DUR,scale=220:-1,tile=6x2" -frames:v 1 folha.jpg`. Confira personagem, mancha, fumaça,
  porta, TV, objeto, quem fala.
- `conferir_take` mede o atraso da voz do take contra a guia (o Seedance refaz a voz e costuma atrasar de 0,3 a 3 s).
  Isso não é defeito: a montagem corrige.
- Cortes de plano do take: `ffmpeg -i take.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null -`.

## 6. Montagem (`projetos/<nome>/ferramentas/montar.py`)
- `TAKE` (take do roteiro → take aprovado), `FIM`/`INICIO` (aparas), `CORTES` (trechos tirados do meio, ex. o close da Bia
  sentindo o cheiro), `EXTRAS` (efeitos e falas fora de quadro: batidinha + "Ô, Lucas?" no fim do T06).
- **Imagem**: hqdn3d leve, lanczos para 1080x1920, 30 fps.
- **Voz**: por fala, pareia as palavras guia × take (difflib).
  - Se o atraso é constante (variação ≤ 0,35 s): entra o **arquivo do ElevenLabs** deslocado pela mediana.
  - Senão: a voz do próprio take, isolada pelo Demucs, só naquela janela.
  - Acústica por lugar (eco curto no banheiro e no elevador).
- **Fundo**: take sem voz (Demucs `no_vocals`) a 0,75, mais ambiente do lugar a 0,10.
- **Música**: 3 temas do ElevenLabs Music (`trilha.py`), um por ato, a 0,30, com sidechain na fala.
- **Cartela** sobre o produto (claims só do site), **legenda TikTok** (até 3 palavras, a falada em amarelo, Scribe na voz),
  loudnorm −14 LUFS / TP −1,5.
- Saída em `entregas/AAAA-MM-DD_<marca>-<produto>_iaN_vX.mp4`.

## 7. Lições do ia11 (para o próximo sair melhor de primeira)
1. Roteiro: faça a **crítica de lógica** (§1) antes das imagens; foi o que mais apareceu tarde demais.
2. Audite os cenários contra a lista de exigências de cada take **antes** de gerar vídeo.
3. Referência de efeito (suor, fumaça) aprovada pelo usuário **antes** do 1º take.
4. Itere o take 1 até ficar "perfeito" e só então solte a fila: os outros herdam o molde.
5. Novo id a cada mudança; nunca reaproveite nó com prompt alterado.
6. Roupas diferentes para ocasiões diferentes = ficha nova (elemento novo), nunca só texto no prompt.
7. Prefira resolver na montagem (cortar o meio de um take, fala fora de quadro) a regerar um take aprovado.
8. **Erro 20114 / Community Guidelines** (o nó falha em ~1 min ou bloqueia pós-geração) = **filtro de conteúdo**. Além de homem perseguindo/agarrando mulher, também bloqueia **letras ou descrições de tirar roupa/camisa ou beijo em cena de cama** (mesmo mantendo o personagem vestido). Descreva gestos leves com roupa completa e sem citar versos sensíveis; o nó falho fica marcado: use id novo.
9. **Não cite o que você não quer ver (regra geral anti-viés).** `"clean, no green, no smoke"` pôs verde nos dedos (u10b); `"never slow motion"` deixou animação em câmera lenta (u01c); `"never at the camera lens"` / `"WIDE OPEN"` travaram o olhar de atores realistas (ia12); `"Soundtrack:"` fez a IA inventar música. Descreva sempre **100% em positivo**.
10. Confira cada take numa folha de quadros logo que ele baixa (as do ia11 estão em `projetos/<nome>/seedance/folha_*.jpg`).

### 7.1 Lições específicas do Fotorrealista (ia12)
1. **Cenários SEMPRE vazios nas referências (`{IMG:...}`):** nunca anexe planta baixa com gente posada nem quadro de cena pronto — trava olhares fixos na referência.
2. **Pele negra/morena natural:** nunca use `"luminous"` (dá brilho plástico de IA); use `"natural unretouched matte-satin skin with real pores and gentle realistic daylight shadows, zero glossy shine"`.
3. **Sem reflexo em vidro e com água parada:** nunca peça `"reflection in glass"` em tomada aberta (cria rosto fantasma); para piscina/lago sem ninguém dentro, peça `"completely still mirror-like water"` e zere `no_vocals` bruto na montagem para eliminar respingos de IA.
4. **Mãos livres, chão e diversidade:** copo/celular na mão externa (sem tampar roupa/decote); pegar objeto no chão com `28mm` + `"generous headroom"` + levantar girando no mesmo plano; fichas do mesmo sexo precisam de contraste forte (etnia, cabelo, barba, roupa); J-cut não deve começar fala rápida antes de ~2,2 s de caminhada.
5. **Montagem limpa:** pode preservar o áudio nativo (`--audio-orig`) e remover gaguejos de IA com cortes secos (`CORTES`) em vez de deixar a boca mexendo no mudo.

---

## 8. O que é MÉTODO (vale sempre) e o que é ESTILO (troca por formato)
**Método. Nunca muda, e é ele que deu a qualidade do ia11:**
1. Roteiro com teste de lógica (§1) e só os claims do site.
2. Voz final primeiro (Voice Design → `eleven_v4`) e trilha-guia por take (§2).
3. **Takes por REFERÊNCIA, sem quadro inicial**: personagem como elemento (`{EL:...}`), lugar, objeto e efeito como imagem
   (`{IMG:...}`). Foi o que tirou o "imagens andando" dos vídeos anteriores.
4. **3 a 5 planos curtos por geração** (1,5–4 s cada), cortes secos, câmera parada quando alguém fala.
5. **Atuação descrita como animador/diretor de atores**: antecipação, pose, reação, olhar, gesto com objeto.
6. **Cenário vivo**: objetos na mão, figurantes com tarefa, o cenário reagindo à ação.
7. Auditoria de cenários take a take e referência de efeito aprovada antes do 1º take.
8. Iterar o take 1 até "perfeito" → soltar a fila → folha de quadros de cada take → refazer só o que falhar (id novo).
9. Montagem com a voz do ElevenLabs deslocada sobre a boca, Demucs para o fundo, ambiente, música por ato com ducking,
   correções de roteiro na montagem (CORTES/EXTRAS/HOLD), legenda TikTok e −14 LUFS.

**Estilo. Só isto troca de um formato para outro:**
| Formato | Bloco de estilo das imagens (no lugar de `UP`/`UP_LUGAR` do `estilo_imagens.py`) | Atuação no prompt do take |
|---|---|---|
| Pixar "Up" (ia11) | formas caricatas, cabeça grande, massinha fosca, paleta quente de livro | cartoon: antecipação exagerada, gota de suor, "T-rex" |
| Fotorrealista (anúncio/diálogo) | foto de cinema, lente 35/50/85 mm, pele com textura real, luz motivada | contida e natural: microexpressões, olhar, respiração; nada de careta |
| PS2 / game | render de cutscene PS2 (low-poly, textura borrada, luz chapada) | poses de cutscene, gestos um pouco duros, câmera de jogo |
| Anime / 2D | cel shading, traço limpo, cores chapadas, fundos pintados | expressões de anime (gota, olhos brilhando), cortes rápidos |
| VSL / narração | o estilo escolhido + planos de "prova" (produto, antes/depois) | mesma regra; narrador entra como trilha-guia só de voz |
| Cantado | o estilo escolhido; a trilha-guia é a música | lip-sync no refrão, planos cortando no tempo da batida |

Regras que viraram padrão nos efeitos e na marca:
- Efeito "ruim" (cheiro, sujeira, calor) é um elemento gráfico contínuo e suave, com referência própria. Nunca puff/jato.
- Efeito "bom" (produto agindo) é visualmente o OPOSTO do ruim (no ia11: folhinhas e gotas, nunca névoa).
- Descreva só o positivo do que deve aparecer; não cite o que não quer ver.
- O produto sempre sai da foto real do site, anexada.

## 9. Kit para começar um vídeo novo: `moldes/seedance/`
Cópias das ferramentas do ia11 já testadas, para copiar para `projetos/<nome>/ferramentas/` e trocar o conteúdo. O passo a passo está
em `moldes/seedance/LEIA-ME.md`.
