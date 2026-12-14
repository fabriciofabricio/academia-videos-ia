# Guia de Copy, Direção de Cena e Câmera no Seedance 2.5

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11`, `ia12`, `ia13` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.


> **Origem:** Consolidação de todos os erros reais, retrabalhos de copy, falhas de continuidade, bugs de geração e correções de câmera enfrentados na produção do projeto [ia12] (*Faciality — Hook 1 e Hook 2*), na análise dos 11 vídeos de [base seedance] e na auditoria de animação (`u01c` → `u01f`) sincronizada em [seedance.md] e no repositório `academia-videos-ia`.
>
> **Objetivo:** Garantir que todo roteiro novo já nasça **com copy de alta retenção, marcação exata de onde a câmera grava, bloqueio imutável de personagens e prompts 100% blindados**, evitando desperdício de gerações e retrabalho na edição.

---

## Índice Rápido
1. [Regras de Copy, Retenção e Estrutura Dramática](#1-regras-de-copy-retenção-e-estrutura-dramática)
2. [De Onde a Câmera Grava (Mapa de Ângulos, Alturas, Lentes e Eixo 180°)](#2-de-onde-a-câmera-grava-mapa-de-ângulos-alturas-lentes-e-eixo-180)
3. [Armadilhas de Prompt, Atuação, Visual e Moderação no Seedance 2.5](#3-armadilhas-de-prompt-atuação-visual-e-moderação-no-seedance-25)
4. [Áudio, Dublagem e Montagem para Anúncio](#4-áudio-dublagem-e-montagem-para-anúncio)
5. [Checklist Obrigatório Antes de Escrever e Gerar](#5-checklist-obrigatório-antes-de-escrever-e-gerar)

---

## 1. Regras de Copy, Retenção e Estrutura Dramática

### 1.1 Fórmula Apelativa Validada nos Vídeos-Base (`base seedance`)
Nos roteiros de maior retenção, a humilhação não é genérica nem solta — ela segue uma mecânica emocional fechada:
1. **Abertura no segundo `0` dentro do flagrante mais constrangedor:** nunca começar apresentando o protagonista ou explicando o problema; já abrir ouvindo a facada verbal ou vendo a cena vergonhosa.
2. **Plateia + Objeto-Prova + Viralização interna:** a dor só vira **humilhação apelativa** quando há testemunhas rindo, gravando no celular e transformando o protagonista em piada de grupo (ex.: vídeo postado no grupo já com **`98 visualizações`** e legenda curta **`"O ficante acabado Vanessa 💀"`**).
3. **Ataque no ponto de orgulho / investimento:** humilhar alguém que acabou de gastar dinheiro e esforço para agradar dói muito mais no público.
4. **Esforço frustrado antes do produto:** mostrar que o protagonista tentou compensar do jeito errado (roupa cara em provador, treino pesado, pagar conta) para o público sentir injustiça e não pensar que "ele mereceu".
5. **Alívio cômico ácido no fundo do poço:** após o baque, quebrar com um detalhe patético/realista (ex.: desabar no sofá escuro com caixa de pizza aberta no colo encarando o próprio fracasso).
6. **Vingança simétrica (contrato emocional):** tudo o que foi falado na abertura volta invertido no clímax, no mesmo nível de exposição pública, pagando cada humilhação na mesma moeda.

### 1.2 Calibragem de Realidade Brasileira (Classe Média Alta > Ostentação Distante)
* **Erro corrigido no `ia12`:** na primeira versão, o protagonista bancava lancha e ostentação de milionário. Isso distancia o público brasileiro comum e enfraquece a identificação.
* **Padrão correto:** situar personagens e cenários na **classe média alta brasileira realista**.
  * Trocar *lancha / festa milionária* por **rachar o Airbnb de fim de semana**, **pagar o combo de gin**, **bancar a conta do jantar**, **parcelar uma aliança de namoro**, **apartamento bem arrumado**, **provador de shopping** e **elevador de prédio residencial**.
  * A humilhação fica **mais pesada**: o cara não é bilionário; ele trabalha duro e abre a mão para agradar, e mesmo assim é tratado como palhaço.

### 1.3 Crueldade Específica nas Falas e Objetos (Sem Rodeios)
* **Falas precisam bater direto na ferida visual, sem eufemismo morno:**
  * ❌ Evitar: *"parece teu tio"* ou *"acham que tô saindo com meu chefe mais velho"*.
  * ✅ Preferir: ***"pessoalmente ele tá tão feio e acabado que só serve pra pagar jantar"*** e ***"todo mundo aqui olha pra gente junto e acha que eu tô fazendo caridade me relacionando com você"*** e ***"na hora que ele vem me beijar, eu fecho o olho e finjo que é outro"***.
* **Objeto único e claro na mão do protagonista:**
  * **Erro corrigido:** trazer sacola de bebida junto tirava o foco emocional do gesto.
  * **Regra:** na cena do flagra, o protagonista segura **APENAS a caixinha fechada da aliança de namoro** na mão — nada de sacola, bebida ou item extra dividindo atenção.
* **Parentesco explícito na virada:**
  * Trocar gíria vaga (`"E mana..."`) pelo golpe direto de sangue/status: **`"E irmã... fica tranquila que com ele eu não fecho o olho nem um segundo."`**
* **Nunca repetir cenas e falas de projetos anteriores:**
  * Se um criativo anterior já usou clínica de R$ 18 mil, caneta branca, camisa de tamanho errado ou barbeiro com celular, **proibir repetir essas cenas** a partir do Ato 2 em roteiros novos da mesma marca.

### 1.4 Apelo Visual Feminino e Hook Alternativo de Traição (Hook 2)
* **Mulheres em todas as viradas do roteiro:** trio humilhando na piscina (Ato 1), mulher bonita acompanhando o mentor já transformado no café (Ato 3), elogio espontâneo da vizinha no elevador (Semana 4), e a irmã mais nova ainda mais atraente assumindo o lugar da ex diante da mesa inteira (Ato 4) + cena final no quarto.
* **Dinâmica pesada de Hook alternativo (Hook 2):** colocar o rival como **melhor amigo** do protagonista, beijando de forma rápida e sensual enquanto apalpa as nádegas da namorada diante dele — e fazer o protagonista reagir com indignação travada pela própria insegurança (*"Bruno?! Você... você era o meu melhor amigo!"*) antes de aceitar a expulsão.

### 1.5 Coerência Narrativa entre Takes (Erros que Quebram a História)
1. **Ao vivo × Vídeo no grupo:** nunca fazer a amiga dizer *"tá todo mundo vendo ao vivo"* se o take seguinte mostra um **vídeo gravado** com contador de **`98 visualizações`** no WhatsApp. O texto correto é: ***"Gravei tudo... e já joguei o vídeo no grupo."***
2. **Personagem invisível no CTA / Cena Final (`T18`):** nunca escrever na cena final que o amigo está sentado no banco do passageiro se o amigo **não apareceu nos 3 takes anteriores do CTA (`T15`–`T17`)**. Se o protagonista gravou o CTA sozinho no carro, ele deve continuar **sozinho** no `T18` (recebe a foto única da irmã, dá um sorriso cúmplice direto pra câmera — *"Agora dá licença... que eu preciso voltar pra casa"* — e arranca o carro).
3. **Nunca citar personagem fora dos Elementos do take (`T13`):** se um take só tem `{EL}` de Bia, Rafael e Vanessa, não escrever no prompt de vídeo *"olhando para Camila e Bruno"* — referir apenas a *"mesa atônita ao fundo à direita"*.
4. **Iluminação da copy × foto real do cenário (`T11`):** se a imagem de cenário `APTO_SALA` mostra prédios iluminados à noite e abajur dourado, jamais deixar *"luz dourada de fim de tarde"* no roteiro; alinhar a copy para **noite sob luz quente do abajur** (combinando com o convite de jantar).

### 1.6 Estrutura de Produto, CTA e Pós-CTA que Converte
* **Demonstração visual dupla do aplicativo:**
  1. **Na descoberta (`T08`):** o mentor vira a tela verde `#00FF00` para o protagonista/câmera para encaixar o design real do app mostrando **Antes | Simulação** e **Protocolo Personalizado** + **6 fotos em 5 min / +160 marcadores / tira-dúvidas com equipe**.
  2. **No CTA (`T16`):** o próprio protagonista levanta o celular dentro do carro mostrando o app funcionando em tempo real enquanto narra em **1ª pessoa** (mantém compliance de anúncio no Meta/TikTok ao contar a própria dor sem acusar quem assiste).
* **Oferta clara com ancoragem e urgência (`T17`):**
  * Ancorar campanha + preço + condição + garantia: ***"E agora a Faciality entrou em clima natalino: baixaram de duzentos e dezessete reais por apenas noventa e sete, pagamento único e sete dias de garantia — mas é oferta de Natal por tempo limitado."***
* **Fechamento Pós-CTA (`T18`) para retenção até o último segundo:**
  * Após o link/oferta, entra uma notificação de **visualização única no WhatsApp** da irmã mais nova (adulta, 25 anos) em robe de seda na luz de abajur, com a legenda: ***"Você tá demorando pra voltar pra casa... já tô pronta te esperando."***

### 1.7 Copy Escrita para Ritmo de Anúncio (Retenção nos Primeiros 2 s)
* **Nunca iniciar o vídeo em `2–4 s` de corredor mudo:** o espectador de anúncio rola o feed se não houver gancho imediato.
  * **Se gravar corredor (`Hook 1`):** na edição final (`montar.py`), cortar a entrada para sobrar apenas `0,5 s` a `1,25 s` antes de a mulher falar *"Amiga, sério..."*.
  * **Se começar já na roda (`Hook 2`):** abrir **direto nas mulheres conversando**, entrando apenas `~0,5 s` antes da primeira palavra.
* **Cortar caudas mortas no fim dos takes:** jamais deixar a cena segurar segundos extras olhando bebida subindo à boca em silêncio ou terminar num **cenário vazio** depois que o ator saiu do quadro (`h2_t03` cortado em `19.35 s`, `h2_t01` cortado em `18.85 s`).
* **J-cut em off no Seedance exige folga de tempo:** quando uma fala entra em *off* aos `0.3 s` sobre um Shot 1 mudo longo, o Seedance tende a segurar a fala até o falante aparecer na tela e depois acelera o resto, engolindo sílabas (`"Airbnb"` saiu `"Airnb"` no `t01b`). **Solução:** ou manter o Shot 1 curto (`<= 1.5 s`) ou começar a fala apenas quando o falante já entra em cena (`Shot 2`).

---

## 2. De Onde a Câmera Grava (Mapa de Ângulos, Alturas, Lentes e Eixo 180°)

> **Regra universal de eixo e lados:** todo cenário tem um lado fixo (`ESQUERDA` vs `DIREITA`) ancorado em marcos arquitetônicos reais da foto vazia. **Proibido** cruzar o eixo da câmera entre takes da mesma cena. Todo **close-up** deve declarar explicitamente os elementos desfocados do cenário atrás do ator para o Seedance não puxar o fundo cinza liso da ficha.

### 2.1 Piscina — Hook 1 (`CASA_PISC.jpg`, Espreguiçadeiras)
* **Mapa fixo do set:**
  * **ESQUERDA:** porta de correr de vidro entreaberta dando para o corredor interno escuro (posição fixa de **Rafael**, sempre olhando à **DIREITA**).
  * **DIREITA:** deck ensolarado com **3 espreguiçadeiras voltadas para a piscina**, de costas para a porta, tendo a mesinha lateral com taças de gin como âncora frontal. Ordem imutável da frente para o fundo: **`1ª (perto da mesinha) = VANESSA → 2ª (meio) = CAMILA → 3ª (fundo junto à piscina) = LARISSA`**.
* **De onde a câmera grava por take:**
  * **`T01` Shot 1 (`35mm`):** câmera **dentro do corredor escuro**, posicionada ligeiramente atrás do ombro direito do Rafael em 3/4, acompanhando-o suavemente rumo à porta à esquerda.
  * **`T01` Shots 2, 3 e 4 (`85mm f/1.8`):** câmera **do lado de fora no deck**, assentada à frente-esquerda olhando para o lado **direito** do quadro (quem fala fica sempre no lado **direito** da tela em perfil/3/4 para a piscina; Vanessa na Shot 4 fica apoiada no encosto virada para a direita/piscina, nunca de frente para a lente).
  * **`T02` (Flagra / Aliança no chão):** mesmo ângulo lateral-frontal aberto do deck mostrando porta à esquerda e as 3 espreguiçadeiras à direita.
  * **`T03` (Celular + Bruno + Aliança no chão):**
    * ❌ **O que deu errado:** escrever *"over-the-shoulder close-up"* e *"from behind Rafael's left shoulder"* fez o ombro do Rafael tampar metade da cena no Shot 1, inverteu o eixo 180° jogando Rafael para o canto direito no Shot 2 e sumiu com Camila e Larissa.
    * ✅ **De onde gravar certo:** Shot 1 direto e limpo em **Camila (2ª, centro-esquerda, inclinando-se para a direita rumo à 3ª Larissa junto à borda azul da piscina)** mantendo **Vanessa desfocada em 1º plano à esquerda**, com Bruno já entrando ao fundo pela lateral direita. Shot 2 **sem OTS**, no mesmo enquadramento aberto do `T02` (`Rafael à esquerda ← mulheres na ordem 1ª Vanessa, 2ª Camila, 3ª Larissa à direita` e Bruno chegando à beira da 1ª cadeira). Shot 3 em **`28mm` aberta a ~3 m com `generous headroom`** quando Rafael agacha no chão (evita cortar testa/cabeça!).

### 2.2 Piscina — Hook 2 (`CASA_PISC_PE.jpg`, Roda de Pé)
* **Mapa fixo do set:** mesma porta de vidro à esquerda e piscina parada à direita, com espreguiçadeiras recuadas e centro do deck livre para as 3 mulheres ficarem de pé em roda.
* **De onde a câmera grava:**
  * **`h2_t01` Shots 1–3 (Abertura na roda em pé):** **câmera BAIXA (altura do joelho/quadril) apontando ligeiramente DE BAIXO PARA CIMA**, posicionada atrás e levemente à esquerda da roda, enquadrando a silhueta em **3/4 de costas da Vanessa** no 1º plano esquerdo, com Camila ao centro-fundo (segurando o celular preto) e Larissa à direita perto da piscina espelhada.
  * **`h2_t01` Shot 4 (Fala da Vanessa):** plano médio-fechado em **ângulo baixo (da coxa para cima, olhos nos 2/3 superiores)** com Vanessa em 3/4 virada para a direita; a taça de gin vai obrigatoriamente na **mão externa de fora**, estendida ao lado da cintura para **nunca cobrir tronco, decote, cinto ou silhueta** (erro corrigido: antes ela segurava a taça na altura do peito).
  * **`h2_t03` (Beijo, Apalpada e Indignação):** câmera em plano médio de leve ângulo baixo (`35mm`) pegando Bruno entrando pela direita, envolvendo Vanessa de frente/lado e apalpando as nádegas sobre o bodysuit enquanto beija; reação de **Rafael à esquerda em 3/4 de frente** (boca bem visível para falar *"Bruno?! Você... você era o meu melhor amigo!"*); volta para plano médio-fechado no Bruno com mão no quadril dela; fecha em **`28mm` baixo com headroom** para recolher a aliança e sair pela porta (cortar na edição antes de o deck ficar vazio).

### 2.3 Cafeteria (`CAFE.jpg` — `T06`, `T07`, `T08`)
* **Mapa fixo do set:** vidraça da rua à **ESQUERDA** (mesa de madeira com xícara e vaso amarelo junto à janela), porta de entrada ao **CENTRO-FUNDO**, balcão e máquinas ao **DIREITO / FUNDO-DIREITO**. **Rafael senta sempre à ESQUERDA** olhando à direita; **Gabriel entra pelo centro-fundo e senta sempre à DIREITA** olhando à esquerda; **Marina vem/volta pelo balcão à DIREITA**.
* **De onde a câmera grava (erro crítico corrigido no `t06`):**
  * ❌ **O que deu errado:** colocar a câmera olhando em direção à vidraça da rua deixou o fundo vazio de rua/vidro, fazendo a cena parecer ***"uma mesa jogada no meio do nada"***.
  * ✅ **De onde a câmera DEVE gravar (`T06`, `T07`, `T08`):** câmera posicionada **perto da janela lateral esquerda, apontando em DIAGONAL PARA DENTRO do salão da cafeteria**. Assim, atrás do Gabriel e da mesa aparecem obrigatoriamente: **teto de madeira ripada**, **balcão de madeira ripada e mármore**, **máquina de espresso prateada soltando vapor**, **moedores de café**, **vitrine de doces iluminada**, **luminárias pendentes de cobre**, **plantas pendentes**, **barista desfocado** e **vaso de flores amarelas com xícara de porcelana e colherinha** sobre a mesa.
  * **`T07` Shot 3 (OTS diagnóstico):** câmera imediatamente **atrás do ombro direito do Gabriel** (cabeça/ombro desfocados na borda direita, boca do Gabriel oculta) olhando para Rafael à esquerda junto à janela.
  * **`T08` Shot 2 (Tela do app `#00FF00`):** câmera em close sobre o ombro esquerdo desfocado do Rafael focando **uma única mão firme do Gabriel** segurando o smartphone reto de frente para a lente/Rafael, mantendo o balcão/luminárias de cobre desfocados atrás.

### 2.4 Provador e Apartamento (`PROVADOR`, `APTO_BANH`, `APTO_SALA` — `T05`, `T09`, `T11`)
* **`PROVADOR.jpg` (`T05` Shots 1–2):** câmera posicionada **como o próprio espelho** (altura do peito/rosto de frente para Rafael sob luz dura de cima), declarando explicitamente os painéis de madeira clara e cabides com camisas ao fundo para evitar fundo liso.
* **`APTO_BANH.jpg` (`T09`):** câmera posicionada **como o espelho da pia**, com bancada de mármore cinza-branca na base, parede de pedra/azulejo, suporte de toalha e box de vidro declarados atrás em todo close.
* **`APTO_SALA.jpg` (`T05` Shots 3–4 e `T11`):** câmera olhando de frente para a sala à noite: cômoda com gaveta aberta à **ESQUERDA**, sofá cinza à **DIREITA**, abajur dourado aceso e janela noturna com luzes da cidade ao fundo.

### 2.5 Elevadores (`ELEV_TRAB`, `ELEV_PREDIO` — `T04`, `T10`)
* **`ELEV_PREDIO.jpg` (`T10` — Erro de geometria corrigido):**
  * ❌ **Erro anterior:** o prompt mandava a vizinha entrar *"pela direita"*, mas a imagem real tem a porta aberta ao **CENTRO-FUNDO**.
  * ✅ **De onde a câmera grava:** câmera dentro da cabine olhando para o fundo; **porta aberta exatamente no CENTRO-FUNDO** revelando corredor residencial iluminado. **Rafael fica fixo à ESQUERDA** (lado do corrimão) olhando à direita; **Vizinha entra pelo corredor do CENTRO-FUNDO** e se posiciona à **DIREITA** (junto ao painel de latão dos botões) olhando à esquerda. Todos os closes precisam citar madeira carvalho, friso de latão e LED atrás dos rostos.

### 2.6 Restaurante (`REST.jpg` — `T12`, `T13`, `T14`)
* **Mapa fixo do set:** **bar âmbar iluminado à ESQUERDA**, **porta dupla ao CENTRO-FUNDO**, **mesa comprida com taças de vinho e velas à DIREITA**.
* **De onde a câmera grava:**
  * **`T12`:** plano inicial na mesa à direita (**Vanessa, Camila e Bruno** sentados); câmera de acompanhamento frontal no corredor central mostrando Rafael (`EL_RAF_DEP`) e Bia (`EL_BIA_REST`) entrando do centro-fundo rumo ao centro-esquerda; reação de Camila e Vanessa mantendo a mesa à direita.
  * **`T13`–`T14` (Confronto no corredor e saída):** eixo estrito mantendo **Bia à ESQUERDA**, **Rafael no CENTRO-ESQUERDA** (olhando para a direita) e **Vanessa interceptando à DIREITA** (olhando para a esquerda, de costas para a mesa onde Camila observa ao fundo direito). Em **`T14` Shot 2**, câmera por trás acompanhando Bia e Rafael andando de mãos dadas de costas rumo à **porta de entrada ao fundo**.

### 2.7 Carros (`CARRO_DIA`, `CARRO_NOITE`, `CARRO_NOITE_FRENTE` — `T04`, `T15`–`T18`)
* **Erro crítico resolvido (inversão física do banco do motorista + cor do estofado):**
  * Sempre gerar `CARRO_NOITE` e `CARRO_NOITE_FRENTE` **usando `CARRO_DIA` como referência**, para não trocar banco marrom escuro por bege claro.
  * **Regra absoluta dos dois ângulos de câmera no carro:**

| Cenário / Referência | Onde está a câmera | Lado do Motorista (Rafael) na Tela | Onde usar |
|---|---|---|---|
| `CARRO_NOITE_FRENTE.jpg` | **No para-brisa / painel olhando PARA TRÁS** | **Lado DIREITO da tela** (topo do volante no canto inferior direito, vidro traseiro e faróis da rua atrás dele) | `T15`, `T16` (incluindo tela `#00FF00`), `T17`, e `T18` Shots 1, 3 e 4 (olho no olho com a câmera no CTA) |
| `CARRO_NOITE.jpg` / `CARRO_DIA.jpg` | **No banco de trás olhando PARA A FRENTE** | **Lado ESQUERDO da tela** (câmera OTS atrás do ombro esquerdo olhando para o celular/painel/banco do carona) | `T04` (caixinha no carona) e `T18` Shot 2 (OTS olhando a foto de visualização única da Bia no celular) |

---

## 3. Armadilhas de Prompt, Atuação, Visual e Moderação no Seedance 2.5

### 3.1 Tabela de Termos Proibidos vs. Substituições Positivas
O Seedance interpreta proibições negativas literalmente (como ímã visual ou trava motora). Escrever **apenas o que deve acontecer**:

| ❌ Proibido no Prompt (Causa Bug) | Efeito Colateral Real Observado | ✅ Substituição Positiva Obrigatória |
|---|---|---|
| `never slow motion` / `slowly` | Puxa movimento arrastado/câmera lenta (`u01c`) | `brisk true-to-life 24 fps speed` |
| `never a plain studio backdrop` | Pode induzir o próprio fundo cinza da ficha | Descrever em **cada close** o cenário real desfocado atrás do ator |
| `never looking into the camera lens` | Funciona como ímã e faz todo mundo encarar a lente (`t01f`) | Posicionar em **perfil/3/4** olhando para o colega ou objeto de cena |
| `eyes WIDE OPEN and alert` | Congela o rosto em expressão robótica/engessada (`t01f`) | Expressão natural com micro-piscadas normais e postura sentada/apoiada (não deitada plana quando o texto fala *"fecho o olho"*) |
| `luminous` (em pele negra/morena) | Pele com brilho plástico artificial de IA (`t01c` na Larissa) | `natural unretouched matte-satin skin, subtle visible pores, zero glossy shine` + `soft open patio shade` |
| `Soundtrack:` / `no music` | Faz o Seedance compor trilha dramática por cima do vídeo | **`Production Audio:`** (`dry un-scored boom-mic location recording, raw dialogue and physical foley only`) |
| `reflection in glass` (em tomada aberta) | Cria rosto fantasma transparente flutuando nas árvores (`t03e`) | Mostrar reação física direta ou usar espelho frontal real (`PROVADOR` / `APTO_BANH`) |
| `cane chair` (palavra ambígua) | Coloca uma **bengala** na mão do ator (`cane` = palhinha ou bengala!) | `woven-rattan bistro chair` (checar também `stick`, `bat`, `club`, `iron`, `pipe`) |
| `zero captions` / `no subtitles` | Risco de gerar texto errado em cena | `clean pure visual storytelling, borderless cinema frame` |
| OTS ambíguo aberto (`from behind shoulder`) | Inverte eixo 180°, aumenta ombro e apaga outros atores (`t03`) | Usar plano aberto direto com posições ancoradas ou só usar OTS quando o 1º plano fica desfocado na borda correta e sem boca à mostra |

### 3.2 Regras para a Cena Nunca Ficar "Morta", Engessada ou Fora do Lugar
1. **Cenários de referência 100% VAZIOS (`PLANTA_*` proibida):** nunca colocar personagens posando dentro da imagem do cenário; isso faz os atores ficarem olhando fixo para a câmera como bonecos. Travar posições via texto + marcos fixos (`mesa lateral`, `janela esquerda`, `porta central`).
2. **Plano 1 nunca começa em pose estática:** descrever uma sequência física contínua desde `0.0 s` (mexer em mecha de cabelo, apoiar mão, girar gelo na taça, ajeitar lapela) + movimento vivo no ambiente (ventilador oscilando, cortina balançando, vapor na máquina de espresso, folhas de palmeira).
3. **Quem só escuta precisa de ação corporal:** nunca escrever apenas `"stands looking hurt"` (`t03e` engessou o Rafael). Dar troca de peso, queda de ombros, olhar descendo ao objeto, piscadas e respiração.
4. **Closes sempre ancorados no espaço:** evitar closes soltos no nada (`u01c` Plano 3 flutuou em fundo cinza); ancorar sempre por OTS no ombro desfocado do parceiro ou citando paredes/móveis imediatos atrás.
5. **Reação em cadeia antes do corte:** em cenas cômicas ou de choque, a reação física (travar ombros, arregalar olhos, congelar taça no ar) deve começar **nos últimos `0.5 s` do plano do gatilho**, antes do corte para o close.
6. **Cenas cantadas (Suno):** além de `Audio Track:`, listar os segundos exatos das frases (`Beat 1: 0.28–3.38 s`, `Beat 2: 3.76–6.06 s`...), senão o Seedance segue o andamento lento de um piano em câmera lenta.

### 3.3 Fichas de Personagens, Diversidade, Silhueta e Aparência
* **Diversidade masculina real entre personagens do mesmo vídeo:** evitar gerar `protagonista`, `rival` e `mentor` com o mesmo cabelo, mesma barba e mesmo tom de pele. Diferenciar explicitamente (ex.: `RAF` claro-oliva cabelo castanho ondulado e evolução facial; `BRU` loiro-escuro de olhos claros **rosto liso sem barba**; `GAB` negro brasileiro com fade e barba desenhada).
* **Padrão de ficha `16:9` (3 painéis):** Rosto em close + Corpo frontal cortado no pescoço + Costas completas em **fundo neutro cinza** (nunca deixar quarto/hotel na ficha, para não vazar para a cena). *Nota:* o card `1:1` do Dreamina recorta visualmente as pontas na interface, mas o Seedance lê a folha `16:9` inteira com as costas incluídas.
* **Uniformidade feminina editorial/curvilínea:** quando ajustar silhueta curvilínea e altura da barra (`Adjust the hemline to sit high on the upper thigh`), aplicar a **mesma referência de altura** em todas as fichas femininas equivalentes fora da piscina (`F_VAN_REST`, `F_CAM_REST`, `F_BIA_REST`, `F_MAR`, `F_VIZ`) preservando rosto e identidade intactos.

### 3.4 Blindagem contra Moderação do Dreamina (`20114` / Community Guidelines)
* **Gatilhos reais que derrubaram geração (`u01e`):** somar na mesma cena em cima da cama **(a)** trecho literal da letra falando de tirar roupa (`"Tirei a camiseta"`, `"em cima de mim"`), **(b)** descrição explícita de beijo (`"mid-kiss"`, `"swooping down to kiss"`) com roupa de alcinha, e **(c)** ação de puxar barra da camisa para cima.
* **Como blindar:**
  * Em músicas cantadas, passar **só os `Beats (a-b s)`**, sem colar letra sugestiva no prompt de vídeo.
  * Manter o ator vestido sem puxar barra para cima; usar gestos seguros (ajeitar mecha atrás da orelha, puxar gola pelo lado).
  * Em beijos dramáticos em cena de piscina/vestido (`h2_t03`), escrever em tom de drama romântico adulto sem termos explícitos.
  * **Se um nó for bloqueado pela moderação, nunca insistir nele:** o nó fica marcado; criar sempre um **nó novo limpo**.

---

## 4. Áudio, Dublagem e Montagem para Anúncio

1. **Piscina vazia sem barulho de água:**
   * No prompt, descrever `completely still mirror-like pool water` e **nunca** gerar SFX com `"pool water lapping"`.
   * Na montagem (`montar.py`), zerar o canal ambiente extraído do take dentro da piscina (`bg_vol = 0.0`) para eliminar respingos inventados pelo Seedance, deixando no máximo uma brisa leve a `-41 dB` (ou usar áudio original seco quando solicitado).
2. **Sem trilha sonora inventada na geração:**
   * Usar `Production Audio:` com gravação seca de microfone boom no set. No `montar.py`, deixar `COM_MUSICA = False` / `COM_SFX = False` por padrão até o fechamento criativo.
3. **Áudio original × ElevenLabs vs. `--voice` nos Elementos:**
   * Com trilha-guia `.wav` cronometrada enviada por take, substituir pelas falas limpas do ElevenLabs quando o desvio for pequeno (`<= 0.35 s`) ou usar `--audio-orig` quando o cliente aprovar a naturalidade nativa da atuação.
   * Evitar lotar o limite de 10 áudios ligando `--voice` em todos os Elementos quando já vai uma guia completa cronometrada no take, pois múltiplas referências de áudio podem confundir o timing de lip-sync.
4. **Limpeza de erros de pronúncia/gagueira na montagem:**
   * Se a geração repetir sílaba antes da frase (*"pô, pô, Rafa"*), aplicar corte seco cirúrgico (`CORTES`) ligando o último frame do plano anterior direto no segundo *"Pô, Rafa"* (`10.39 -> 10.94`), sem criar salto artificial no meio de uma fala limpa.
5. **Higiene operacional no Dreamina:**
   * **Jamais excluir takes já gerados** — sempre criar versão incremental (`t01b..t01g`) na linha principal (`y = 0..2880`) e arquivar versões anteriores intactas em fileira própria (`y = 3800`) ou separar Hooks prontos em `y = -720`.
   * Se surgir `Unusual activity detected` (`20046`) via automação, **parar imediatamente** sem insistir para proteger a conta.

---

## 5. Checklist Obrigatório Antes de Escrever e Gerar

- [ ] **Copy / Hook:** Abre no segundo `0` já na humilhação pública (sem apresentação morna), com objeto físico único na mão, falas cruas de classe média alta BR e zero cenas repetidas de vídeos anteriores?
- [ ] **Coerência Interna:** Falas batem 100% com o vídeo no grupo (`"Gravei e joguei no grupo"` + `98 views`), com quem realmente aparece nos `{EL}` do take e com a iluminação real do cenário gerado?
- [ ] **CTA & Final:** Narração em 1ª pessoa + app visível na tela em 2 momentos + oferta clara com preço/prazo/garantia + pós-CTA coerente (protagonista sozinho no carro no T18 recebendo foto única da irmã)?
- [ ] **De onde a câmera grava:** Cada take especifica **altura/ângulo da câmera**, **lente (`28mm` aberta com headroom p/ chão, `35mm` média, `85mm` close)**, **eixo 180° (`ESQUERDA` vs `DIREITA`)**, **ordem exata dos atores** e **fundo real desfocado** em todo close?
- [ ] **Cafeteria / Carro / Elevador conferidos:** Café aponta **em diagonal para dentro do balcão** (não para o vidro da rua); Carro diferencia **`CARRO_NOITE_FRENTE` (motorista na DIREITA)** de **`CARRO_NOITE` (motorista na ESQUERDA)**; Elevador respeita **porta no centro-fundo**?
- [ ] **Higiene de Prompt:** Zero palavras negativas (`never`, `slowly`, `no music`, `camera lens`, `WIDE OPEN`), zero `"luminous"` em pele escura, zero `"Soundtrack:"`, zero `"reflection in glass"`, zero palavras ambíguas (`cane`), cenários de referência **100% vazios**, e ação contínua desde o frame `0`?
- [ ] **Pós-render (Anúncio):** Silêncios mortos iniciais aparados para a fala entrar em `< 1.2 s`, caudas mudas finais cortadas antes de cenário vazio/espera longa, zero água batendo em piscina vazia?
