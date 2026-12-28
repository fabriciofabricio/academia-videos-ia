# Direção cinematográfica no Seedance: como escrever cada take

> **Animação 3D estilo Pixar (desde 24/12/2026):** siga `receitas/animacao-pixar.md`, que vence esta receita onde as duas discordarem (tabela da §13 de lá): atuação contida, no máximo 3 planos por geração, sem quadro-chave.

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11`, `ia12`, `ia13` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.


Vale para **todo take de Seedance**, de qualquer projeto, antes de mandar ao canvas. Criado em 11/12/2026 depois do ia12
`t13c`, quando os amigos sumiram da mesa no 1º plano e o barman fez coquetel fora do bar. O catálogo dos erros que já
obrigaram a gerar de novo está em `receitas/seedance-erros.md`. Leia os dois antes de escrever prompts.

Para **hook / cena de conflito em grupo num lugar só**, o método completo que o usuário aprovou (planta única para vários takes,
continuidade entre takes, luz amarrada à imagem, olhar nas mulheres, cabeça inteira, plano de baixo para cima, toque indireto)
está em `receitas/seedance-hook.md`.

O Seedance não sabe onde fica o que ele não vê escrito. Se o prompt não diz onde a câmera está, para onde ela aponta e quem
está em cada camada do quadro, ele inventa: tira gente da mesa, troca pessoas de cadeira, senta quem estava de pé, põe
o figurante no lugar errado. Dirigir é escrever tudo isso, em todo plano.

## 1. Antes de escrever: a planta do lugar (SET MAP)

Todo take abre o blocking com uma planta fixa, escrita como `SET MAP of {IMG:...}, fixed in every shot:`. Ela diz:

1. **A geografia:** o que fica à ESQUERDA, à DIREITA, ao FUNDO e do lado da câmera (bar, mesa, porta, espelho, balcão).
2. **Cada pessoa no seu lugar exato**, inclusive quem não aparece no plano. Se for mesa, diga cadeira por cadeira ("1st seat
   VANESSA, 2nd CAMILA...").
3. **Quem fica sentado, e até quando:** "all six friends stay SEATED in those exact seats the whole time".
4. **A área de trabalho de cada figurante:** "BARTENDER works only BEHIND that counter, with the counter between him and the
   aisle". O barman fica atrás do balcão, o barista atrás do quiosque e o barbeiro atrás da cadeira.
5. **O que aparece ao fundo para cada direção da câmera:** "whenever the camera points LEFT, the bar with BARTENDER behind the
   counter fills the background; whenever it points RIGHT, the full dinner table with the six seated friends".
6. **Objetos que vão ser usados:** onde estão no começo e onde ficam depois do uso.
7. **Quem entra e quem sai**, e por onde.

## 2. Cada plano: CÂMERA / QUADRO / AÇÃO

No `plano_takes.py`, use `P(início, fim, tipo, câmera, quadro, ação)` (ver `projetos/<nome>/ferramentas/plano_takes.py`, bloco
DIRIGIDOS). Isso gera o texto do plano:

`[a-b s] Shot N: <tipo>. CAMERA: <de onde, altura, lente, para onde aponta>. IN FRAME: <frente / meio / fundo, quem está em cada camada e onde>. ACTION: <o que acontece, com tempos>.`

- **CAMERA:** a posição física ("in the aisle at Vanessa's position at eye height", "on the dashboard pointing back at the
  driver's seat", "in the mirror's place"), a lente e a direção ("pointing LEFT toward the bar").
- **IN FRAME:** o que a câmera vê, camada por camada. Quem está nítido e quem está desfocado. Repita o estado das pessoas ao
  fundo ("the seated friends still in their seats") e a área dos figurantes ("BARTENDER behind the counter").
- **ACTION:** o que muda no plano, com os segundos da fala ("from 9.35 s", "until 14.63 s") e os sons sincronizados.

## 3. Regras de enquadramento (todas vieram de erro gerado)

1. **Close só com quem está colado na pessoa:** o vizinho de cadeira ou quem está de frente na conversa. Quem está em
   outro canto da sala ganha plano próprio (ponto de vista). Close com 4 ou mais nomes reorganiza a cena. *(t12e)*
2. **Plano aberto que mostra um grupo diz quem está nele, cadeira por cadeira.** Se escrever só "the table watching", o
   modelo esvazia a mesa. *(t13c)*
   Escrever os nomes não basta: o grupo tem de ser o ASSUNTO do plano. Enquadre ao longo da mesa, com os sentados grandes
   em primeiro plano e no meio, cada um com uma reação, e quem está em pé logo além. Grupo usado como fundo distante sai
   vazio. *(t13d)*
3. **Reação de grupo:** plano aberto com o MESMO enquadramento e as MESMAS posições do plano de abertura. *(t12e)*
4. **Conversa em espelho** (barbearia, provador, banheiro): plano a dois do lugar do espelho, com quem está sentado na frente
   e quem está de pé atrás. Close de uma pessoa só serve apenas para reação sem fala. *(v01c)*
5. **Quem fala fica de rosto em quadro durante a fala toda**, parado e com as mãos quietas. A ação grande vem antes ou depois.
   Fala longa = dois planos, com o rosto dele nos dois. *(v01b)*
6. **Personagem que fica em cena aparece em todo plano do lugar dele.** Nunca peça que ele gire de costas ou que a cadeira
   rode. *(v01)*
7. **Eixo de 180°:** cada pessoa fica sempre do mesmo lado da tela, em todos os takes da mesma cena. *(t01/t02)*
9. **Lado da TELA, nunca do corpo:** "on the RIGHT side of the frame". "His right shoulder" muda de lado conforme a câmera
   e faz a pessoa trocar de lado entre planos. *(v01d)*
10. **Tela que importa aparece:** se a reação depende do que está no celular, filme por cima do ombro com a tela verde parada,
   e a montagem põe o conteúdo real. *(t09b)*
8. **Fundo sempre descrito.** Plano sem fundo escrito sai cinza ou genérico. *(t02)*
11. **Um lugar por take.** Dois lugares parecidos no mesmo take viram um lugar só. No r02, o café e o buteco tinham o balcão
    do mesmo lado. Cada take abre com o que só aquele lugar tem (portas para a calçada, azulejo verde, piso hidráulico), e o
    cenário é descrito pela imagem dele e pela planta já usada, nunca de memória (eu escrevi "balcão de inox" num buteco de
    madeira e mármore). Exceção: o mesmo lugar visto de outro ângulo (a sala e o banheiro do mesmo apartamento, o carro por
    dentro e a rampa da garagem), com a planta dizendo que plano fica em cada um. *(r02)*
12. **A imagem de referência tem a hora do dia e o ângulo do plano.** O Seedance copia a luz e o ponto de vista da imagem:
    - cena de manhã precisa da imagem de manhã (APTO_SALA só existia à noite, e foi feita APTO_MANHA);
    - câmera no painel olhando para trás precisa da imagem dessa vista (CARRO_DIA era só de trás dos bancos, e foi feita
      CARRO_DIA_FRENTE);
    - a saída de um lugar precisa da imagem do lado de fora (GARAGEM_SAIDA).

    Antes do take, confira a imagem de cada direção de câmera e de cada hora do dia. *(c01, c03, c04)*
13. **Ninguém olha para a lente nem fala com ela**, nem no CTA (o usuário não gosta da quarta parede quebrada). O CTA é
    narração em off (seção 7). *(t18, t15b)*

## 4. Objetos de cena

- Quem pega um objeto larga ele no plano em que o uso acaba, e o prompt diz onde ("lays it face down on the table"). Os
  planos seguintes repetem onde ele está. *(t07f)*
- Celular mostrado a alguém é ENTREGUE a essa pessoa, com a tela para ela. A câmera vê o verso. *(v01b, t08)*
- Tela que precisa de arte na montagem vira tela verde (#00FF00) segurada parada.
- Para a pessoa se olhar, use a câmera frontal do celular e filme do lugar do celular. Vidro, geladeira e "reflection"
  falham. *(t07e)*
- **Coisas que se movem (porta de elevador, porta de carro, carro, máquina) obedecem ao tempo real.** Escreva:
  - a distância da pessoa ("only three quick steps away");
  - quanto a porta já fechou quando alguém reage ("still half open");
  - o gesto que segura a porta ("presses the door-open button and slides her hand into the gap");
  - que a porta reabre;
  - o instante em que a pessoa cruza a porta, em quadro;
  - a regra para o take inteiro: "The doors stay open until RAFAEL is fully inside".

  Ninguém aparece do outro lado de uma porta sem ter atravessado na tela. Se o tempo não fecha (a porta fecha antes de ele
  chegar), a cena não é possível: aproxime a pessoa ou atrase a porta. *(r06)*

### 4a. Celular (o objeto que mais deu erro)

Todo plano com celular responde por escrito a estas perguntas:
- **Quantos?** "ONE black smartphone". Dois celulares em quadro viram confusão.
- **Para onde a tela está virada, em TODO plano?** "screen facing him", "face up on the dresser, screen facing the ceiling",
  "face down in the cup holder". E não muda entre os planos. "Screen angled away" fez a tela trocar de lado no meio do plano
  *(t11)*.
- **Onde ele está quando não está na mão?** Em cima de quê, virado para cima ou para baixo.
- **O que chega?** Notificação é "TEXT MESSAGE: one short chime". "Chimes and lights up" seguido de pegar o celular vira
  LIGAÇÃO na tela *(t11)*.
- **A tela importa?** Tela verde (#00FF00) parada, com os dedos nas bordas, e a arte entra na montagem. Se a tela não importa,
  filme o verso ou deixe o aparelho abaixo do quadro, com a tela para a pessoa.
- **Selfie ou foto:** por cima do ombro, com a selfie ao vivo na tela, ou do lugar do celular. Nunca pelo espelho *(t09d)*.
- **Pegou?** Larga no plano em que o uso acaba e diz onde (bolso, mesa, porta-copos).

O auditor avisa: celular sem o lado da tela, toque sem "message" e "angled away".

### 4b. Roupa e acessório de trabalho como na vida real

Capa de barbeiro, avental, toalha e crachá: diga como a peça está presa e o que fica à mostra. "Whips the cape off RAFAEL" sem
dizer como a capa estava fez ela começar cobrindo o Rafael inteiro, cabeça e tudo. Escreva: "fastened snugly around his NECK, his
whole head and face fully visible above its collar". E o gesto real de tirar: solta o fecho na nuca e tira pelos ombros *(v02)*.

## 5a. Contato físico (mão, abraço, beijo, toque)

- Escreva sempre os DOIS nomes, a roupa de quem toca e onde ficam as mãos: "BIA's right hand laced in RAFAEL's left hand
  between their bodies", "BIA in her crimson mini dress". "She laces her fingers through his hand", sem o nome dela,
  deixa o modelo escolher a mulher. *(t14b)*
- Quem está perto e não participa fica com as mãos ocupadas e a uma distância dita: "VANESSA stands ALONE two steps away
  holding her small evening purse in both hands". Repita isso nos planos dela. *(t14b)*
- Quem fica no meio de duas pessoas é o ponto de risco: diga de que lado está o par dele.
- Toque mais ousado vai por imagem indireta, sem a palavra que o filtro barra: "his hand glides from her waist down over the
  curve below the small of her back and gives one playful squeeze". *(t13e)*

## 5. Gente viva

- "Stands upright and calm, looking ahead", "chin level" sem gesto = estátua *(v04c)*. Todo mundo em quadro tem um gesto
  pequeno e real (olha o painel, ajeita a alça, solta os ombros, troca o peso de perna).
- O que importa para a ação (porta, balcão, tela) aparece NO QUADRO e na imagem de referência. Com a câmera colada na porta, a
  porta nunca aparece e a parede do fundo vira porta *(v04c → imagem ELEV_TRAB_LADO, cabine vista de lado)*.

- Grupo ao fundo: escreva uma ação por pessoa, cada uma no seu ritmo (quem conta a história, quem ri, quem serve). Ponha
  o murmúrio e o brinde como efeito sonoro na trilha-guia. A exceção à regra "everyone else keeps lips closed" vai por
  escrito. *(t12d)*
- Reação a um estímulo (celular tocando, porta batendo) vai com o tempo marcado e o gesto: "at 5.80 s the phone buzzes;
  his eyes drop to it at once". *(v03b)*
- **Lógica dos personagens:** quem já conhece o protagonista não pergunta quem ele é. Os colegas que jantaram com ele
  comentam a mudança ("tá com uma aparência que transmite muito mais respeito"). Antes de cada fala, pergunte: "esse
  personagem sabe o que o espectador sabe?" *(v04)*
- Sem "slow/slowly" (vira câmera lenta), sem "stares/frozen" (vira estátua), sem frase negativa ("never X" põe o X na tela)
  e sem palavra ambígua ("cane chair" virou bengala). *(t08, revisão geral)*

## 6. Falas, narração e conserto de take

- **Falas:**
  - nada de reticências "…" no texto do ElevenLabs (a voz trava);
  - quem fala fica parado, com o rosto em quadro *(v01b)*;
  - **a voz nunca continua fora de quadro e a fala nunca é partida em dois planos** *(t13e: sem a boca na tela o Seedance
    embolou e repetiu a frase "em grego")*. Fala longa = close de quem fala → plano a dois por cima do ombro de quem ouve,
    a boca de quem fala sempre visível. A reação muda vem DEPOIS da fala, em plano próprio. Ação grande (toque, apalpada)
    também depois, num plano sem fala;
  - **protagonista nunca vira fundo pequeno** num plano cheio de outros homens: grande, nítido e com a roupa escrita em todo
    plano *(t12g: a Bia saiu de mão dada com outro homem)*;
  - **dois homens parecidos no mesmo take** (pele, barba, camisa social): o protagonista vem PRIMEIRO na lista de referências e
    a chave diz o que os separa (óculos, cor da roupa, sentado x andando). Nunca "the same man" *(t12h: o Felipe virou o par da Bia)*;
  - fala que mudou de tamanho empurra todos os planos seguintes: refaça os tempos no `filme.py`, a guia e o prompt *(v04b)*.
  - **a fala vai para a boca certa** *(t12f: a Vanessa falou a linha da Camila)*:
    - no plano da fala, só o rosto de quem fala aparece. Quem ouve fica de ombro, de nuca ou com o rosto escondido pelo cabelo;
    - se a fala começa com o NOME de quem ouve ("Vanessa… olha"), esse personagem nunca aparece de rosto nesse plano. O Seedance
      liga o nome à ficha;
    - escreva quem fala pela roupa e "VANESSA only listens, lips closed";
    - "boca livre" para a mesa (murmúrio, conversa de fundo) só nos planos SEM fala dita, contados um a um. Nunca um intervalo
      que alcance o plano da fala;
    - quem fala começa o plano já pronto (copo no lugar, inclinado). Não empilhe gestos nos 0,3 s antes da fala;
  - **quem está andando continua andando:** "stand together… both on their feet" parou o casal *(t12f)*. Escreva "keep walking
    … at an easy natural pace" em todo plano até ele chegar ao lugar dito.
- **Narração em off (CTA):**
  - vai na chave `vo`/`vo_ini` e **fica fora da trilha-guia**;
  - o Seedance recebe só ambiente e efeitos, e o prompt diz "Nobody speaks in this scene: every mouth stays closed";
  - o `montar.py` põe o arquivo do ElevenLabs no tempo exato;
  - as cenas são casadas com os segundos de cada palavra (`audio/palavras.json`);
  - formato do CTA: `receitas/seedance.md` §7c.
- **Conserto de take aprovado** ("de resto está perfeito"):
  - copie o prompt do take gerado palavra por palavra (`_derivar_final` no `plano_takes.py`) e troque só o trecho do erro,
    em todo plano onde ele aparece;
  - não "melhore" o resto: o que funcionou pode não funcionar de novo com outro texto;
  - o take gerado nunca é editado nem apagado: a versão nova ganha id novo (`t14b` → `t14c`) e o antigo vai para o arquivo
    com `nova_versao.py antigo=novo` *(t14c, r06b)*.
- **Recordação e montagem de cenas:** trechos de takes já gerados entram de graça (`RECAP` no `montar.py`). Os tempos saem dos
  prompts e precisam de ajuste fino depois que os takes estão gerados.

## 7. Checklist antes de mandar ao canvas

1. O take tem SET MAP com todo mundo, a área de trabalho dos figurantes e o fundo para cada direção da câmera?
2. Todo plano tem CAMERA / IN FRAME / ACTION?
3. Todo plano aberto com grupo diz quem está sentado e onde?
4. Algum close cita gente que não está colada na pessoa?
5. Todo objeto pego é largado, com lugar dito?
6. Quem fala está com o rosto em quadro, parado, durante a fala?
7. Algum figurante de trabalho aparece fora da área dele?
8. Tem "slow", "stares", "frozen", "reflection", "never" ou "without"?
9. A lógica da história fecha? Quem chegou está de pé ou no lugar certo, ninguém senta onde não devia, e quem já conhece o
   protagonista não pergunta quem ele é.
10. Cada take é um lugar só, e cada direção de câmera e hora do dia tem imagem de referência que bate?
11. Todo contato físico tem os dois nomes, a roupa de quem toca e as mãos de quem está perto ocupadas?
12. Toda porta ou coisa que se move tem tempo possível, e quem atravessa aparece atravessando?
13. Alguém olha ou fala para a lente? Quem olha para outra pessoa tem o alvo dentro do quadro ou num lado da tela dito, com a
    câmera de lado, e nunca com o alvo atrás da câmera (r02c: elas olharam para a lente).
13b. No plano de cada fala, só quem fala aparece de rosto? A fala começa com o nome de alguém que está no quadro? Alguma
    "boca livre" alcança o plano de uma fala? Quem anda segue andando? Alguma voz continua fora de quadro ou passa de um
    plano para outro (t13e)? O protagonista aparece grande e com a roupa escrita (t12g)?
13a. Todo plano com celular diz quantos, para onde a tela está virada, onde ele fica e se é mensagem (§4a)? Peça de
    vestir ou de trabalho está presa e mostrada como na vida real (§4b)?
13c. O lugar é social (festa, bar, café, salão, loja, rua, espera)? Então tem gente: cenário de referência POVOADO
    (`*_VIVO`) e o bloco "BACKGROUND LIFE" com cada grupo de figurantes na sua área fazendo a sua ação, os caminhos dos
    protagonistas livres, e o fundo REAGINDO quando a cena vira escândalo (olham, cochicham, filmam). Lugar público vazio
    parece falso *(ia13 h01)*.
14. Todo lado está escrito como lado da TELA?
15. Rode `python <projeto>/ferramentas/auditar_prompts.py <ids>`. Ela confere os itens 2, 4, 5, 7, 8, 10 (lugares), 11,
    12, 13 e 14. Os demais ficam com você.
