# PADRÃO de todo vídeo no Seedance 2.5 — método do ia11 (exemplo: história estilo Pixar "Up")

> **Animação 3D estilo Pixar (desde 24/12/2026):** siga `receitas/animacao-pixar.md`, que vence esta receita onde as duas discordarem (tabela da §13 de lá): atuação contida, no máximo 3 planos por geração, sem quadro-chave. Daqui continuam valendo roteiro, vozes, montagem e CTA.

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
- Vozes criadas no **Voice Design** (só áudio limpo; nada de biblioteca) e salvas em `iaN/audio/vozes.json`.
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

## 4. Prompt do take (`projetos/<nome>/ferramentas/plano_takes.py (molde `moldes/seedance/plano_takes.py`)`)
`take(id, título, duração, elementos, imagens, falas, regra, planos, extra)` monta:
- **REFERENCE KEY**: `{EL:...}` para personagens e `{IMG:...}` para cenários, objetos e efeitos.
- **Soundtrack**: "{AUD} is the exact soundtrack… From 6.2 to 8.7 s BIA says: …", mais a regra de lip-sync (só quem fala mexe a
  boca, sons vocais só onde estão na guia).
- **Regra do lugar** (posições fixas na mesa, quem está à direita de quem; exceções escritas, ex. cadeira vazia no T11).
- **Planos** `[a–b s] Shot n:` com câmera, atuação e objetos. O que funcionou:
  - atuação de animador: antecipação, pose exagerada ("anda como brinquedo de corda", "pega o copo como um T-rex"),
    gota de suor, sorriso amarelo que treme;
  - **cenário vivo**: objetos na mão, colegas reagindo ao fundo, o cenário reage (planta murcha, ventilador tosse,
    calendário folheia, cadeira rola);
  - **câmera assenta antes da fala** ("the camera settled") e só se mexe nos planos sem fala;
  - planos de ~1,5–4 s, 3 a 5 por geração;
  - termina com "After the last shot there is no new shot…".
- **Efeito do fedor** (aprovado): vapor verde **contínuo e suave, como vapor de café**, só das axilas; nunca puff/jato
  ("parece que ele tá peidando pelo sovaco" foi reprovado). Depois do produto: bloco `LIMPO` (sem fumaça, camisa seca)
  e frescor = folhinhas e gotas, nunca névoa.
- **Mudou imagem ou prompt? Novo id** (u05b → u05c): o `estado.json` guarda `id@modelo`, e o upload é cacheado pelo sha.

## 5. Geração e conferência
```
python projetos/<nome>/ferramentas/plano_takes.py (molde `moldes/seedance/plano_takes.py`)                       # -> projetos/<nome>/seedance/up.json
python seedance/dreamina.py preparar projetos/<nome>/seedance/up.json --ids u05c   # 1 id por chamada é o mais seguro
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

## 5b. Board do Dreamina organizado (vale para TODO projeto)
O canvas é a sua mesa de trabalho: você precisa bater o olho e achar cada ficha e cada take. Layout fixo
(`seedance/board.py`; o `dreamina.py preparar` já termina organizando; à mão: `python seedance/dreamina.py organizar
<takes.json> [--ver]`, o `--ver` só mostra o que mudaria):

| Área | O que fica | Onde |
|---|---|---|
| ESQUERDA | fichas (elementos) dos personagens importantes da história, todas as roupas de um personagem juntas | 2 colunas, x = 0 e 528, de 480 em 480 para baixo |
| MEIO | takes ATIVOS, **uma cena por linha horizontal**, na ordem do filme | x = 1120 + 480·n (até 14 por linha), linhas de 720 em 720 a partir de y = 0 |
| DIREITA | fichas dos FIGURANTES (código `_FIG_`, imagem `F_FIG_*` ou `"figurante": true`) | 4 colunas a partir de x = 7856 |
| EMBAIXO | arquivo: toda versão antiga de take regerado, **nunca apagada** | a partir de y = 3800 (ou abaixo da última linha de cena), de 760 em 760 |

- Cada sequência do plano leva `"cena"` (ex.: `"HOOK festa"`, `"CLINICA"`, `"CAFE"`, `"NOIVADO"`, `"CTA"`; no molde,
  `take(..., cena="HOOK festa")`): é a linha do board. Sem o campo, vale a 1ª letra do id (h = hook, t = história,
  v = virada, c/r = CTA). Exemplo pronto: `CENA` em `moldes/seedance/exemplos/ia13/takes_ia13.py`.
- Versão nova (`seedance/nova_versao.py antigo=novo`, ou id novo no `VERSAO` do plano + `preparar`): o nó antigo desce
  para o arquivo e o novo entra na linha da cena, no lugar dele. Nó de take nunca é apagado.
- Nó gerando (running) não é movido; rode `organizar` de novo depois que ele terminar.
- Elemento novo: ficha de personagem da história vai à esquerda; figurante leva `_FIG_` no código ou ficha `F_FIG_*`, para ir à direita.

## 6. Montagem (`projetos/<nome>/ferramentas/montar.py`)
- `TAKE` (take do roteiro → take aprovado), `FIM`/`INICIO` (aparas), `CORTES` (trechos tirados do meio, ex. o close da Bia
  sentindo o cheiro), `EXTRAS` (efeitos e falas fora de quadro: batidinha + "Ô, Lucas?" no fim do T06).
- **Imagem**: delogo do selo "AI" da conta, hqdn3d leve, lanczos para 1080x1920, 30 fps.
- **Voz**: por fala, pareia as palavras guia × take (difflib).
  - Se o atraso é constante (variação ≤ 0,35 s): entra o **arquivo do ElevenLabs** deslocado pela mediana.
  - Senão: a voz do próprio take, isolada pelo Demucs, só naquela janela.
  - Acústica por lugar (eco curto no banheiro e no elevador).
- **Fundo**: take sem voz (Demucs `no_vocals`) a 0,75, mais ambiente do lugar a 0,10.
- **Música**: 3 temas do ElevenLabs Music (`trilha_ia11.py`), um por ato, a 0,30, com sidechain na fala.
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
8. **Erro 20114** (o nó falha em ~1 min, sem cobrar, `canRegenerate: true`) = **filtro de conteúdo**. No ia11, "ele se levanta
   estendendo a mão atrás dela, que vai embora" caiu 3 vezes. Reescrever a ação sem homem perseguindo/agarrando mulher
   resolveu de primeira (u05d). Tentar de novo o mesmo texto não adianta, e o nó falho fica marcado: use id novo.
9. **Não cite o que você não quer ver.** "clean, no green, no smoke" pôs verde nos dedos (u10b). Descrever só o positivo
   ("plain pink skin, crystal-clear air", bloco `LIMPO2`) resolveu (u10c).
10. Confira cada take numa folha de quadros logo que ele baixa (as do ia11 estão em `projetos/<nome>/seedance/folha_*.jpg`).

## 7b. Lições do ia12 (Fotorrealista / Drama — padrão validado no `t01g`)
Regras obrigatórias descobertas e validadas na prática no projeto fotorrealista `ia12` para sair perfeito de primeira:
1. **Cenários SEMPRE vazios nas referências (`{IMG:...}`):** **nunca** anexe foto de referência com personagens já dentro do cenário (`PLANTA_*`) nem imagem de cena posada. O Seedance copia o olhar fixo para a foto e trava a atuação. Use só o cenário vazio (`CASA_PISC`, `CAFE`, `REST`) + elementos individuais (`{EL:...}`).
2. **Proibido frase negativa com `"camera lens"` ou congelamento facial (`"WIDE OPEN"`):** nunca escreva `"never looking into the camera lens"`, `"never at the camera"` nem `"eyes WIDE OPEN and alert throughout the entire shot"`. Palavras proibidas atraem o olhar para a lente e deixam o ator engessado. Descreva **apenas o positivo**: perfil `3/4` e o alvo real do olhar (`angled in relaxed three-quarter profile facing RIGHT toward the pool and her gin glass`, `looking straight across at Camila`, `natural gentle blinks`). Olhar direto para a lente só em planos intencionais de CTA.
3. **Atuação natural e orgânica (`t01g`):** corpo/cabeça em perfil 3/4 (nunca de frente posando, nem deitado plano de costas fechando os olhos), mãos em tarefa contínua natural do cenário (girando gelo na taça, celular na mão, xícara) e movimentos sutis de ombro/respiração.
4. **Consistência de posição sem foto com gente:** trave o lado (`LEFT`/`RIGHT`) e a ordem fixa frente → fundo (`1ª`, `2ª`, `3ª`) usando **marcos físicos visíveis no cenário vazio** (ex.: porta de vidro à esquerda, mesa lateral com 2 taças à direita, bar âmbar à esquerda, mesa branca à direita) dentro do `Blocking` e em cada shot, mantendo sempre o mesmo lado da câmera em takes contínuos.
5. **Pele negra/morena natural:** nunca use `"luminous"` em descrição de pele escura (gera brilho plástico de IA). Use `"natural unretouched matte-satin skin with real pores and gentle realistic daylight shadows, zero glossy shine"`.
6. **Tempos reais e J-cut:** falas rápidas/longas não devem começar em off durante caminhada rápida antes de ~2,2 s (comprime a primeira palavra no corte). Deixe a câmera assentar `>= 0,3 s` antes da fala na tela.
7. **Diversidade nítida entre fichas:** personagens do mesmo sexo/idade precisam de contraste forte (etnia, penteado, barba/liso, roupa) para o Seedance não misturar atores na mesma cena.
8. **Ação no chão sem cortar cabeça e sem pedido de reflexo em vidro:** lente aberta (`28mm`) + `"generous headroom above head"` + ação contínua de abaixar/pegar objeto e girar para sair (não peça para o ator ficar congelado de joelhos o shot inteiro nem peça `"reflection in glass"` em tomada aberta, pois cria um rosto fantasma gigante flutuando nas árvores/parede; dê sempre ação física e micro-gesto de reação a quem está ouvindo em cena em vez de só `"stands looking hurt"`).
9. **Nunca apagar take já gerado no canvas:** toda nova versão ganha `id` novo (`t01f` → `t01g`) e as versões anteriores já geradas ficam arquivadas intactas (ex.: `y = 3800`).
10. **Áudio seco de set — ZERO trilha sonora/música gerada pela IA (para adicionar música só na montagem final):** nunca chame a faixa de `"Soundtrack:"` no prompt do Seedance (essa palavra induz a IA a compor música dramática). Use sempre `"Production Audio:"` + `"Dry un-scored on-set boom-mic location recording only (raw dialogue and physical foley, zero background music or musical score)"` no bloco de estilo e de áudio. Na montagem (`montar.py`), só misture trilha musical quando solicitado (`--com-musica`).
11. **Ordem visual repetida em todo plano com fundo compartilhado:** em planos médios/closes onde outras cadeiras aparecem atrás, repita o visual exato de quem está no meio e na ponta (`2nd = Camila in blonde messy bun and white open shirt`, `3rd = Larissa in Afro-Brazilian curls and white bikini`), posicionando pela esquerda/direita da tela e nunca puxando o olhar de quem está atrás para o lado oposto.
12. **Decupagem de cinema (análise do ia12, 11/12):** nenhum plano de diálogo com mais de ~5 s numa pessoa só.
    - ~~Fala longa continuando fora de quadro sobre a reação de quem ouve~~ **REVOGADO em 12/12 (t13e):** sem a boca na tela o Seedance inventou a voz, embolou e repetiu a frase. Fala longa = close de quem fala → plano a dois por cima do ombro de quem ouve (rosto de quem ouve escondido), a boca de quem fala SEMPRE em quadro. A reação muda de quem foi atingido vem DEPOIS da fala, em plano próprio (regra 15; catálogo 16x).
    - Depois da fala-chave, um plano curto de reação muda.
    - CTA olhando para a lente: alternar meio-close de 50 mm e close de 85 mm (punch-in) a cada 4-5 s, com um gesto por plano (polegar no volante, dedo apontando o link).
    - Espelho: **câmera no lugar do espelho, de frente para o personagem**. Nunca pedir "reflection" de rosto (espelho, vidro, aço), porque cria rosto-fantasma.
    - Reação sempre com gesto físico (aperta a bolsa, engole seco, alisa o vestido). Nunca "frozen" ou "stares".
13. **Quem fica em cena aparece em TODOS os planos (ia12 v01, 11/12):** se um plano não cita o personagem, ou pede que ele fique de costas ou que a cadeira gire para longe da câmera, o Seedance tira o personagem do resto do take (o Rafael sumiu da cadeira do barbeiro). **Vale só para quem está no MESMO lugar do quadro** (a cadeira, o vizinho de mesa, quem está de frente na conversa); ver a regra 19.
14. **Objeto de cena tem começo e fim (ia12 t07f, 11/12):** o personagem pegou o celular para se olhar, e o close seguinte do outro personagem pedia o "celular erguido" em primeiro plano. Ele ficou filmando o outro sem motivo. Regras:
    - Todo objeto que alguém pega (celular, conta, máquina, caixa) é largado **no plano em que o uso acaba**, e o prompt diz onde ele fica ("lays it face down on the table").
    - Os planos seguintes repetem esse estado ("his phone lying face down beside him, hands free").
    - Nunca descreva o objeto "erguido" ou "na mão" no plano de outra pessoa.
    - A varredura do `projetos/<nome>/ferramentas/auditar_prompts.py` aponta objeto que passa de um plano para outro na mão.
    - No blocking: "STAYS SEATED IN THAT SAME CHAIR, visible in every shot, from the first frame to the last".
    - Em cada plano, nomeie quem está em quadro, mesmo desfocado ("RAFAEL's caped shoulder in the soft left foreground").
    - Nada de girar cadeira, virar de costas ou sair de quadro no último plano, a não ser que a saída seja a intenção da cena.
15. **Quem fala, fala parado e de cara para a câmera (ia12 v01b, 11/12):** o Toninho falava enquanto pegava e ligava a máquina, e às vezes a boca parava ou a voz parecia travar. Regras:
    - A fala de um personagem fica inteira com o rosto dele em quadro. Se passar de ~5 s, corte para outro plano em que ele continua falando de frente (close → plano a dois).
    - As mãos ficam quietas durante a fala; a ação grande (ligar a máquina, levantar, entregar algo) vem antes ou depois.
    - No texto para o ElevenLabs, nada de reticências ("…"): elas viram pausa e engasgo. Use vírgula ou ponto. Depois de gravar, confira se não há buraco maior que 0,3 s entre palavras (`audio/palavras.json`).
16. **Celular mostrado a alguém vai PARA a pessoa (ia12 v01b):** "mostra o celular por cima do ombro" saiu com a tela virada para a câmera. Faça o personagem ENTREGAR o celular ("hands it to X, screen facing X"); quem recebe segura baixo, com a tela para os próprios olhos, e a câmera vê só o verso. Se a reação a um alerta importa, ela vem logo depois do toque, com tempo marcado ("at 5.80 s the phone buzzes; his eyes drop to it at once"); no v03b só "glances at it" passou sem reação nenhuma.
17. **Grupo ao fundo conversa de verdade (ia12 t12d, 11/12):** a mesa de amigos saiu posada. Três coisas faltavam:
    - **Ação de cada um, no seu ritmo.** Quem conta a história, quem ri encostado no ombro do outro, quem serve o vinho, o brinde com tempo marcado. Escreva isso por pessoa, e não "chat animatedly".
    - **Murmúrio na trilha-guia.** Ponha a conversa como efeito sonoro de mesa (`mesa_amigos`) e o brinde (`brinde_tacas`) no `filme.py`.
    - **Exceção por escrito à frase "everyone else keeps lips closed" do LIPSYNC.** As bocas do grupo se mexem livres até o momento dramático, e o silêncio cai um a um no último plano.
18. **Conversa pelo espelho = plano a dois (ia12 v01c, 11/12):** num close do barbeiro com o cliente "na beirada do quadro", o Seedance pôs as costas do próprio barbeiro no lugar do cliente. O barbeiro ficou falando para a câmera, para ninguém, e sem mexer a boca. Em barbearia, provador ou banheiro:
    - Filme as falas como plano a dois do lugar do espelho: quem está sentado na frente, nítido, e quem está de pé atrás dele.
    - Escreva que os dois conversam pelo espelho: "looks at X's face in the mirror while he talks to him, mouth clearly moving".
    - Close de uma pessoa só, apenas para reação sem fala.
19. **Close só com quem está colado na pessoa (ia12 t12e, 11/12):** o close da Vanessa sentada citava o Rafael e a Bia "na beirada do quadro" (de pé no corredor) e mais cinco amigos atrás dela. O Seedance sentou o Rafael à mesa e trocou a Vanessa de cadeira. Regras:
    - No close entram só a pessoa e o vizinho de lugar, com a cadeira dita ("CAMILA right beside her in the 2nd seat").
    - Quem está em outra parte da sala ganha plano próprio (ponto de vista: "Vanessa's point of view down the aisle: RAFAEL and BIA stand...").
    - A reação do grupo vai num plano aberto com o MESMO enquadramento e as MESMAS cadeiras do plano de abertura.
    - A varredura avisa close com mais de 3 personagens.
20. **Direção completa em todo take (ia12 t13c, 11/12):** os amigos sumiram da mesa no 1º plano e o barman fez coquetel fora do bar. Desde então todo take tem a planta do lugar (SET MAP) e cada plano tem CÂMERA / QUADRO / AÇÃO. Método: `receitas/seedance-direcao.md`; catálogo de erros: `receitas/seedance-erros.md`.

---

21. **Lições de 11/12 (ia12: r02, r06, t14b, t18, v04, c01-c04).** O detalhe está em `receitas/seedance-direcao.md`, regras 11-13, seções 4, 5a e 6:
    - um lugar por take, e cada um abre com o que só ele tem;
    - imagem de referência com a hora do dia e o ângulo de cada plano;
    - ninguém olha para a lente;
    - contato físico com os dois nomes e a roupa, e as mãos de quem está perto ocupadas;
    - portas e coisas que se movem em tempo real, com a pessoa atravessando em quadro;
    - quem já conhece o protagonista não pergunta quem ele é;
    - para consertar um take aprovado, copie o prompt gerado e troque só o erro.

22. **Hook cinematográfico (ia12 hook 2, 13/12, aprovado):** para abertura com conflito em grupo, siga `receitas/seedance-hook.md` (planta única, continuidade entre takes, blocos de luz/som/olhar/cabeça em `moldes/seedance/blocos_hook.py`).

## 7b2. Lições do ia13 (Fotorrealista feminino, 14/12)

1. **Lugar social nunca vazio** (o usuário reprovou o terraço de festa só com os 4 no sofá): cenário vazio só em lugar privado;
   lugar social = cenário editado `<LUGAR>_VIVO` (mesma geometria, figurantes com área e ação, lugares e caminhos dos
   protagonistas livres) + bloco "BACKGROUND LIFE" no prompt + o fundo reagindo nas cenas de escândalo. O auditor acusa a falta.
   *(ERROS 16ai; `moldes/seedance/exemplos/ia13/takes_ia13.py` FIGURANTES)*
2. **Toque no corpo dá 20105** mesmo leve (mão no joelho): casal sentado = braço no encosto do sofá. *(ERROS 16ah)* Câmera rente ao chão nas pernas de quem está de minivestido também deu 20105: pés e copo caindo = câmera de cima, na altura do joelho. *(ERROS 16aj)*
3. **O Seedance re-cronometra as falas** com a guia de áudio (até +4 s): a montagem usa o áudio do próprio take, corta o ar
   morto por `escolha.json` "partes" e faz a legenda pela transcrição (Scribe) do take alinhada ao roteiro
   (`moldes/seedance/exemplos/ia13/conferir_audio.py` (ou `seedance/conferir_take.py`), função `eventos_fala` de `moldes/seedance/exemplos/ia13/montar13.py`).
4. **Revisar pelos cortes REAIS**, não pelos previstos: `projetos/<nome>/ferramentas/folha_real.py <id>` (detecta os cortes e faz a folha);
   recortes do CTA usam esses tempos (`REAL` em `moldes/seedance/exemplos/ia13/cta13.py`).
5. **Plano de celular curto demais para ler a tela**: parte com velocidade em `escolha.json` (`[a, b, 0.55]`) em vez de regerar.
6. **Gerar no Chrome do usuário com ele usando o PC**: o `gerar_uia.py` espera janela sempre-por-cima (PiP) sair do canvas,
   não puxa o foco à toa, acerta o zoom e rola o canvas procurando o nó; Generate por Invoke se o ponto estiver coberto.
   Geração "canceled" sem código = alguém gerou outro nó (1 vaga no Ilimitado): refazer com id novo.

## 7b3. Lições de som, montagem e lote (ia13 a ia22, 14 a 24/12)
**Abertura**
- O quadro 0 já tem algo acontecendo. Se a imagem não prende, corte a abertura exatamente na primeira palavra da fala. Cartela de hook entra por cima, nunca antes.

**Som**
- **Uma trilha só por filme.** O Seedance inventa música em alguns takes, mesmo pedindo som seco, e ela recomeça a cada corte. Na montagem: voz do próprio take separada pelo Demucs, o
  resto do take a cerca de −10 dB e **uma composição contínua** por cima, com uma seção por ato (`trilha_unica.py`). Cada versão de hook tem duração própria, então tem composição própria.
- **A trilha abaixa por conversa, e não a cada palavra** (`mixar.py`): 13 dB durante a conversa inteira, pausas menores que 1,6 s não a deixam voltar, e a faixa de 1 a 4 kHz dela é cavada.
  Alvo: diálogo 12 a 16 dB acima da música.
- **Fala com chiado ou palavra embolada:** use a gravação bruta do ElevenLabs, sem esticar. Parta só em silêncio real (−50 dB ou menos) e ponha cada frase onde a boca a diz
  (`moldes/seedance/exemplos/ia13/remendar_fala.py`). Esticar palavra por palavra deixou o agudo metálico. Ouça a prévia antes de levar ao filme.

**Montagem**
- **Posicione som e legenda pela duração real de cada pedaço (quadros ÷ fps).** Somar as durações previstas deixou 0,44 s de atraso no fim de um filme de 30 takes. Confira com `sincronia.py`
  no começo, no meio e no fim.
- **Legenda:** bloco de 1 a 4 palavras; a palavra dita fica amarela e dá um pulo (`moldes/pixar/legenda.py`).
- **Telas verdes:** `varrer.py` acha sobra de verde no filme inteiro. O rastreio mais novo, que aguenta celular deitado, cortado pela borda e reflexo na mão, é o `moldes/pixar/rastreio.py`.
- **Correção pequena em vídeo pronto:** refaça só o trecho e grave como versão nova. Se só o som muda, troque o som e copie o vídeo (`-c:v copy`).
- **Render de mais de 10 minutos:** rode num processo separado do Claude Code. Fechar a janela já matou o mesmo render duas vezes, perto do fim.

**Geração**
- **Trecho refeito no lugar do take inteiro:** um take novo só com o plano que falhou (id terminado em `p`) custa cerca de um terço e entra no corte.
- **Figurante que aparece mais de uma vez tem ficha**, com nome próprio no prompt. Ficha refeita = código novo do elemento.
- **Elenco do tamanho do público:** em anúncio para 55+, protagonista e mentora têm a idade real, com cara de gente bem cuidada (`receitas/copy-publico-maduro.md`).

## 7c. CTA em narração (padrão desde o ia12, 11/12; referências `referencias/cta1.mp4` (vídeos de referência: fora do repositório, baixe os seus) e `cta2.mp4`)

O CTA **não** é mais o personagem falando para a lente. Ele **narra em off** o que aconteceu com ele, e as cenas mostram a vida nova.
Ninguém mexe a boca nesses takes. Nas referências, a parte final dura de 35 a 40 s e segue esta ordem:

1. **Gancho para quem assiste**, sempre no condicional: *"Eu não sei onde você tá hoje. Se [dor 1], se [dor 2], se [dor 3]. Mas se você quer [sonho], deixa eu te contar o que eu fiz."*
   As dores são as da história, ditas sem afirmar nada sobre a aparência de quem assiste.
   Na tela: o personagem já transformado, na rotina calma da manhã (cta1: a caminhonete ao amanhecer).
2. **O que mudou, em 1ª pessoa, com nomes:** *"Um mês atrás, ouvi X. Hoje o Fulano..., o Beltrano..., e a Ciclana..."*
   Na tela: **recordação montada** com trechos dos takes já gerados (`RECAP` no montar), sem gastar geração.
3. **O produto, dentro da cena e na mão dele:** nome, como funciona e o resultado concreto. A tela verde recebe o app na montagem.
4. **A oferta e a escassez:** *"Se o link ainda tá aqui embaixo, pega agora."* A cartela aparece só enquanto ele fala o preço.
5. **Fecho emocional curto** sobre a imagem de recompensa: o carro saindo para o sol, a foto na geladeira (cta2: *"Go get yourself back."*).

**Não precisa ser linear (pedido do usuário, ia12 v3):** desde o primeiro segundo do CTA, a maior parte das cenas mostra gente respeitando o protagonista e se interessando por ele:
- a vizinha segura a porta do elevador;
- o garçom abre a porta do restaurante;
- moças viram a cabeça no shopping;
- todos levantam os olhos quando ele entra no trabalho.

A história do CTA fica na voz, e a imagem é uma montagem de cenas curtas, de 1 a 3,5 s, cada uma casada com a sua frase. As cenas de produto e de recompensa entram no meio.
Faça um take curto (7 a 9 s, 3 planos) por lugar, e só um lugar por take.

Técnica:
- A narração fica na chave `vo`/`vo_ini` dos planos do `filme.py`. Ela **fica fora da trilha-guia**: o Seedance recebe só ambiente e efeitos, e o prompt diz "nobody speaks, lips closed".
- O `montar.py` põe o arquivo do ElevenLabs no tempo exato.
- A oferta não leva tema sazonal, nem Natal nem Black Friday, salvo pedido.
- Evite "não foi X, foi Y".

## 8. O que é MÉTODO (vale sempre) e o que é ESTILO (troca por formato)
**Método. Nunca muda, e é ele que deu a qualidade do ia11:**
1. Roteiro com teste de lógica (§1) e só os claims do site.
2. Voz final primeiro (Voice Design → `eleven_v4`) e trilha-guia por take (§2).
3. **Takes por REFERÊNCIA, sem quadro inicial**: personagem como elemento (`{EL:...}`), lugar, objeto e efeito como imagem
   (`{IMG:...}`). Foi o que tirou o "imagens andando" dos vídeos anteriores.
4. **3 a 5 planos curtos por geração** (1,5–4 s cada), cortes secos, câmera parada quando alguém fala.
5. **Atuação descrita como animador/diretor de atores**: antecipação, pose, reação, olhar, gesto com objeto.
6. **Cenário vivo**: objetos na mão, figurantes com tarefa, o cenário reagindo à ação. **Lugar social nunca vazio**: cenário de referência povoado (`*_VIVO`) e bloco "BACKGROUND LIFE" no prompt, com o fundo reagindo nas cenas de escândalo *(ia13 h01, ERROS 16ai)*.
7. Auditoria de cenários take a take e referência de efeito aprovada antes do 1º take.
8. Iterar o take 1 até "perfeito" → soltar a fila → folha de quadros de cada take → refazer só o que falhar (id novo).
9. Montagem com a voz do ElevenLabs deslocada sobre a boca, Demucs para o fundo, ambiente, música por ato com ducking,
   correções de roteiro na montagem (CORTES/EXTRAS/HOLD), legenda TikTok e −14 LUFS.

**Estilo. Só isto troca de um formato para outro:**
| Formato | Bloco de estilo das imagens (no lugar de `UP`/`UP_LUGAR` do `estilo_up.py`) | Atuação no prompt do take |
|---|---|---|
| Pixar "Up" (ia11) | formas caricatas, cabeça grande, massinha fosca, paleta quente de livro | cartoon: antecipação exagerada, gota de suor, "T-rex" |
| Fotorrealista (anúncio/diálogo — padrão ia12 `t01g`) | foto de cinema ARRI Alexa, lente 35/85 mm f/1.8, pele com poros reais e sem brilho plástico (`zero glossy shine`), luz motivada | perfil 3/4 olhando só para colegas/objetos/cenário (sem negativos `"camera lens"` nem `"WIDE OPEN"`), mãos em tarefa contínua, piscar e respiração naturais; olhar direto para a lente só no CTA |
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
Cópias das ferramentas do ia11 já testadas, para copiar para `iaN/ferramentas/` e trocar o conteúdo. O passo a passo está
em `moldes/seedance/LEIA-ME.md`.

- **Palavras com dois sentidos em inglês (10/12, ia12):** "cane chair" (cadeira de palhinha) pôs uma BENGALA na mão do personagem, porque cane também é bengala. Use "woven-rattan bistro chair". Antes de gerar, procure no prompt palavras que também nomeiam objetos de mão (cane, stick, bat, club, iron, pipe).
