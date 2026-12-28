# Processo: vídeo cinematográfico com o Seedance 2.5 (Dreamina CLI)

> **PADRÃO ATUAL (06/12/2026): o método do ia11 em `receitas/seedance.md`** (kit em `moldes/seedance/`).
> Ele substitui o caminho "quadro de começo/meio + blocos de 30 s" deste documento para gerar takes. Daqui continuam
> valendo a CLI, as contas, os créditos, as travas (20046) e a receita de voz da §4.9.

Documento único de como agir para tirar do **Seedance 2.5** os vídeos mais profissionais e cinematográficos, pela CLI
`dreamina-canvas`. Junta três fontes:
- o fluxo de "filme ultrarrealista com Seedance 2.5" (vídeo de referência de 02/12/2026);
- o que a CLI realmente aceita (skill `~/.agents/skills/dreamina-canvas-cli/SKILL.md`);
- o que já aprendemos nos vídeos open source e no teste do cr01 (`receitas/acabamento-cinema.md`,
  `receitas/cinematico.md`, `cr01/seedance/`).

**A ideia central do vídeo:** a consistência não nasce na geração, nasce no **planejamento**. Quem gera clipes soltos sem
plano tem rosto e roupa mudando, e o vídeo "grita IA". A ordem é sempre:
1. ficha do filme;
2. personagens e cenários travados;
3. lista de planos;
4. blocos de até 30 s;
5. montagem.

---

## 0. Antes de tudo: conta, modelo e custo

**Conta.** A CLI guarda o login em perfis. Use um perfil por conta (o nome vai em `DREAMINA_PROFILE` no `.env`, padrão
`principal`) e a chave `"perfil"` no json do plano. Sempre gere o rascunho barato (`seedance_2.5_draft` em 480p) antes de promover takes aprovados para 1080p.

**Modelos do Seedance 2.5.** Todos fazem até **30 s por geração**, com áudio nativo.

| Modelo | Para quê | Resolução | Créditos/s (cotação de 02/12/2026, plano Maestro) |
|---|---|---|---:|
| `seedance_2.5_draft` | **Rascunho** para testar o bloco; depois promove para 1080p/4K | 480p | ~68 |
| `seedance_2.5_flash` | Rascunho bom ou plano secundário | 480p / 720p | 84 em 720p |
| `seedance_2.5` | **Final** | 720p / 1080p / 4K | 148 em 720p, 455 em 1080p |

**Referências no modo `m2v`:** até 30 imagens, 10 vídeos e 10 áudios, somando no máximo 50.

**Gasto.**
- Sempre rode `orcar` antes. Não gasta nada.
- Gere só com o ok do usuário para o teto do lote (`gerar --teto N`).
- O `dreamina.py` registra o saldo antes e depois em `seedance/gastos.csv`.
- Na primeira geração, compare o saldo antes e depois (`python seedance/dreamina.py saldo`). Sempre informe `--teto` na CLI para garantir que nenhuma geração ultrapasse o orçamento aprovado.

---

## 1. Ficha do filme (o "template mestre")

**Preencha antes de gerar qualquer coisa.** O usuário pode deixar `?` em qualquer campo, e o Claude decide.

```
FILME
- Título / marca / objetivo (anúncio, novela, VSL...):
- Duração total (s) e formato: 9:16 (Reels) | 16:9
- Gênero e tom (drama, comédia, ação, suspense...):
- Estilo visual (realista, Pixar 3D, anime...):
- Referências de filme/fotografia (ex.: "drama de prestígio, ARRI Alexa, 35/50/85 mm"):
PERSONAGENS (um bloco por personagem)
- Nome, papel na história, idade, rosto, cabelo, corpo, roupa (por cena, se mudar), jeito de agir, voz:
CENÁRIOS
- Nome, época, hora do dia, luz, clima, detalhes que não podem mudar:
HISTÓRIA
- Começo (gancho dos 2 primeiros segundos) / meio / virada / fim (CTA, se for anúncio):
- Cenas (ou "?"):
SOM
- Falas (quem diz o quê, em português), música (só na montagem), ambiente e efeitos:
```

**O Claude devolve a "leitura do filme" e espera o ok do usuário antes de qualquer gasto.** A leitura tem:
- o **DNA de estilo**: um parágrafo em inglês que vai **idêntico** em todo bloco;
- as escolhas que ele tomou nos campos com `?`;
- a lista de planos.

Exemplo de DNA de estilo (100% positivo para Seedance 2.5 — evita que negativas atraiam pele plástica, legendas falsas ou música):
> Ultra-photorealistic live-action footage shot on an ARRI Alexa 35, 35/50/85 mm lenses, shallow depth of field, motivated
> natural light, natural skin texture with visible pores (and natural unretouched matte-satin skin on brown/Black skin tones,
> zero glossy shine), subtle film grain, 24 fps brisk true-to-life motion speed, natural gentle blinking and breathing,
> candid three-quarter eyelines toward scene partners or objects. Every character keeps exactly the face, hair and outfit
> of their reference in every shot. Clean borderless picture, pure visual storytelling. Dry un-scored on-set boom-mic
> production audio only: raw dialogue voices and realistic physical foley without any background music or musical score.

---

## 2. Assets: personagens e cenários travados

**Imagens: sempre pelo ChatGPT** (`chatgpt/chatgpt.py`, decisão do usuário em 02/12/2026). O vídeo de referência usa o GPT
Image 2.5 Sunburst e o Nano Banana Pro no OpenArt. A CLI tem esses mesmos modelos, mas fica só como **reserva**, se o ChatGPT
travar e o usuário autorizar.
- Mostre o limite que sobra no ChatGPT antes de cada rodada.
- O usuário valida as fichas **antes** das cenas.
- As imagens vão para `<projeto>/seedance/imagens/`. O `dreamina.py preparar` sobe tudo para o canvas.

### 2.1 Personagem = retrato + folha de 3 painéis

1. **Retrato.** Proporção 4:5, alta qualidade. Rosto, roupa e clima da história.
2. **Folha de 3 painéis.** Proporção 16:9, com o retrato **anexado** e citado no começo do prompt ("the person in image 1").
   - Painel 1: **close do rosto**.
   - Painel 2: **corpo inteiro de frente, cortado no pescoço, sem cabeça**.
   - Painel 3: **corpo inteiro de costas**.
3. **O truque do vídeo:** na folha, o **rosto aparece uma vez só**. Várias caras do mesmo personagem (frente, 3/4, perfil)
   dão ao modelo rostos para "escolher", e ele mistura. A roupa e o corpo vêm dos painéis sem cabeça.
4. **Um elemento do Dreamina por personagem.**
   - `node create element` com `--main` = folha de 3 painéis e `--description` curta (nome, idade, roupa).
   - Não junte retrato e folha como auxiliares com rostos diferentes.
   - O `dreamina.py preparar` cria o elemento a partir de `elementos.<COD>.imagem`. Deixe `auxiliares` vazio, ou só com
     imagens **sem rosto** (ex.: um objeto que o personagem carrega).
5. **Roupa que muda de uma cena para outra** = outro elemento (`LUC` x `LUA` no cr01). Nunca peça a troca de roupa no
   prompt de vídeo.

### 2.2 Cenário = uma imagem por lugar

- A imagem do cenário fica **vazia de pessoas**, sem texto, e na **proporção do vídeo** (9:16 para Shorts).
- Para enquadramentos muito diferentes no mesmo lugar, gere 1 ou 2 vistas, mas com a **mesma luz e hora**.
- **Um lugar = uma aparência.** Se dois cenários parecem iguais, tire um, porque o modelo mistura.

### 2.3 Objeto ou produto da marca

- Imagem própria, limpa, com a cor certa. Exemplo: o sabonete d'O Aristocrata é **verde-sálvia**, ver memória.
- Entra como referência nos blocos em que aparece.

---

## 3. Lista de planos: o vídeo segue isso à risca

Antes dos prompts, monte a tabela e **confira com o usuário**. O resultado vai seguir essa lista exatamente.

| # | Tempo no bloco | Duração | Bloco | Enquadramento e câmera | Ação física | Fala (quem) | Som |
|---|---|---|---|---|---|---|---|
| 1 | 0,0-3,5 | 3,5 | B1 | close, câmera na mão empurrando | ... | — | vento, passos |

**Regras de cinema** (cada uma veio de uma reprovação):

**Câmera e corte**
- **Toda câmera tem intenção:** empurra, descobre, segue, gira, sobe. Mesmo o plano mais quieto tem um sinal de vida, como a
  respiração da câmera na mão ou uma leve paralaxe. Nada de plano 100% parado.
- **Corte no movimento ou no olhar.** Para ir de uma pessoa a outra sem corte, use o plano-sequência
  (`receitas/plano-sequencia.md` e a skill `cinematic-long-take`). Ligue os momentos com "immediately", "without stopping",
  "within the same continuous movement".
- **Mesmo enquadramento seguido = aproxime o segundo plano.** Senão o corte "pula".

**Movimento**
- **Ações físicas concretas** (abre a porta, vira, segura a mão), uma por plano. Diga também o que **não pode mudar**.
- **Velocidade real.** Nunca escreva "slowly" nem "slow motion", porque deixa a pessoa em câmera lenta. Use "true-to-life
  speed".
- **Ação com começo.** Nunca use como referência uma imagem com a ação já terminada. No cr01 a porta "voltou" a fechar.

**Enquadramento**
- **Vertical 9:16:** rostos no terço de cima, nada importante nas bordas.
- **Imagens como referência de identidade, não como quadro fixo.** No cr01, o "starts exactly on the frame" e o 2.0 Fast
  deixaram o movimento "engessado". O que destravou foi a imagem como referência, câmera na mão e ações físicas.

---

## 4. Blocos de até 30 s (um bloco = uma geração)

Agrupe os planos em **blocos de no máximo 30 s**, o teto do 2.5. Corte o bloco onde a cena muda de lugar ou de tempo.
**Cada geração, porém, fica em até ~15 s e 3 planos** (seção 4.6): bloco maior vira 2 takes com ponte.

**Estrutura fixa do prompt de cada bloco** (em inglês; falas em português entre aspas):

```
REFERENCE KEY: {EL:EVE} = EVE (main character, ...). {EL:ARN} = ARNOLD, Eve's grandfather. {EL:ACE} = ACE, the enemy.
{IMG:SELVA} = the jungle location.
Dialogue audio: {AUD} is the exact soundtrack in Brazilian Portuguese. Only EVE speaks, at ~2.0 s: "...". Lip-sync it ONLY
on Eve while her face is on screen; everyone else keeps their mouth CLOSED.
Multi-shot scene with hard cuts:
[0.0-3.5s] Shot 1: close-up of {EL:EVE} ... handheld push-in ...
[3.5-7.0s] Shot 2: ...
...
[STYLE DNA, idêntico em todos os blocos]
```

**Ordem das referências.** É o ponto que o vídeo mais insiste: errar a ordem faz o personagem trocar de papel.
- Na CLI, cada personagem entra com `{{node:<elemento>}}` **na palavra em que ele age**. O `dreamina.py` troca `{EL:COD}`
  e `{IMG:ID}` sozinho.
- Também entra no `--ref`, na mesma ordem da "reference key".
- Nome digitado ("@Eve") **não** cria vínculo.
- Depois do `preparar`, leia `node show` e confira a ordem em `generation.references[]`.

**Duração = fim do último plano + 2 s** (truque do vídeo). A folga entre planos é o que faz o bloco sair certo de primeira.
Corte a sobra na montagem. Teto: 30 s.

**Áudio.**
- **Com fala:** a voz do ElevenLabs entra como referência `{AUD}`. O `dreamina.py` cola as falas no tempo certo, a partir de
  `falas: [[ID, segundo]]`. Isso não muda o preço e garante o português exato e a voz aprovada.
- **Sem fala:** deixe o Seedance fazer o ambiente.
- **Música nunca na geração**, só na montagem.
- A CLI **não tem chave de "áudio ligado/desligado"** como o OpenArt. O Seedance sempre devolve o vídeo com som: os takes do
  cr01 vieram com áudio. Para não ter som, peça no prompt ("no music") e troque o áudio na montagem.

---

## 4.5 O arsenal: 30 imagens, 10 vídeos e 10 áudios por bloco

É aqui que o Seedance 2.5 vira câmera de cinema. Cada bloco pode levar **até 50 referências**. Use-as com uma função
cinematográfica clara, nunca para encher.

### Limites reais (especificação da CLI, conferida em 02/12)

| Tipo | Quantidade | Duração | Arquivo |
|---|---|---|---|
| Imagens | até **30** | — | 300-8192 px, até 50 MB |
| Vídeos | até **10** | cada um de 1,8 a 30,2 s; **soma de no máximo 30,2 s** | 300-6000 px, até 200 MB |
| Áudios | até **10** | cada um de 1,8 a 30,2 s; **soma de no máximo 30,2 s** | até 15 MB |
| Total | até **50** | prompt de até 15.000 caracteres | |

- O `dreamina.py preparar` confere esses limites e para com erro antes de subir qualquer coisa.
- O vídeo de referência **pode entrar na cobrança**: a especificação conta a duração de entrada até 30 s. O `orcar` mostra.
  No primeiro bloco, compare o mesmo bloco com e sem vídeo de referência.

### Imagens (até 30): identidade, lugar e composição de cada plano

| Vaga | Quantas | Função |
|---|---|---|
| Folha de cada personagem | 1 por personagem e por roupa | Identidade, com o rosto uma vez só (seção 2.1) |
| Cenário | 1 a 3 vistas do mesmo lugar, com a mesma luz e hora | Geografia do lugar e eixo da cena |
| **Quadro-chave de cada plano** | 1 por plano do bloco | **Composição:** enquadramento, lente, posição dos atores, direção do olhar |
| Objeto ou produto | 1 por objeto | Cor e forma exatas |
| Luz e cor | 0 ou 1 | Paleta e contraste do filme, gerada por nós no ChatGPT |

**Quadro-chave (storyboard):**
- Gerado no ChatGPT **com a folha dos personagens e o cenário anexados**, na proporção do vídeo.
- No prompt, entra como **referência de composição**: "Shot 3 framing and blocking follow {IMG:Q3}". Nunca como quadro
  inicial fixo, porque isso engessa o movimento.
- Mostre a ação **começando**, nunca terminada.

### Vídeos (até 10, soma de até 30 s): movimento, continuidade e atuação

1. **Ponte entre blocos: a transição perfeita.**
   - Entram os **últimos 2 a 4 s do bloco anterior**, recortados com `{"arquivo": "takes/B1.mp4", "de": 14, "ate": 17}`.
   - No prompt: "This shot continues seamlessly from the end of {VID:PONTE_B1}: same light, same positions, same lens; the
     camera keeps moving in the same direction."
   - Na montagem, corte dentro da ponte. Dá um corte invisível ou um plano contínuo de um bloco para o outro.
   - Por isso **os blocos são gerados em ordem** (seção 5).
2. **Movimento de câmera: pré-visualização no Director Stage.**
   - Para planos difíceis (órbita de 180°, grua que sobe revelando o lugar, travelling seguindo alguém, chicote de câmera),
     monte a cena no **Director Stage** com bonecos simples.
   - Anime a câmera com keyframes lineares e exporte em MP4 (`director export --type video`). Conferido: renderiza neste PC.
   - No prompt: "Camera movement, speed and framing follow {VID:CAM3}; ignore its grey mannequins and set, use the characters
     and location from the references."
   - Outra fonte: um trecho curto (3-5 s) de um take nosso ou de vídeo de referência, **usado só pelo movimento**.
3. **Atuação e tempo do gesto.** O usuário grava a ação no celular (virar-se, abraçar, bater na mesa). No prompt: "{EL:EVE}
   performs the gesture and timing of {VID:ATU1}".
4. **Estender um take bom.** O 2.5 aceita estender um vídeo de 1,8 a 30,2 s em mais 4 a 30 s. Serve quando o plano
   ficou perfeito e precisa continuar.

### Áudios (até 10, soma de até 30 s): o som dirige o corte

- **Trilha-guia do bloco, a forma preferida:**
  - É **um só arquivo** com falas do ElevenLabs, efeitos e ambiente, cada um no tempo exato do plano.
  - Entra como `{AUD}` com `Production Audio: {AUD} is the exact dry un-scored boom-mic location recording of this scene` (evite escrever `"Soundtrack:"` ou `"no music"`, pois `"Soundtrack:"` induz música dramática inventada por cima da fala).
  - Ocupa uma vaga só e respeita a soma de 30 s.
  - Faz o Seedance sincronizar a boca **e** a ação com o som: a porta abre no rangido, o corte cai na batida.
  - O `dreamina.py` monta a parte das falas (`falas: [[ID, s]]`). Efeitos e ambiente se juntam com `sfx_mix.py` antes,
    e o resultado vai como `"audio"`.
- **Áudios separados** (`{AUD:ID}`) só quando cada um tem função própria. Exemplo: uma batida de música **só como guia de
  ritmo dos cortes** ("cut on the beats of {AUD:RITMO}"), trocada na montagem. Isso ainda precisa ser testado.
- **Sem trilha-guia**, o Seedance cria o ambiente sozinho. Serve para blocos sem fala.

### Linguagem de câmera no prompt: escreva como um diretor de fotografia

**Movimentos** (sempre com motivo na história):
- `slow push-in` (tensão, revelação) e `pull-out` (solidão, revelar o lugar);
- `lateral tracking`, `steadicam follow` (seguir alguém);
- `crane up` (revelar), `arc / orbit 180°` (momento decisivo);
- `whip pan`, `rack focus` (troca de atenção), `handheld` (urgência, intimidade);
- `low angle hero shot`, `top shot`, `over-the-shoulder`, `POV`.

**Transições dentro da imagem** (as de filme, nunca as de editor):
- **match cut**: mesma forma ou movimento de um plano para o outro;
- **corte no movimento** (match on action) e **corte no olhar**;
- **chicote de câmera** que vira o próximo plano;
- **objeto passando na frente da lente** (cortina natural);
- câmera que **atravessa** porta, janela ou multidão;
- **rack focus** que leva a atenção para outro ponto;
- **corte J** (o som do próximo plano entra antes).

**Cobertura de diálogo**, como no set:
1. plano geral de estabelecimento;
2. plano e contraplano por cima do ombro, **sem cruzar o eixo de 180°**;
3. close na reação;
4. inserto (mãos, objeto).

**Ritmo e luz**
- Ritmo: gancho nos 2 primeiros segundos. Planos de 1,5 a 3 s na ação e de 3 a 6 s na emoção.
- Luz motivada: janela, abajur, pôr do sol. Diga a fonte ("warm practical lamp on the left, cold window light from behind").

**Sempre:** "hard cut" entre planos do mesmo bloco, quando o corte é seco, e "true-to-life speed".

---

## 4.6 Lições de dois tutoriais do Dan Keeft (03/12): o que muda nesta receita

Fonte: dois vídeos dele (realismo no Seedance 2.5; Claude + previz em three.js). O que vale para nós, por ordem de impacto:

1. **Geração curta: até ~15 s e até 3 planos.** Num take de 30 s dele, por volta dos 18 s a câmera mudou de cena e o Seedance
   se perdeu. Os nossos blocos de 18 a 28 s, com 5 a 7 planos, estão nessa zona de erro, e o B01 v1 do ia10 falhou nela
   (lip-sync da 1ª palavra, cortes picotados, ação inventada).
   - Regra nova: cada bloco vira 2 takes (`take` no plano) com ponte de vídeo entre eles. O custo por segundo não muda.
   - O corte entre os takes cai num plano que esconde a emenda: alguém cruzando na frente da lente, um corte no olhar ou um
     inserto.
2. **Previz em bloco (pilares e caixas), nunca detalhada.** Referência 3D detalhada (three.js ou Blender) estragou os takes
   dele. O Seedance só aproveita da previz o **movimento da câmera e a posição das coisas**; quem preenche o detalhe é ele.
   - Uma previz por take: pilares do tamanho das pessoas, caixas para mesa e porta, câmera animada.
   - Render em MP4 9:16 entra como `{VID:CAMn}`, com a frase da seção 4.5.
   - Ferramenta: o Director Stage, que já foi conferido, ou uma cena three.js gerada a partir da lista de planos.
     Para o three.js: `seedance/previz.py` (pilares, câmera na mão, passo do operador); o exemplo é
     `projetos/<nome>/ferramentas/previz_b01.py`.
   - **Custo, medido em 03/12: o vídeo de referência é cobrado como vídeo gerado.** Um take de 13 s com previz de 13 s custou
     o dobro: 1.768 créditos no rascunho e 3.848 em 720p. Use previz só nos planos de câmera difícil (recorte curto), não no
     take inteiro. Ponte de vídeo também conta.
3. **Câmera de operador humano, reagindo à cena.** É o que separa o filmado do gerado. Use **um ou dois** recursos por plano,
   sempre com motivo:
   - `handheld` com micro-tremor que **reage** à ação;
   - operador **andando de costas**, com o passo irregular visível;
   - alguém **atravessando na frente da lente** (bloqueio do quadro), que também serve de cortina para o corte;
   - **chicote** até uma reação inesperada;
   - **crash zoom**, só em batida de comédia;
   - **ajuste de exposição**, ao passar de dentro para fora;
   - **foco que procura**, ou rack focus;
   - plano **voyeur**: através de vidro ou porta entreaberta, como se ninguém devesse ver.
4. **Prompt na ordem CTLT** (quadros-chave e cada plano do bloco):
   - **C**âmera: lente em mm, enquadramento, movimento;
   - **T**om: a emoção da batida;
   - quem, o quê e onde;
   - **L**uz: fonte motivada;
   - **T**extura: pele com poro, tecido, grão de película, leve halação.
   - A imperfeição deixa a imagem mais real: compressão, foco que escapa, exposição que corrige. Peça isso no STYLE DNA e
     proíba o visual "plástico".
5. **Rascunho 480p para iterar, promoção só do aprovado** (já era a seção 5; ele confirma que o draft sai muito parecido com o
   final).
   - A promoção vai para 1080p ou 4K; não existe 720p.
   - Antes de adotar no filme inteiro, meça o preço da promoção no 1º rascunho aprovado e compare com 720p direto
     (148 créd./s).
6. **Contraste puxa atenção (gancho).** Escala do Dan para o gancho e a thumb:
   - 0: personagem no lugar dele;
   - 1: situação inesperada;
   - 2: situação inesperada e estilo inesperado;
   - 3: situação inesperada e **sentimento**.
7. **Outro ângulo de um take pronto.** Mapeie um take aprovado em pilares, reposicione a câmera (por exemplo, o contraplano
   do diálogo) e gere de novo com a previz. Serve para ganhar cobertura de montagem sem reescrever a cena.

8. **Análise do B01 em 720p (ia10, 03/12): falha de fala e de corpo, e como evitar.**
   - **O Seedance REFAZ a voz a partir da trilha-guia**, não copia. Quando o personagem fala no meio de uma ação cheia
     (ajeitar a gola, levantar, puxar a cadeira), a fala atrasa ~0,8 s e um trecho se repete para encher o plano
     ("câmera de celular" saiu duas vezes).
     - O personagem faz o movimento grande antes ou depois da fala.
     - Cada fala vai com janela "From X to Y s" e com a regra "spoken exactly ONCE, never repeat, stretch or add words".
   - **Primeira palavra sem boca** quando o rosto está pequeno (corpo inteiro) ou ainda andando.
     - Quem abre o take fala com enquadramento do peito para cima.
     - A fala começa a 1,6–1,8 s do corte, depois que a pessoa parou.
   - **Cabeça que "cresce"**: a câmera baixa se aproximando enquanto a pessoa levanta. Use um plano médio estável que já caiba
     a pessoa em pé, sem push-in nesse momento. O STYLE DNA pede "consistent body proportions".
   - **O corpo segue o quadro-chave, não a ficha**: o quadro saiu mais magro e o Diego gordinho virou magro. O corpo vai
     escrito na referência do quadro e na REFERENCE KEY do prompt ("chubby... never slimmer").
   - **Fala longa demais para um plano**: corte na pausa natural. A 2ª parte entra no plano seguinte, com a pessoa de costas
     (sem boca), enquanto o outro reage.
   - **Conferência automática da fala**: `python seedance/conferir_take.py <plano> <id> <modelo>`. Ela transcreve o take e a
     trilha-guia e aponta palavra repetida, palavra faltando e atraso acima de 0,5 s. Rode em todo take antes de mostrar.

9. **Lições de operação (ia10, 03/12), que custaram ~5.900 créditos:**
   - **Envio pelo site: nunca reenviar sem olhar o nó.** O recurso novo pode levar mais de 8 s para aparecer. Concluir "não
     gerou" cedo e clicar de novo cobra duas vezes.
     - O `gerar_web.py` espera o botão "Generate" habilitar e o recurso aparecer (até 2 min), e imprime `CLIQUEI-GENERATE`.
     - O `rodar_cadeias.py` só reenvia se esse clique não aconteceu.
     - Na dúvida: `node show` e contar os recursos de vídeo.
   - **Modo humano no site (06/12, `seedance/humano.py`)**: o `gerar_web.py` e o `movimentos_web.py` clicam como gente.
     - O mouse anda em curva, com tremor e velocidade de Fitts, às vezes passa do alvo e corrige, para sobre o botão e segura o
       clique por 60-140 ms. As esperas têm pequenos movimentos, e há 1,5 a 4 min entre um take e outro na mesma fila.
     - Os eventos vão pelo protocolo do Chrome (isTrusted na página), sem mexer no cursor do Windows. `--sem-humano` volta ao
       clique direto.
     - **Aba de trás = 2 quadros/s** e cada evento de mouse espera um quadro (55 s por clique). `H.aba_propria` abre o canvas
       numa **janela própria** (60 quadros/s) quando a aba está lenta. Janela minimizada ou coberta também fica lenta.
     - Seleção de texto por arrasto só quando as duas pontas são do editor; o editor do nó passa da tela e fica atrás de outra
       camada do canvas (um clique ali fecha o painel). Senão, seleção por Range.
     - **Alvo fora da tela**: painel do nó alto (prompt longo) deixa o Generate abaixo da tela (y=1192 numa tela de 826; o
       1º envio do t02 clicou no vazio, sem cobrar). O `scroll_into_view` não move o React Flow, então o `H.clicar` leva o
       mouse a um ponto vazio do canvas e gira a rodinha até o alvo aparecer. Se ainda estiver fora, ele **não clica**.
     - O modo humano não muda as regras da conta: 1 geração por vez; trava 20046 = parar e esperar horas.
     - O Obscura (navegador headless em Rust) foi testado e **não serve**: entra na conta, mas o canvas quebra
       (`CanvasPattern.setTransform` e WebGL ausentes).
   - **Cache de áudio preso ao nome do arquivo = fala antiga na trilha-guia.** Toda cópia em cache confere a data da origem.
     Depois de regravar uma fala, transcreva a trilha-guia antes de gerar.
   - **Regra automática de tempo** (`planos_leva23.py`): a 1ª fala de cada take entra ≥1,0 s depois do corte; nos demais
     planos, ≥0,35 s.
   - **Música no ElevenLabs:** cada seção vai até 120 s.

Fora da receita:
- **Dividir um 4K em quatro ângulos de 1080p.** O próprio Dan diz que falha em cena complexa.
- **Refazer o 480p no Kling 4K.** Não temos o Kling, e o resultado fica abaixo do 2.5.
- **Testar vários modelos de imagem.** Nossa regra é só ChatGPT; o Gemini fica como reserva se um quadro sair "plástico".

## 4.7 Lições da revisão do ia10 (lista 3 do usuário, 04/12): o que deu errado, por quê e como consertar

O usuário assistiu ao v2 de ~8 min e marcou 22 problemas por minutagem. Quase todos têm a mesma raiz: **o prompt descrevia a
ação, mas nenhuma imagem mostrava o que deveria acontecer ao longo do plano.** As correções abaixo valem para todo vídeo novo.

### A regra principal: quadros de COMEÇO e de MEIO em cada plano

- **Erro:** cenas guiadas só por personagem + cenário (e um quadro do começo, às vezes nenhum). O Seedance inventou o meio:
  sentou quem devia estar em pé, trocou os lados, esvaziou o fundo, apoiou o celular, olhou para a câmera.
- **Por quê:** o modelo segue as imagens mais que o texto. Sem imagem do momento-chave, ele escolhe o caminho mais "fácil".
  Pior: quadro velho que contradiz o texto novo vence o texto (o quintal vazio dos quadros da churrascaria apareceu em todos
  os takes, mesmo com o prompt pedindo festa cheia).
- **Conserto (pedido do usuário):** para cada plano, o quadro do **começo** (`a`) e, se o plano tem mais de 4 s ou tem ação,
  quadros do **meio** (`b`) e do **fim** (`c`), todos no ChatGPT, com as correções já desenhadas. No prompt:
  "The shot starts as in {IMG:a}, midway it reaches {IMG:b}, and later {IMG:c}", e na REFERENCE KEY: "frames in time order:
  follow them for framing, screen positions and how the action and camera progress; animate naturally between them".
  Ferramentas: `projetos/<nome>/ferramentas/quadros_lista3.py` (lote + mapa `quadros_lista3.json`) e `plano_seedance.py` (função `q3`).
- **Regra:** quando o texto de um plano muda, o quadro dele é refeito **antes** de gerar. Quadro desatualizado fora do prompt
  é melhor que quadro errado dentro.

### Lista 4 do usuário (05/12, revisão da v2): os erros vieram das imagens de contexto

| Erro visto | Take | Causa | Regra para não repetir |
|---|---|---|---|
| A mesa muda de lugar quando eles levantam para o aperto de mão | b12_t3 | os quadros `a`, `b` e `c` do plano foram gerados **cada um do zero**: o ChatGPT redesenhou a sala em cada um e o Seedance seguiu | **o quadro `b` é uma EDIÇÃO do `a`, e o `c` do `b`** (anexo 1 = quadro anterior; "keep EVERYTHING, CHANGE ONLY: ..."). Ferramenta: `quadros_lista4.py`, função `editar()` |
| O cabelo do Diego muda no meio do mesmo plano | b08b_t2 | mesma causa: o close do começo e o do meio, gerados separados, com cabelos diferentes | idem. Em plano que é só aproximação da câmera (push-in), o quadro do meio só pode ser edição do primeiro (ou não existir) |
| Risada "aha aha" que parece voz duplicada | b07_t2 | o texto pedia "Marcos laughs once", mas **não havia risada no áudio-guia**: o Seedance inventou uma copiando a voz | som de voz (risada, suspiro) **só se estiver no áudio-guia**. Se a cena precisa de risada, gere a risada na fala do ElevenLabs; senão escreva "smiles with his mouth closed, no laugh sound". Regra global no prompt de todo take |
| O Marcos só sorri e não mexe a boca enquanto a voz dele toca | b07_t1 | a fala começava **durante** o giro de câmera de 180° e o texto pedia "wide surprised smile": o modelo escolheu o sorriso e não fez a boca acompanhar a fala | quem fala: "mouth visibly forms every word, even while smiling"; câmera que gira em volta de quem fala **termina e assenta antes da fala**; o quadro desse momento mostra a **boca aberta formando a palavra** |
| A câmera chega numa porta fechada e a transição para o banheiro fica ruim | b04_t2 | o texto só dizia "finds Diego at the bathroom mirror"; não disse que a porta já estava aberta | passagem entre cômodos: a porta **já está aberta** (e nunca abre/fecha em cena), o próximo espaço e o personagem **já aparecem pela porta**, com um quadro desse momento antes de a câmera atravessar |

> **Atualizado na lista 6:** a porta aberta sem uma imagem com os dois espaços juntos gerou dois banheiros diferentes no mesmo plano. Vale a regra da lista 6.

Também entrou no prompt de **todo** take (`plano_seedance.py`): "dentro de um plano o cenário nunca muda (móveis no
mesmo lugar) e cada personagem mantém cabelo, rosto e roupa do primeiro ao último quadro".

### Lista 5 do usuário (05/12, mesma revisão): planos inventados no fim, luz, som que corta

| Erro visto | Take | Causa | Conserto / regra |
|---|---|---|---|
| O garçom muda de lugar entre os quadros | b02_t2 | quadro do meio gerado do zero | edição do quadro anterior + "he never changes place" no texto |
| A luz da calçada muda muito no mesmo plano | b02_t2 | quadro do meio do zero **e** luz do bloco ambígua ("warm inside, cold blue outside" numa cena na rua) | edição do quadro anterior com "LIGHT IS IDENTICAL"; luz escrita **por plano** quando o lugar muda ("the light never changes during the shot") |
| Foto pisca no fim do take | b10a_t2 | o take era gerado com **2 s a mais** que os planos e o Seedance enche a sobra com um **plano inventado** | sobra caiu para **1 s** (`plano_seedance.py` e `trilhas_guia.py`), e o fim diz "NO new shot: the same last shot simply continues (no cut, no new angle, no sudden zoom, no photo, nobody stands up)". Na montagem, `saltos()` acha o plano novo pela estrutura da imagem e o take acaba antes |
| Barbeiro e cliente trocam de lado no fim | b15a_t3 | idem (plano inventado aos 4,57 s) | idem, cortado automaticamente |
| "Jumpscare": close rápido no rosto antes do corte | b15b_t1 | o plano termina com "a real one-second pause" num **push-in contínuo**: o Seedance acelerou o zoom na pausa | pausa no fim = câmera **parada** no mesmo enquadramento; aqui, `FIM_MAX` corta antes do zoom |
| Diego levanta e encara a câmera, mas no bloco seguinte está sentado | b14_t3 | o plano ("turns to face the camera") não dizia a **postura**, nem que o bloco seguinte começa sentado na cadeira | toda virada de personagem diz a postura ("stays seated in the barber chair"); conferir a postura com o 1º plano do bloco seguinte. Aqui o take saiu (`PULAR`) |
| A campainha corta seco na troca de cena | b04_t2 → b05_t1 | o som do take acabava junto com a imagem | som que atravessa o corte (L-cut): `SOM_PASSA` mixa o fim do som do take por cima do começo da cena seguinte, com fade |

**Detector de cortes:** o `achar_cortes.py` compara só a **cor**: não vê um close da mesma pessoa no mesmo lugar. O
`saltos()` do `montar.py` compara a **estrutura** (diferença de quadros em cinza) e só trata como inventado o salto que
vem **depois dos cortes planejados** do take e **depois da última palavra do roteiro** (nunca corta fala). Sequências de
detalhe ("detail shots", "montage") ficam fora.

### Lista 6 do usuário (05/12, revisão da v3): dois banheiros diferentes no mesmo plano

| Erro visto | Take | Causa | Regra para não repetir |
|---|---|---|---|
| A câmera mostra a porta aberta de um banheiro (azulejo azul, porta branca) sem o Diego e depois "transiciona" para **outro** banheiro (mármore, bancada de madeira, batente escuro) com ele dentro | b04_t2 (1:31 a 1:36 da v3) | o quadro do começo (`Q3_B04_3a`) foi gerado do zero só com a **sala** anexada: o ChatGPT **inventou** um banheiro no fundo. Os quadros seguintes (`Q3_B04_3b`, `Q_B04_3`) usavam a ficha do banheiro de verdade (`CEN_APTO_BANH`). O mesmo lugar ficou desenhado de dois jeitos dentro de um plano contínuo e o Seedance resolveu com uma transição. Pior: a sala e o banheiro nunca foram desenhados **juntos**, então não existia uma geometria real ligando os dois | (1) **Todo lugar que aparece num quadro, mesmo no fundo ou por uma porta, leva a ficha dele anexada** e o texto descreve o que se vê dele (cor do batente, azulejo). (2) Em plano contínuo, o quadro seguinte é **edição** do anterior (`editar()`), nunca `novo()`, mesmo quando a câmera anda. (3) Câmera que atravessa de um cenário para outro **só** se existir uma imagem-mãe com os dois espaços juntos (sala com o corredor e o banheiro certo ao fundo, feita como edição que já anexa a ficha do banheiro). Sem isso, **não faça o trajeto contínuo**: corte no movimento (plano da sala → corte → plano dentro do banheiro), ou mantenha a solução que já funcionava (porta fechada). (4) Antes de gerar, conferir a lista de anexos de cada quadro do plano: se um lugar aparece em dois quadros com referências diferentes (ou um sem referência), o quadro está errado |

### Lista 7 do usuário (05/12, revisão da v3): objeto colado, espelho sem corpo, marcas que mudam, boca parada

| Erro visto | Take | Causa | Regra para não repetir |
|---|---|---|---|
| O celular aparece "colado" por cima da calça | b02_t2 (0:47) | o plano não dizia **onde estava o celular** depois de ele sair do restaurante (no plano 1 ele pegou o celular); o modelo deixou o objeto solto no corpo | todo objeto que o personagem pegou num plano anterior tem **lugar declarado** nos planos seguintes ("guardado no bolso, invisível; mãos vazias" ou "na mão direita, dedos em volta"); o quadro-guia mostra isso |
| O Diego aparece só no espelho, não na frente dele | b04_t1 (1:21) | o plano 1 **não tinha quadro-guia próprio** e o texto citava o espelho para escondê-lo ("the wall mirror is out of frame"): citar um objeto, mesmo negando, faz o modelo desenhá-lo, e ele desenhou o reflexo sem o corpo | **nunca negar um objeto** no prompt (descrever só o que está no quadro). Com espelho: o **corpo real vem primeiro** ("his real body is in the frame; the mirror shows only his matching reflection") e o quadro-guia mostra os dois coerentes |
| O risco que a doutora fez some / muda completamente no plano seguinte | b06_t2 (2:24), b06_t3 (2:40) | as marcas **nunca foram desenhadas**: o texto dizia só "marker lines" (cor e desenho livres) e cada plano tinha um quadro `Q_` feito do zero. Cada take inventou o seu risco (roxo num, branco no outro) | **marca no corpo (risco, maquiagem, curativo, sujeira, ferida) é um objeto**: uma imagem de referência única (`OBJ_MARCAS`) com o desenho exato, anexada em todo take e quadro em que aparece, e o texto repete o desenho ("dashed jawline, U on the chin, cross on the forehead, dark violet"). Quadros do mesmo lugar derivam dela |
| A boca não mexe no começo da fala ("Semana passada eu...") | b08b_t2 (3:55) | a ação dizia **"hurt, quiet"** num plano com fala, e os quadros mostravam a boca fechada (olhos baixos): o modelo obedeceu o "quiet" até o meio da frase | em plano com fala, a ação **nunca** tem palavra de silêncio (quiet, silent, frozen, holding back) para quem fala; a ação diz "speaks from the very first word" e o quadro mostra a **boca aberta formando a palavra** |

Ferramenta: `projetos/<nome>/ferramentas/quadros_lista7.py`. O `chatgpt.py lote` gera as imagens **em paralelo**: quadro que é edição
de outro quadro novo vai num lote **seguinte** (etapas por dependência), senão falha com "anexo não encontrado".

Gerar pelo site no navegador: `DREAMINA_WEB_PERFIL=principal DREAMINA_WEB_PORTA=9333 python seedance/dreamina_web.py abrir <url do canvas>`
e `rodar_cadeias.py` sem `--cli` (site), com `DREAMINA_WEB_PORTA=9333` e `--teto-take` definido antes do disparo.

O que foi feito no b04 (lista 6): o take refeito saiu da montagem (`seedance/takes/_rejeitado/b04_t2_porta_aberta_lista4.mp4`) e voltou o
anterior, com a porta fechada (`takes/_v4/`), que o usuário aceita. A campainha continua passando por cima do b05 (L-cut).

### Continuidade de cena (o erro mais caro)

| Problema na tela | Por que aconteceu | Como evitar da próxima vez |
|---|---|---|
| Fundo da churrascaria cheio num take e vazio no outro | cada take é uma geração independente; o cenário de referência estava vazio | **regra de ambiente por cenário**, repetida em TODO take do lugar ("15 a 20 convidados ao fundo, nunca vazio, ninguém atrás da cabeça de quem fala, ninguém olha a câmera"): `AMBIENTE` em `plano_seedance.py`; e os quadros mostram a festa |
| Diego e Marcos trocaram de lado (3:00, 3:17) | contraplano sem regra de eixo; os quadros antigos tinham os lados trocados | **eixo de 180° escrito**: "DIEGO sempre à ESQUERDA, MARCOS sempre à DIREITA; quem sai do quadro sai pelo próprio lado"; os dois personagens vão como referência em todo plano da cena, mesmo quando só um aparece |
| De repente estavam sentados (2:58) | o modelo "acomodou" a conversa longa | postura escrita na regra da cena ("os dois EM PÉ a cena inteira") + plano de sentar explícito se a postura mudar |
| Porta já aberta sendo aberta (1:50) | o prompt dizia "abre a porta" sem o estado inicial | sempre o **estado inicial e final** de objetos que mudam: "a porta começa FECHADA, ele abre UMA vez, depois ninguém toca nela" |
| Taças diferentes entre planos (0:37) | adereço não amarrado entre takes | "as MESMAS duas taças, as duas com vinho" em todo plano onde aparecem |
| Diego mudou de postura entre takes (1:28) | o take seguinte não sabia como o anterior terminou | ponte de vídeo + a postura final do take anterior escrita no 1º plano do seguinte ("continua debruçado no balcão, cabeça baixa") |
| Pessoa atrás do Marcos que não devia estar lá (4:30) | figurante colado na cabeça de quem fala | "nobody stands right behind a main character's head" |
| Barbeiro e cliente duplicados no espelho (8:04) | reflexo vira gente nova | "exatamente UM barbeiro e UM cliente, sem duplicatas", e o quadro do meio mostra o espelho certo |
| Figurantes encarando a câmera (8:16) | nada dizia o que eles faziam | toda pessoa ao fundo tem **tarefa** ("continuam cortando, nunca olham a câmera") |
| Bia tirou o avental (7:14) | figurino não travado no plano | "mantém o avental bege a cena inteira" no plano e no quadro |

### Ação e câmera

- **Celular apoiado em vez de na mão (4:52):** escrever "no celular NA MÃO, braço esticado, nunca apoiado, sem suporte" e
  desenhar cada pose (selfie de frente, lado direito, lado esquerdo) num quadro.
- **Ordem errada das ações (5:33, creme antes do celular):** uma ação por vez com "primeiro… só depois…" e o quadro do começo
  mostrando o estado inicial (potes FECHADOS, dedos limpos).
- **Espelho com câmera de frente (2:41):** quando o plano é "pelo espelho", diga onde está a câmera: "câmera ATRÁS do Diego;
  o rosto só no espelho".
- **Tela do celular rápida demais (3:05):** inserto de tela cheia precisa de ~2 s do personagem segurando o celular antes, e a
  câmera volta para ele depois. Ajuste feito na montagem (`INSERTS` em `montar.py`), sem gerar de novo.
- **Detalhe que o público quer ver (5:58, corte de cabelo):** plano próprio de inserto, macro 100 mm, física real do cabelo
  caindo, com 2 quadros (máquina na nuca, tesoura no topo).
- **Ambiente "morto" (6:52, escritório):** regra de ambiente com gente trabalhando, igual à da churrascaria.
- **Rosto de famoso (Neymar, 1:36 e 1:41):** o Seedance pode bloquear ou gerar genérico. Peça explícito (foto na tela virada
  para a câmera, TV ligada com o jogador comemorando); se sair genérico, a saída é um inserto com foto real, decisão do
  usuário por direito de imagem.

### Fala

- **Voz final = a voz da trilha-guia (05/12).** O Seedance anima a boca no ritmo do áudio-guia e **recria** a voz (pior que
  o ElevenLabs). Trocar a voz depois **não funciona**: o teste do ia10 (guia em v3, voz trocada pela do v4 esticada palavra
  a palavra + Demucs tirando a voz do take) ficou "horrível" (ritmo e pausas diferentes, esticamento audível, resto da voz
  antiga). Regra:
  1. grave as falas **já no modelo definitivo** (`eleven_v4`, o mais novo e emotivo; aceita as marcações `[hurt]` etc.):
     `elevenlabs/eleven.py falas` usa `MODELO_VOZ = "eleven_v4"`;
  2. a trilha-guia sai desses arquivos, então a boca nasce no ritmo da voz final;
  3. na montagem, a voz de cada frase pode vir do **próprio arquivo do ElevenLabs** (só alinhando o início da frase pelo
     `conferir_take.py`, sem esticar), com ambiente e efeitos da nossa trilha de sons; frase em que o take mudou o ritmo
     (desvio interno > ~0,2 s) fica com a voz do take ou o take é refeito.
  Nunca troque o modelo de voz depois dos takes gerados.
- **Voz do ElevenLabs no filme final:** ver a seção **4.9** (receita completa).
- **Palavra repetida ("você tá tá", 6:58):** o Seedance refaz a voz e às vezes repete uma sílaba. Conserto sem gerar de novo:
  `CORTES` em `montar.py` tira do início da palavra repetida até o início da seguinte (vídeo + áudio, fades de 10 ms) e
  realinha a legenda. Conferido pelo Scribe.
- **Pronúncia errada ("inter ne net", 5:38):** escreva a fala da trilha-guia do jeito que se fala e confira a trilha-guia
  transcrita antes de gerar.
- **Fala atrasada por igual (+1,5 a 2 s):** é normal no rascunho; a montagem estende o plano até a última palavra + 0,9 s.
  Só preocupa se faltar ou repetir palavra (`conferir_take.py`).

### Imagem

- **Pele que "grita IA" no retrato do personagem (Marcos, 05/12):** o retrato do ChatGPT veio com tracinhos finos na pele
  e todos os takes dele herdaram. Filtro de suavizar deixa liso demais; refazer depois da cena gasta todos os takes. Regra:
  **antes de aprovar a ficha**, o usuário confere a pele ampliada (testa, bochechas); o prompt pede "natural human skin with
  pores, no fine wavy lines"; se vier com tracinho, refaça a ficha (uma edição "só da pele" no Gemini funcionou) antes de
  gerar qualquer cena.
- **"Minhoquinhas" na pele (4:30):** textura do rascunho 480p ampliado com nitidez. Conserto na montagem: `hqdn3d=3:2:4:3`
  antes da escala e `unsharp` zerado só nos takes afetados (`PELE`). Não mude o rosto; não aplique no filme inteiro.
- **Borrão repetido duas vezes (3:43):** foco errado no fim do plano. Peça "foco nítido até o último quadro" e corte antes
  se o take já veio assim.

### Montagem: salvar o take bom sem gerar de novo

- **Juntar duas versões do mesmo take** (`COMPOR` em `montar.py`): b05_t1 = começo da versão antiga (Carol chegando) +
  fim da nova (Diego na porta). Como achar a emenda: `scdet` para o corte de plano de cada versão e o nível do áudio
  (`astats`) para começar a parte nova **depois** do fim da frase anterior, senão a frase sai repetida.
- **Take refeito ainda na fila:** a montagem usa a versão arquivada mais recente (`ARQUIVO = ["_v3", "_v1"]`), para sempre ter
  uma prévia completa.
- **Para refazer um take:** `seedance/arquivar_takes.py` arquiva o mp4 e a conferência e tira o nó do estado, para o
  `preparar` criar nó novo. O recorte da ponte se refaz sozinho quando o take de origem é mais novo (`dreamina.py midia`).

### Gerar clicando no seu Chrome normal (`seedance/gerar_uia.py` + `seedance/fila_uia.py`)
Quando o site recusa a geração vinda de um Chrome aberto para automação (erro **20046** logo no clique), gere pelo **seu Chrome
de todo dia**, com o canvas do projeto aberto numa janela: o `gerar_uia.py` acha o nó pela acessibilidade do Windows, confere o
painel (720P, preço, saldo) e clica Generate como uma pessoa. A `fila_uia.py` lê a lista de ids de um arquivo a cada volta
(dá para pôr refações no meio sem parar) e baixa cada take pronto:
```
python seedance/fila_uia.py projetos/<nome>/seedance/takes.json projetos/<nome>/seedance/fila.txt
```
- Ela **espera** janela sempre-por-cima (picture-in-picture do YouTube) sair de cima do canvas, não fica puxando o foco
  enquanto você usa o PC, acerta o zoom do canvas e rola procurando o nó (o canvas só mostra à acessibilidade os nós perto da
  tela; com zoom de 12% nenhum).
- **Uma geração por vez por conta.** Se você (ou alguém) clicar Generate em outro nó durante a fila, a geração da fila pode
  terminar como **"canceled"** sem código de erro: refaça o take com id novo.
- **20105** chega só no fim (~55 min) e não cobra: é moderação, quase sempre toque no corpo (mão no joelho, coxa). Casal
  sentado: braço no encosto do sofá. Nó barrado nunca é reaproveitado: id novo.
- Take gerado nunca é apagado: versão nova = nó novo (`seedance/nova_versao.py <takes.json> antigo=novo`); os aprovados
  baixam com `seedance/baixar_aprovados.py`.
- **Board organizado:** fichas principais à esquerda, uma cena por linha horizontal, figurantes à direita, takes
  regerados guardados embaixo e nunca apagados (`seedance/board.py`; o `preparar` organiza sozinho; à mão
  `seedance/dreamina.py organizar <takes.json> [--ver]`). Detalhes em `receitas/seedance.md` §5b.

### Operação: contas, limites e travas

- **Sempre comece no `seedance_2.5_draft` (480p):** o rascunho custa uma fração do 1080p e valida composição, atuação e fala. Só promova (`promote`) ou gere o final quando o take estiver 100% aprovado (prazo de promoção: 7 dias).
- **Canvas novo do site (desde 22/12/2026):** o Dreamina passou a desenhar os nós de outro jeito (`.infinite-flow`), e os que estão fora da tela não recebem clique. As ferramentas do
  repositório já aceitam os dois formatos, mas o clique automático no site (`gerar_web.py`) ainda pode não achar o nó. Se falhar, gere pela CLI: `python seedance/dreamina.py gerar <takes.json> --ids X --teto N`.
- **O `orcar` mostra menos do que é cobrado:** um take de 17 s em draft 480p foi orçado em 1.156 créditos e custou 1.972 (cerca de 116 por segundo). Em outro vídeo saiu a 160 por segundo.
  Confira o saldo antes e depois do primeiro take e use o valor medido para o teto.
- **Trava 20046 "unusual activity":** depois de ~20 gerações em 24 h a conta recusa tudo (site e CLI) por horas, em janela
  móvel. Insistir prolonga. Planeje **~20 takes por dia** por conta e priorize os takes que mais mudam o filme. Outro canal **não** contorna: a trava é da conta.
- **Chrome do Dreamina congelado:** a aba trava e o Playwright fica 3 min esperando. Teste com `Runtime.evaluate` direto no
  alvo; se não responder, feche só esse Chrome (perfil `.dreamina-lote\perfis\<conta>`) e reabra com `dreamina_web.py abrir`.
  Nunca feche o Chrome do ChatGPT.
- **Conta reserva com créditos:** copiar o canvas para outra conta mantém os mesmos IDs de nós, então o `estado.json`
  continua valendo. Crie um `sequencias_<conta>.json` com `perfil` e `projeto` novos. O `rodar_cadeias.py --cli` envia pela
  CLI, respeitando `--teto-take` e `--saldo-min`.
- **Janelas de cmd piscando:** processo lançado "solto" (DETACHED) abre um console por chamada da CLI. Lance a fila pelo
  Bash em segundo plano.
- **Dependência entre takes:** take com ponte espera o take anterior estar **baixado**. Na fila, ponha-o depois; se a origem
  ainda está gerando em outra conta, mova-o para o fim (senão a fila para inteira).
- **Nós criados depois da cópia do canvas** só existem na conta onde nasceram (`node show` dá NOT_FOUND na outra). Antes de
  trocar de conta, tire esses `nodeId` do `estado.json` (guarde em `_<conta>_abandonados`) para o `preparar` criar nós novos.
  As pontes são arquivos enviados (PONTE_*), então continuam valendo.
- **Uma fila (processo) por vez no mesmo `estado.json`:** duas `rodar_cadeias.py` em paralelo gravam o estado por cima uma
  da outra e somem registros. Para gerar mais de um take, use `--paralelo N` numa fila só.
- **Na CLI** cada take de 480p sai em **2 a 3 min**; o `node confirm` de nó recém-criado às vezes falha com
  "request could not be completed" e funciona segundos depois (o `enviar_cli` tenta 4 vezes).
- **Geração fantasma:** um nó pode ficar "running" para sempre e travar a fila quando está em `--paralelo 1`. O `ocupando()` ignora geração "running" com mais de 3 h.
- **ChatGPT em lote:** `chatgpt.py lote` gera as imagens **em paralelo**: quadro que edita outro quadro novo vai num lote
  seguinte. `--so A,B --refazer` com vários códigos pode apagar arquivos; refaça **um código por vez** ou
  monte um lote só com os códigos a refazer.

## 4.8 Style, Camera motion e Palette do canvas (05/12)

Ferramentas oficiais do Dreamina: até **5 Camera motion** por geração, cada um citado no prompt dentro do plano (`{{motion:N}}`), mais **1 Style** e **1 Palette**. Funcionam no Seedance 2.5, mas só pelo site. Regras, catálogo e mapa do ia11: `receitas/seedance-estilo-camera.md`. Antes de adotar, faça o teste A/B.

## 4.9 Áudio: o Seedance anima, o ElevenLabs fala (receita para o próximo vídeo, 06/12)

Pesquisa de 06/12 (blogs de quem testou o Seedance 2.5 + docs do ElevenLabs) e o que vimos no ia10:
- O áudio anexado ao Seedance é **referência de timbre e ritmo, não trilha**: o modelo recria a voz (e às vezes muda
  palavras, estica sílabas, adianta a frase). Nenhum ajuste de prompt faz ele copiar o arquivo.
- Trocar a voz **depois**, com outro ritmo (v3 → v4 esticado), soa horrível (teste do ia10).
- O Dreamina **não** tem modelo de lip-sync na CLI (`model find "lip sync"` vazio em 06/12); o lip-sync do site é
  avatar de foto, não refaz a boca de um vídeo pronto.
- O ElevenLabs v4 (`eleven_v4`, set/2026) é o melhor modelo de voz: 90+ idiomas (salto grande no português do Brasil),
  marcações de emoção empilháveis (`[hurt] [softly]`), Stability ~50 e Similarity ~75, **sem** SSML/`<break>` (pausa =
  pontuação e marcação). O Voice Changer (`eleven_multilingual_sts_v2`) troca o timbre de uma fala gravada mantendo a
  cadência.

**Princípio:** a voz definitiva é gravada **antes** de tudo e é ela que conduz o take; o filme final usa o **arquivo do
ElevenLabs**, só deslocado, nunca esticado.

### Passo a passo

1. **Vozes:** desenhar no Voice Design (áudio limpo, ver memória de vozes), aprovar com o usuário, gravar uma frase de
   teste no `eleven_v4` antes do roteiro final. Conferir em `/v1/models` se saiu modelo mais novo.
2. **Roteiro escrito para sincronizar:**
   - uma fala por plano e **um falante por plano**; 5 a 10 palavras por fala (fala longa = dois planos);
   - quem fala de frente ou 3/4, plano médio ou close, câmera já parada; boca nunca coberta;
   - ~1 s de ar depois de cada fala e ~0,3 s entre falantes;
   - marcação de emoção em toda fala (é ela que dá a atuação).
3. **Gravar todas as falas no v4** (`elevenlabs/eleven.py falas`, `MODELO_VOZ = "eleven_v4"`) e conferir cada uma pelo Scribe
   (palavra certa, pronúncia certa) **antes** de qualquer imagem. A duração de cada plano sai da fala gravada.
4. **Trilha-guia de cada take:** os próprios arquivos v4 nos tempos dos planos + efeitos (sem música), com duração em
   segundos inteiros igual à do take. O prompt cita cada fala com janela de tempo e falante (já é assim) e diz "no music,
   no BGM, no subtitles".
5. **Teste A/B no 1º bloco** (rascunho barato em 480p primeiro): a mesma guia no slot de áudio funciona no `seedance_2.5_draft`; já o teste de **vídeo preto com o som** no slot de vídeo (com "keep the original audio from {VID:...} unchanged") funciona apenas no modelo cheio (`seedance_2.5` 720p/1080p) quando você precisa preservar 100% da voz do ElevenLabs sem variação de ritmo.
   Resultado observado: guia no áudio do `seedance_2.5_draft` é o padrão econômico; o vídeo preto garante fidelidade máxima de tempo no modelo cheio (custa mais créditos pois inclui o vídeo de referência), e falha no `seedance_2.5_draft` (erro 20010 VIDEO_GENERATE_FAIL).
6. **Gerar os takes** em rascunho 480p e rodar `conferir_take.py` em cada um.
7. **Decidir a voz frase por frase:**
   - todas as palavras com o mesmo atraso (variação ≤ 0,35 s, valor do padrão ia11 em `receitas/seedance.md` §6) → entra o **arquivo do ElevenLabs deslocado** por esse
     atraso (qualidade total, boca batendo);
   - ritmo diferente → **gerar o take de novo** em rascunho 480p (até 2 vezes após ajustar o prompt);
   - ainda diferente e a atuação é boa → **Voice Changer** do ElevenLabs sobre a voz do take (isolada pelo Demucs): mantém
     o tempo exato da boca e troca o timbre pela voz do personagem;
   - último recurso → refazer só a boca do plano com **LatentSync 1.6** (open source, no Colab/RunPod; deixa o resto do
     quadro intacto) ou Sync LipSync 2 Pro (pago, ~US$ 0,07/s, só se o usuário liberar).
8. **Som em volta da voz:** ambiente e efeitos da nossa trilha (ou o take sem voz, pelo Demucs, como fundo: a voz nova
   cai nos mesmos instantes e cobre o resto da antiga). Música por último, com ducking.
9. **Voz com a acústica da cena** (senão soa dublado): reverb curto do lugar (banheiro reflete, rua quase seco, carro
   abafado), EQ de distância (close cheio e próximo, plano aberto mais longe e com menos grave), ruído de ambiente por
   baixo e nível por plano. Mesma cadeia para o mesmo lugar no filme todo.
10. **Conferir antes de entregar:** a fala de cada plano bate na boca (passar quadro a quadro nas consoantes p/b/m), sem
    voz dobrada (resto do Seedance), sem palavra cortada; loudness −14 LUFS, pico ≤ −1 dB.

## 5. Gerar: rascunho primeiro, final depois

1. **Preparar e orçar** (grátis):
   `python seedance/dreamina.py preparar <projeto>/seedance/sequencias.json --modelo seedance_2.5_draft`, depois `orcar`.
2. **Rascunho dos blocos EM ORDEM** no `seedance_2.5_draft`, em 480p. O bloco N+1 usa a ponte do bloco N, então só gere o
   próximo depois de aprovar o anterior. Blocos sem ponte podem ir em lote.
   - Mostre o orçamento e espere o ok.
   - Rode `gerar --modelo seedance_2.5_draft --teto N`.
   - Na triagem, pergunte ao usuário antes de analisar os takes.
3. **Corrigir só o prompt do bloco que falhou** e gerar de novo. **No máximo 2 rodadas por bloco**; depois disso, reveja a
   ficha ou a referência, não o prompt.
4. **Final.** Duas opções:
   - Promova o rascunho aprovado com `dreamina-canvas node promote video-sample --profile principal --node-id <nó>
     --resolution 1080p --credit-ceiling N`. O preço só aparece depois que a amostra existe.
   - Ou gere direto no `seedance_2.5` em 1080p, com `--modelo seedance_2.5`.
   - **Prefira promover.** A promoção mantém o movimento do rascunho, então as pontes entre blocos continuam valendo.
     Gerar o final do zero muda o take, e aí a ponte do bloco seguinte tem de ser refeita a partir do final.
5. **Prazo:** rascunhos ficam guardados **no máximo 7 dias** e não podem ser promovidos depois. Avise o usuário ao entregar.
6. Baixe com `baixar` para `<projeto>/seedance/takes/`.

**Quando o rascunho não resolve** (fala longa com lip-sync crítico, rosto em close extremo), gere o bloco direto no 2.5 em
720p ou 1080p. O draft serve para conferir composição e ação, não a boca.

---

## 6. Montagem: o que separa "ok" de profissional

Faça localmente com ffmpeg. O vídeo de referência usa o CapCut.

**Emendas**
- **Achar as fusões antes de cortar:** `python moldes/colab-base/ferramentas/achar_cortes.py takes/B1.mp4`. O Seedance às
  vezes funde dois planos em 0,3 a 0,5 s fora do tempo do prompt. Corte depois do plano limpo.
- **Aparar 1 s** onde o plano seguinte encaixa melhor, e tirar os 2 s de folga.
- **Fala que começa na emenda:** corte J, com o áudio do próprio clipe entrando 0,3 a 0,4 s antes.

**Imagem**
- **Sem efeito de editor.** Nada de xfade, zoom, borrão ou tela branca. Só escurecer no fim.
- **Velocidade:** confira se algum plano saiu lento. Planos sem fala podem ir a 1,15-1,3x.
- **Cor igualada por cena** (`polir_local.py --ref`, `--zoom 0 --balanco 0 --sem-borrao`, porque o Seedance já tem câmera).
  Nunca iguale a cor entre lugares diferentes.

**Som e texto**
- **Som em camadas** (`sfx_mix.py`): ambiente a -36 LUFS, ação a -31, reação de gente a -29 abaixando sob a fala, voz a ~-22.
  Toda ação na tela tem som. A música entra aqui, baixa.
- **Legenda** no estilo TikTok, palavra por palavra, e **texto pequeno no topo**, nunca no rosto.
- Entrega em `entregas/AAAA-MM-DD_<nome>_<projeto>_vN.mp4`.

---

## 7. Checklist antes de gastar e antes de entregar

**Antes de gastar**
- [ ] Ficha do filme e leitura aprovadas; DNA de estilo idêntico em todos os blocos.
- [ ] Personagens com folha de 3 painéis (rosto uma vez só), aprovados pelo usuário; um elemento por personagem e por roupa.
- [ ] Cenários na proporção do vídeo, "um lugar = uma aparência". Lugar PRIVADO (quarto, banheiro, consultório) sem pessoas;
      lugar SOCIAL (festa, bar, terraço, café, salão, loja, livraria, rua, sala de espera) POVOADO: edite o cenário vazio para
      `<LUGAR>_VIVO` com figurantes de área e ação fixas e ponha o bloco "BACKGROUND LIFE" no prompt *(ia13 h01: terraço de
      festa só com os 4 no sofá; `receitas/seedance-erros.md` 16ai)*.
- [ ] Direção conferida (`receitas/seedance-direcao.md` §7) e `auditar_prompts.py` rodado sem achado grave.
- [ ] Lista de planos conferida; blocos de no máximo 30 s; duração = último plano + 1 s (lista 5).
- [ ] Ordem das referências conferida em `generation.references[]`.
- [ ] Prompt sem "slowly" e sem "starts exactly on the frame"; ações físicas; câmera com intenção.
- [ ] Cada referência tem função (identidade, lugar, composição, movimento, ponte, atuação, som); limites conferidos
      pelo `preparar`.
- [ ] Ponte do bloco anterior no bloco seguinte; câmera dos planos difíceis com pré-visualização no Director; trilha-guia
      de áudio no tempo.
- [ ] Eixo de 180° respeitado no diálogo; transições escolhidas entre as de filme (seção 4.5).
- [ ] Orçamento mostrado, teto aprovado, `"perfil": "principal"` no json.
- [ ] Todo plano com quadro do **começo** e, se longo ou com ação, do **meio**, desenhados com o texto atual (seção 4.7).
- [ ] Quadros do meio/fim gerados como **edição do quadro anterior** (mesma sala, mesmos móveis, mesmo cabelo), nunca do zero.
- [ ] Toda risada/suspiro pedido no texto existe no áudio-guia; senão "sorri de boca fechada, sem som".
- [ ] Quem fala está de frente, com a câmera já parada, e o quadro mostra a boca formando a palavra.
- [ ] Passagem por porta: porta já aberta e o próximo espaço visível antes de atravessar, **só** com imagem-mãe dos dois
      espaços juntos (lista 6); sem ela, corte no movimento.
- [ ] Todo lugar visível num quadro (mesmo ao fundo, por uma porta) tem a ficha dele anexada; o mesmo lugar nunca aparece
      com duas referências no mesmo plano. Câmera que atravessa de um cenário a outro só com imagem-mãe dos dois juntos;
      senão, corte no movimento.
- [ ] Nenhum objeto citado para ser negado ("no mirror", "out of frame"); com espelho, o corpo real descrito primeiro.
- [ ] Objeto que o personagem pegou tem lugar declarado em todo plano seguinte (bolso, mão).
- [ ] Marca no corpo (risco, maquiagem, curativo) com imagem de referência única anexada em todo take onde aparece.
- [ ] Plano com fala sem palavra de silêncio (quiet, silent, frozen) para quem fala; quadro com a boca aberta.
- [ ] Take com só ~1 s além do último plano, e a frase "NO new shot" no fim (nada de 2 s de sobra).
- [ ] Luz escrita por plano quando o lugar muda (rua x interior); pausa final com a câmera parada, sem push-in.
- [ ] Postura (sentado/em pé) de cada personagem confere com o 1º plano do bloco seguinte.
- [ ] Som que atravessa o corte (campainha, porta, telefone) marcado para L-cut na montagem.
- [ ] Regra de ambiente e de eixo (quem fica à esquerda/direita, em pé/sentado) repetida em todo take do mesmo lugar.
- [ ] Objetos que mudam com estado inicial e final; figurino e adereços travados; figurantes com tarefa.
- [ ] Gerações do dia planejadas (~20 por conta para evitar trava 20046); takes com ponte depois da origem baixada.
- [ ] Orçamento conferido em `orcar` e rascunho 480p validado antes de promover qualquer take.

**Antes de entregar**
- [ ] `achar_cortes.py` em cada emenda; nenhum corte pulando, nenhuma transição de editor.
- [ ] Rosto e roupa iguais do primeiro ao último plano.
- [ ] Boca só em quem fala; ninguém mais mexe a boca.
- [ ] Som em camadas, música baixa, legenda fora do rosto.
- [ ] Gasto anotado em `seedance/gastos.csv` e `GASTOS.md`; rascunhos a promover avisados (prazo de 7 dias).

---

## 8. Estrutura do json do plano (`seedance/dreamina.py`)

```json
{
  "nome": "ia10-seedance",
  "projeto": "<UUID do canvas da sua conta>",
  "perfil": "principal",
  "proporcao": "9:16",
  "modelo_padrao": "seedance_2.5_draft",
  "falas_dir": "audio/falas",
  "resolucoes": {"seedance_2.5_draft": "480p", "seedance_2.5_flash": "720p", "seedance_2.5": "1080p"},
  "estilo_global": "<DNA de estilo>",
  "elementos": {"EVE": {"nome": "Eve", "imagem": "imagens/F_EVE_folha.jpg", "auxiliares": [], "descricao": "Eve, 28, ..."}},
  "imagens": {"SELVA": "imagens/C_SELVA.jpg", "Q1": "imagens/Q_B1_plano1.jpg", "Q2": "imagens/Q_B1_plano2.jpg"},
  "videos": {
    "CAM2": "previz/B1_plano2_orbita.mp4",
    "PONTE_B1": {"arquivo": "takes/B1_seedance_2.5_draft.mp4", "de": 14, "ate": 17}
  },
  "audios": {"RITMO": {"arquivo": "audio/batida.wav", "de": 0, "ate": 16}},
  "sequencias": [
    {"id": "B1", "titulo": "Emboscada", "duracao": 16, "elementos": ["EVE"], "imagens": ["SELVA", "Q1", "Q2"],
     "videos": ["CAM2"], "audio": "audio/B1_trilha_guia.wav",
     "prompt": ["REFERENCE KEY: ...", "Production Audio: {AUD} is the exact dry un-scored location recording ...",
                "[0.0-3.5s] Shot 1: framing follows {IMG:Q1} ...", "[3.5-8.0s] Shot 2: camera follows {VID:CAM2} ..."]},
    {"id": "B2", "titulo": "Fuga", "duracao": 18, "elementos": ["EVE"], "imagens": ["SELVA"],
     "videos": ["PONTE_B1"], "falas": [["E02", 1.0]],
     "prompt": ["... continues seamlessly from the end of {VID:PONTE_B1} ...", "Dialogue audio: {AUD} ..."]}
  ]
}
```

Comandos:
- `preparar`: sobe imagens, vídeos e áudios, recorta os trechos `de`/`ate` em `refs/`, cria os elementos, confere os limites
  e salva os nós. Grátis.
  - Placeholders no prompt: `{EL:COD}`, `{IMG:ID}`, `{VID:ID}`, `{AUD:ID}` e `{AUD}` (falas ou trilha-guia).
  - `"videos": ["TAKE:B1"]` usa o take inteiro do bloco B1 já gerado, direto do canvas. Para usar só o fim, prefira o
    recorte por arquivo.
- `orcar`: cotação. Grátis.
- `gerar --teto N`: **gasta**.
- `esperar` e `baixar`.
- `saldo`: usa a variável `DREAMINA_PROFILE`, ex. `DREAMINA_PROFILE=principal python seedance/dreamina.py saldo`.

O canvas é criado com `dreamina-canvas canvas create "<nome>" --profile principal`. O estado (uploads, elementos, nós) fica em
`estado.json`, ao lado do plano.

**Observação:** o `dreamina.py` põe o DNA de estilo no **topo** do prompt. O vídeo de referência põe no fim. O que importa é
ser o mesmo texto em todos os blocos.
