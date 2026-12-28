# Padrão de animação estilo Pixar (Seedance 2.5): dos personagens ao vídeo pronto

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11` a `ia22` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.

**Padrão da Academia desde 24/12/2026.** Nasceu do ia22 (novelinha cantada, 3 min 53 s, 137 planos, tudo em Seedance 2.5 draft 480p): a versão 6 foi
reprovada pelo diretor e a versão 7, feita com este método, foi aprovada.
Molde: `moldes/pixar/` (ordem dos comandos no `LEIA-ME.md` de lá). Projeto novo: `python kit/novo.py <nome> --formato pixar "Título"`.

Use em toda animação 3D estilo Pixar. São **dois modos oficiais**, com as mesmas fichas, a mesma atuação e a mesma montagem (§2):
**modo A**, com um vídeo base guiando o movimento, como no v7; **modo B**, sem vídeo base, com o quadro e a ação escritos (§7B).
Este guia cobre tudo, na ordem, e **vence os outros guias onde eles disserem o contrário** (lista na §13).
Roteiro e copy continuam em `receitas/copy-novela-anuncio.md` e `receitas/seedance.md` (§7c, CTA). Todo erro novo entra em `receitas/seedance-erros.md`.

**O vídeo base do modo A precisa ser seu ou licenciado para isso.** Sem um vídeo assim, use o modo B. O porquê está na §14.

---

## 1. O que foi feito de diferente (v6 reprovado → v7 aprovado)

Mesmo modelo, mesma resolução, mesma história, mesma música. O v6 voltou com a nota "reações estranhas, movimentos não naturais, os personagens também".
O pedido que levou ao v7: "quero a qualidade exata do vídeo base".

| | v6 (reprovado) | v7 (aprovado) |
|---|---|---|
| **De onde vem o movimento** | Do texto: gestos descritos um a um no prompt | **Do vídeo base**: o trecho correspondente entra no Seedance como vídeo-guia |
| **Atuação** | "Uma reação nova a cada meio segundo"; medido: cerca de 4x o movimento da base | Contida: uma emoção por plano, piscada lenta, boca fechada, corpo com peso |
| **Câmera** | "No ombro", balançando em todo plano | A da base: calma, só se move com motivo |
| **Quadro-chave** | Imagem de começo e de fim de gesto em cada plano (156 imagens no ChatGPT) | **Nenhum.** Só as fichas do elenco |
| **Rosto** | Cada quadro-chave redesenhava o rosto; o estilo mudava de um plano para outro | Vem só da ficha: o mesmo em todos os planos |
| **Desenho do personagem** | Caricato: olho grande, cachos loiros grossos ("pipoca") | Proporção humana, cabelo de fio fino e cor natural |
| **Prompt** | Longo, dirigindo cada gesto | Curto: elenco, quem é quem no clipe, o que troca, a fala |
| **Planos por geração** | 3 a 5, até dois lugares | **No máximo 3**; guia e geração com a mesma duração inteira (4 a 8 s) |
| **Fala** | Boca gerada e depois encaixada | Nossa voz final como áudio-guia, 1,4x mais lenta; a montagem acelera |
| **Como aprovar um take** | Medir "vida" (quanto se mexe) | Pôr o take ao lado da base nos mesmos instantes |
| **Meta** | Passar da base em movimento | Igualar a base |

**As três causas, em ordem de peso:**
1. **Movimento inventado por texto sai agitado e artificial.** Movimento copiado de uma animação de verdade sai certo. Essa troca sozinha resolveu câmera, reações, plateia e ritmo dos cortes.
2. **Quadro-chave briga com a ficha.** Cada imagem de começo de plano trazia um rosto um pouco diferente. Sem ela, a ficha manda sozinha.
3. **Ficha caricata vira personagem "slop".** Proporção humana e cabelo natural na ficha e no estilo global.

**Por que o vídeo-guia funcionou agora** (no hook v2 do mesmo projeto ele tinha vazado os personagens da base): o guia vai **limpo** (sem legenda, som nem marca),
cada pessoa do elenco entra como **elemento com ficha**, o prompt diz **quem é quem** no clipe (`RECAST`) e fecha com "Faces, hair and clothes come only from the
character sheets, never from the video".

---

## 2. Os dois modos

| | **Modo A: com vídeo base** | **Modo B: sem vídeo base** |
|---|---|---|
| Quando | Você tem um vídeo próprio ou licenciado com a marcação da cena (até filmado com o celular) | História original; plano que a base não tem; guia recusado pela moderação (20104) |
| De onde vem o movimento | Do trecho do vídeo base (`{VID}`) | Do texto: quadro, câmera e ações pequenas, escritos plano a plano |
| No `filme.py` | `PLANOS` + `GERACOES` com `planos=` → `seedance/takes_a.json` | `GERACOES` com `sem_base=` → `seedance/takes_b.json` |
| Prompt | `prompt_fatia()` (§7.3) | `prompt_sem_guia()` (§7B) |
| Como aprovar um take | Ao lado da base, nos mesmos instantes (`confere.py`) | Folha do take + medida de movimento (`vida.py`, `medir_filme.py`) |
| O quanto foi provado | Filme inteiro: 64 gerações, 137 planos | **Um plano** do v7 (plano 90, a segunda cena do táxi), dentro do filme aprovado |
| Precisão | Câmera, pose e corte saem iguais aos da base | O enquadramento sai próximo do pedido; cada tentativa varia mais |

**Igual nos dois:** fichas de proporção humana (§4), voz final antes de qualquer take (§5), estilo global de atuação contida (§7.2), nenhuma imagem de quadro-chave,
fala com voz-guia 1,4x mais lenta, fila de geração (§8), boca na voz (`labial.py`), montagem (§10) e conferência final (§11).

**Os dois convivem no mesmo filme.** No ia22, 63 gerações foram no modo A e uma no modo B; a montagem não distingue.

O modo B é onde o erro do v6 pode voltar, porque o movimento volta a nascer do texto. O que o protege: as ações são **poucas e pequenas**, e o filme é medido
contra o v7 antes de entregar (§7B.5). No seu primeiro vídeo pelo modo B, gere só o hook, confira e aprove antes de gastar com o resto.

---

## 3. A ordem, de ponta a ponta

Rode na raiz do repositório; `F` é `projetos/<nome>/ferramentas`. **Você edita um arquivo de dados só, o `F/filme.py`** (elenco, falas, planos, gerações).
A tabela é a do modo A. **No modo B** saem as etapas 1, 6, 7 e 9 (não há base para decupar, limpar nem recortar); só os áudios-guia da 9 continuam (`fatias.py voz`), e a 12 vira a §7B.5.

| # | Etapa | Comando | Sai | Só segue se |
|---|---|---|---|---|
| 1 | Decupar a base | `python F/planos_da_base.py video.mp4` | `fontes/ref/planos.json` (início e duração de cada plano) | os cortes batem com o vídeo |
| 2 | Roteiro: o que troca em cada plano | à mão, com o Claude | tabela plano → o que muda (produto, marca, roupa) | ⏸ roteiro aprovado |
| 3 | Fichas do elenco | `python F/fichas.py` + `chatgpt/chatgpt.py lote` | `seedance/imagens/<COD>.jpg` | ⏸ **fichas aprovadas** |
| 4 | Música ou vozes finais | Suno ou ElevenLabs | `audio/musica.mp3` e `audio/letra.txt` | é a versão definitiva |
| 5 | Tempo de cada palavra | `python F/alinhar.py`, depois `alinhar.py guias` | `audio/linhas.json`, `audio/tempos.json`, `audio/guia/sNN.wav` | cada linha cai no plano certo |
| 6 | Apagar a legenda da base | `python F/apaga_legenda.py teste 9.0`, depois sem argumento | `render/limpo/` | olhou em tamanho real: sem costura |
| 7 | Base no tempo da sua música | `python F/guia.py planos` | lista plano → início, velocidade | nenhum plano corre mais de 1,12x |
| 8 | Fatias e prompts | `python F/fatias.py tempos`, depois `json` | `seedance/filme.json`, `seedance/takes_a.json`, `takes_b.json` | soma dos quadros = duração do áudio |
| 9 | Vídeos-guia e áudios-guia | `python F/fatias.py guias` | `seedance/guias/Pnnnn.mp4` e `.wav` | guia tem a duração da geração; WAV também |
| 10 | **Teste: 1 fatia sem fala + 1 com fala** | `python F/fila.py --teto N Pxxxx Pyyyy` | 2 takes | ⏸ gasto aprovado; os dois passam na §9 |
| 11 | Gerar tudo | `python F/fila.py --teto N` | `seedance/takes/*.mp4` | sem 20046; uma fila por vez |
| 12 | Conferir cada take com a base | `python F/confere.py folha.jpg ids` | folha guia em cima, take embaixo | semelhança ≥ 0,45 em todo plano e olho na folha |
| 13 | Boca na voz | `python F/labial.py ids` | `mapa` no `escolha.json` | todas as palavras reconhecidas |
| 14 | Montagem | `python F/montar.py --previa`, depois `--versao v1` | `entregas/<nome>_v1.mp4` | §11 |
| 15 | Conferência final | `python F/verificar.py entregas/<nome>_v1.mp4` | relatório | tudo limpo, −14 LUFS |

---

## 4. Personagens (fichas)

A ficha é a única fonte de rosto, cabelo e roupa do vídeo inteiro. Erro aqui aparece em todos os planos.

### 4.1 Regras
1. **Proporção humana.** Olhos de tamanho normal, sobrancelha de espessura normal, nariz e queixo de gente. Cabeça grande e olho enorme saem caricatos no vídeo.
2. **Cabelo natural**, de fio fino, cor de cabelo de verdade. Cachos loiros grossos viraram "pipoca"; a correção foi escurecer para castanho com pontas caramelo.
3. **Pele macia e fosca, luz de um lado só**, metade do rosto em sombra suave. Nada de poro, fio de cabelo nítido, pele brilhante ou contorno de luz aceso: é o que "grita IA".
4. **Uma ficha por figurino**, sempre **edição da ficha aprovada** (anexo 1, "Change ONLY the outfit"). Do zero, o rosto muda.
5. **Expressão neutra e relaxada.** Sorriso largo ou careta na ficha vaza para os planos.
6. **Cintura para cima, cabeça inteira com folga, fundo cinza neutro desfocado, 4:5.** Sem texto, sem logo.
7. **Todo mundo que aparece mais de uma vez tem ficha**, inclusive figurante recorrente (segurança, motorista, DJ).
8. As fichas do exemplo saíram todas do ChatGPT (`chatgpt/chatgpt.py lote`, no máximo 8 abas). Escolha o motor vendo o limite de cada um e fique nele até o fim.

### 4.2 Pedido da ficha
`blocos_pixar.py`: `ficha("<quem é, cabelo, barba, roupa, expressão>")`. O **último anexo** é um quadro com a luz e o material que queremos
(`python F/fichas.py luz 12.5` tira o quadro do segundo 12,5 da base; no modo B, use um quadro de um vídeo seu já aprovado). O bloco diz que a pessoa do anexo é outra e não deve ser copiada.

### 4.3 Portão da ficha
- Ponha a ficha **ao lado de um rosto do vídeo base em tamanho real**: mesma maciez, mesma sombra, mesma proporção de olho.
- Todas as fichas do protagonista numa folha só: é a mesma pessoa em todas?
- ⏸ Aprovação antes de qualquer take.

### 4.4 O que ainda não foi testado
As 23 fichas do ia22 não eram uniformes: algumas eram closes tirados de cena, com expressão marcada, e uma era folha de três vistas. O vídeo saiu aprovado mesmo
assim, porque o estilo global (§7.2) pede proporção humana em todo take. Para o próximo vídeo, faça todas no formato da §4.1. O conjunto todo uniforme ainda não foi testado.

---

## 5. Música e voz

- **A voz final existe antes de qualquer take.** Trocar a voz depois é refazer as falas.
- História cantada: letra e estilo com a skill `/musica-cantada`, música no Suno. Diálogo falado: ElevenLabs, `eleven_v4` (`receitas/cantado.md` e a skill `/vozes`).
- `alinhar.py`: separa o vocal (Demucs), alinha com a letra e grava o tempo de cada palavra. As falas ditas em cena (entre aspas no `letra.txt`, listadas em `FALAS`) viram `audio/guia/sNN.wav`.
- No ia22, o nome do produto só aparece no fim.

---

## 6. O guia de movimento

### 6.1 Limpar a base
| O que há na base | O que fazer | Nunca |
|---|---|---|
| Legenda | `apaga_legenda.py`: LaMa reconstrói o fundo atrás das letras | Borrar: a faixa borrada vira uma costura horizontal que o Seedance copia na manga, no pescoço e na mão |
| Emblema, logo, letreiro | Apagar no guia (campo `emblema=True` do plano; caso difícil: função `limpa()` do `guia.py`) | Deixar: o modelo copia |
| Produto e rótulo de terceiro | Borrar a faixa (campo `borra=(y0, y1)`): passam só composição e movimento, e o prompt diz o que entra no lugar | |
| Rosto e boca | **Não tocar** | Borrar a boca: o borrão aparece no take |
| Som | Tirar; o guia vai mudo | |

Confira o guia **em tamanho real, na altura da legenda**, antes de gerar. No ia22 a primeira passada inteira (48 takes) foi refeita por causa da legenda borrada.

### 6.2 Pôr a base no tempo da nossa música
No `filme.py`, o campo `t` de cada plano diz em que segundo da nossa música ele começa. Com isso cada plano é esticado (interpolado por fluxo óptico) ou cortado.
- Se sobra base (mais de 1,12x), corta em vez de correr (o campo `pula` diz quanto pular no começo).
- Campo `base`: quando a nossa história pede outra ação, outro plano da base empresta o movimento.

### 6.3 Fatias
`GERACOES` no `filme.py`: grupos de planos vizinhos (`planos=(primeiro, último)`).
- **No máximo 3 planos por fatia.** Com 4 ou mais, o modelo inventa um plano no fim. Plano de menos de 0,5 s, ou corte rápido seguido de chicote: fatia de 2.
- **Duração inteira de 4 a 8 s, e o guia com exatamente a duração da geração.** Guia menor que o take atrasa o zoom e os cortes.
- Sobra de tempo: primeiro mais filmagem da própria base, depois desacelera tudo por igual.
- Fatia com fala: guia **e voz 1,4x mais lentos** ; a montagem devolve a velocidade. Em ritmo de rap o modelo não acompanha em tempo real.

---

## 7. Prompts

`blocos_pixar.py` tem os textos aprovados e a função `prompt_fatia()`, que refez letra por letra os 64 prompts do v7.
`python moldes/pixar/blocos_pixar.py` prova isso com os dois prompts reais que acompanham o molde: `moldes/pixar/exemplos/prompts-aprovados.json`.

### 7.1 O que entra em cada geração
- `{VID}`: o vídeo-guia da fatia. `{EL}`: as fichas de quem aparece. `{AUD}`: a voz, só se alguém fala.
- **Nenhuma imagem de quadro-chave.**
- Modelo `seedance_2.5_draft`, 480p, 9:16, 24 q/s.

### 7.2 Estilo global (`ESTILO_COM_GUIA`)
Diz cinco coisas, e cada uma já corrigiu um defeito: proporção humana; atuação contida em velocidade real ("no mugging, no grins, no nodding, no constant gesturing");
figurantes **só onde o clipe mostra** ("an empty place stays empty"); câmera calma e motivada; luz, cor e brilho do fundo **iguais aos do clipe**.

### 7.3 Anatomia do prompt de uma fatia
| Parágrafo | Conteúdo | Exemplo real (P0050) |
|---|---|---|
| `CAST` | Cada elemento com nome, idade, traços e roupa | `{EL:LEO7} = LEO (28, lean brown-skinned man, short fine dark-brown curls...)` |
| Som | Com fala: a voz é a faixa final, não regravar, de que segundo a que segundo, "in ONE breath", texto **sem pontuação**, tom. Sem fala: "The film is completely SILENT" | `From second 3.3 to second 7.2 DUDA says the line of {AUD}...` |
| `MOTION SOURCE` | "Recreate that clip SHOT FOR SHOT with OUR cast": número exato de planos e o segundo de cada corte; mesma câmera, lente, distância, poses e expressão quadro a quadro | `exactly 2 shots, cut at 3.2 s, no other shot and no other cut` |
| Planos | Uma linha por plano: `[início-fim] enquadramento + ação`, já com os nossos nomes e objetos | `[3.2-8.0s] close-up of DUDA, her whole head with the hair on both sides...` |
| `RECAST` | Quem é quem no clipe | `kneeling man = LEO, woman = DUDA, man in the sequin blazer = HOST` |
| `CHANGED ON PURPOSE` | Só o que troca: produto, marca, letreiro, roupa | `the microphone cube is one flat plain blue on every side` |
| Fecho | "quiet and true: only what the clip shows, nothing added" | |

**Não descrever gestos novos.** O que o clipe não mostra, o prompt não pede.

Frases que resolveram casos difíceis:
- Lugar vazio: "the corridor is completely EMPTY, he is alone, nobody behind him".
- Close em que o nosso personagem virou o da base: "is LEO of the sheet LMO7 and NOT the man of the video" + os traços que diferem.
- Cor que a base mostra no escuro: escrever a cor e a luz do plano.
- Roupa de baixo que herda a cor da blusa: "below the waist she wears pale light-BLUE DENIM JEANS..., there are no red trousers".
- Preto e branco: "the WHOLE picture is black and white... not one coloured pixel".
- Tela que recebe arte na montagem: `TELA_VERDE % "phone in his hand"`. Se há brilho na cena, a luz sai de **trás** do aparelho e a tela "never lights up and never changes".
- Movimento de câmera que o modelo repete: "only ONE whip pan, near the middle; after it the camera stays completely still".

### 7.4 Sem vídeo-guia
É o modo B: seção seguinte.

---

## 7B. Modo B: sem vídeo base

### 7B.1 Decupagem escrita (ocupa o lugar do vídeo-guia)
Uma linha por plano: em que segundo da música ou da voz ele entra, o lugar, o quadro, a câmera e a ação. Antes, a planta de cada lugar
(quem fica onde, de que lado vem a luz): `receitas/seedance-direcao.md`.

**Regra do contraste.** No v7, plano quieto é quieto de verdade e plano de ação tem ação. O v6 agitava todos. Ao decupar, marque cada plano:

| Tipo de plano | Quanto se mexe | Exemplos do v7 |
|---|---|---|
| Escuta, reação, fala em close, objeto na mão | Quase nada: um olhar, uma piscada, a respiração; câmera presa | táxi, close da Duda, Leo olhando o celular |
| Conversa a dois, plano médio | Pouco: cabeça que vira, sobrancelha, um gesto de mão | segurança, barista |
| Ação e deslocamento | Bastante, com a câmera acompanhando | subir a escada, ser puxado, levantar do sofá, festa |

Cerca de um plano em cada cinco do v7 é do primeiro tipo. No v6 eram 6%.

### 7B.2 Gerações (`sem_base=` no `filme.py`)
- Preencha `quadro`, `camera` e `acoes` de cada plano. `python F/fatias.py tempos` mostra a duração de cada geração e onde começa cada plano e cada fala:
  escreva as ações nesses tempos. Depois `python F/fatias.py json`.
- **Um plano por geração** é o caso gerado e aprovado. O molde aceita 2 ou 3 planos, mas esse texto ainda não foi gerado: teste em um take.
- A geração mínima é de 4 s. Plano mais curto que isso sai com sobra; a montagem usa o trecho certo (`ini` no `escolha.json`).
- Com fala, a voz-guia vai 1,4x mais lenta, como no modo A.

### 7B.3 Anatomia do prompt (`prompt_sem_guia()`)
Exemplo real, aprovado: `P0900p` em `moldes/pixar/exemplos/prompts-aprovados.json`.

| Parágrafo | Conteúdo | Do exemplo |
|---|---|---|
| `CAST` | Elenco com as fichas. Coadjuvante de rosto difícil ganha uma imagem só dele como reforço | `DRIVER is exactly the man of {IMG:Kdrv}: the same long narrow head...` |
| Som | Igual ao modo A | `From second 3.3 to second 5.7 DRIVER says the line of {AUD}...` |
| **Quadro** | Lugar; o que ocupa cada terço da imagem; onde está cada pessoa, de que lado, e o **tamanho do rosto**; a luz | `the windshield fills the middle of the frame, the dark-blue hood the lower third... his face the size of one sixth of the picture width` |
| `CAMERA` | De onde filma e o pouco que faz | `fixed on the hood, it only trembles a little with the road and drifts very slowly closer` |
| Ações | Trechos de 1,5 a 2,5 s; **uma ação pequena por pessoa** em cada um; escrever também quem fica parado | `LEO keeps looking ahead, head straight` |
| Fecho | `FECHO_SEM_GUIA` | `no waving hands, no big gestures, nobody leans over` |

- **O quadro vai em texto, sem imagem de começo.** No plano 90, a tentativa que começava de uma imagem nossa e a que usava a imagem só como lugar perderam para a de texto puro, que acertou a postura do Leo e o rosto do motorista.
- Estilo global: `ESTILO_SEM_GUIA` (o texto aprovado, trocando as duas frases que citam o clipe). O plano 90 foi gerado com o texto do modo A literal; a variação ainda não foi gerada.
- **Lugar com gente** (festa, arena, café): o protagonista continua contido; o fundo precisa de pessoas específicas com ação e de alguém cruzando o quadro. Textos aprovados no hook v5: `receitas/seedance-fundo-vivo.md` §1.
- **Zoom ou chicote** entre dois lugares: dentro do take, pela fórmula da §2 do mesmo guia. Nunca na edição.

### 7B.4 Gerar
`python F/fila.py --teto N [ids]`: a mesma fila serve aos dois modos. Sem guia, o mesmo prompt varia mais de uma tentativa para outra: nas cenas que importam, duas tentativas.

### 7B.5 Conferir sem ter a base ao lado
| Olhar | Como | Passa com |
|---|---|---|
| Rosto, mão, roupa | `python F/folha_takes.py folha.jpg ids` | o rosto da ficha em todos os quadros; anatomia certa |
| Quadro | a mesma folha | pessoas do lado e do tamanho pedidos |
| Atuação | a mesma folha | cada pessoa faz só o que foi escrito; quem devia ficar parado ficou |
| Fala | `python F/labial.py ids` | todas as palavras, cada uma uma vez |
| Um take | `python F/vida.py take <id>` | número coerente com o tipo do plano (§7B.1) |
| **O filme inteiro** | `python F/medir_filme.py render/previa.mp4` | na faixa do v7, longe do v6 |

Medidas dos dois vídeos entregues do ia22, nas mesmas 133 janelas de plano (quartil de baixo / mediana / quartil de cima):

| | Câmera | Movimento próprio | Planos calmos | Planos com 30% ou mais de quadros parados |
|---|---|---|---|---|
| **v7 aprovado** | 0,062 / 0,122 / 0,230 | 0,087 / **0,174** / 0,321 | **21%** | 19% |
| v6 reprovado | 0,119 / 0,219 / 0,343 | 0,161 / **0,345** / 0,653 | **6%** | 6% |

O v6 tinha o dobro do movimento próprio e quase nenhum plano calmo. **Um take não se aprova pelo número**: os takes aprovados do v7 vão de câmera 0,01 (fala no palco)
a 2,5 (levantar do sofá). O número vale para o filme; o take se aprova pela folha.

---

## 8. Gerar

- `python F/fila.py --teto N [ids]`: três por vez, espera o guia de cada fatia, pula o que já baixou e para no teto de créditos. Uma fila por vez no computador.
- Prompt mudou = letra nova (`LETRA` no `filme.py`). Nunca apagar nó no canvas.
- **Testar antes:** uma fatia sem fala e uma com fala. Só gerar o filme depois que as duas passarem na §9.

| Código | O que é | O que fazer |
|---|---|---|
| 20107 | Som inventado, sem cobrança | Repetir; a fila já libera sozinha |
| **20104** | **A moderação recusou o vídeo-guia** | **Parar. Não reenviar nem alterar o clipe para passar no filtro.** Usar um take já aceito ou gerar o plano pelo modo B (§7B) |
| 20046 | Trava da conta | Parar tudo (`seedance/PARAR_GERACAO`) |
| Falha em toda tentativa | Falta ler o código | `dreamina-canvas operation wait <submitId>` mostra o `serviceCode` |

---

## 9. Conferir cada take (modo A)
No modo B não existe guia para pôr em cima: use a §7B.5.

`python F/confere.py folha.jpg P0010a P0040a ...` → guia em cima, take embaixo, 14 instantes iguais, e a semelhança de composição de cada plano.

| Olhar | Passa com |
|---|---|
| Semelhança por plano | ≥ 0,45. Abaixo disso o plano foi inventado |
| Cortes | No mesmo instante do guia; nenhum plano a mais no fim |
| Pose, expressão, piscada | Iguais às do guia, no mesmo instante |
| Rosto | O da ficha, em todos os planos; nunca o da base |
| Fundo | Mesma gente, mesma luz; lugar vazio continua vazio |
| Marcas e letras | Nenhuma |
| Fala (`labial.py`) | Todas as palavras reconhecidas, cada uma uma vez |

- Dois takes do mesmo guia ficam alinhados quadro a quadro. Um plano bom em cada: junte as metades com um corte seco em vez de regerar.
- Reprovou: procure o sintoma em `receitas/seedance-erros.md` §I, conserte só aquilo, letra nova.
- Dúvida sobre "está agitado demais?": `vida.py` mede câmera e movimento próprio; `par.py` põe base e filme lado a lado em qualquer trecho.

---

## 10. Montagem

`python F/montar.py --previa` primeiro, depois `--versao v1`. A versão final leva 10 minutos ou mais: use `--separado`, que roda como processo independente e continua mesmo se você fechar o Claude Code.
- Cada plano já sai da fatia no tempo da música. O corte real é achado no salto entre quadros do take, perto do instante previsto.
- Ajuste por plano em `escolha.json`: `src` (outro take), `ini`, `v`, `mapa` (boca → palavra cantada), `tela`, `borra`, `some`, `placa`.
- **Duração de cada plano = número de quadros.** A soma dos quadros é igual à duração do áudio, senão a boca desliza até o fim.
- **Telas** (celular, TV, telão): arte por código (`telas.py`) encaixada na tela verde (`rastreio.py`). TV que passa da borda do quadro, tela coberta por brilho e letreiro errado: `exemplos/casos_de_tela.py`.
- **Legenda:** a palavra cantada fica amarela e pula (`legenda.py`); altura por plano no campo `leg`, para não cobrir tela nem rosto.
- Acabamento leve: redução de ruído suave e escala. **Sem nitidez, sem zoom, tremor ou transição de editor.** O movimento vem todo do take.
- Som a −14 LUFS.
- Correção pequena depois de entregue: troque só o plano com defeito e monte com `--versao v2`. Os planos que não mudaram são reaproveitados, e a versão anterior fica guardada.

---

## 11. Conferência final

`python F/verificar.py entregas/<nome>_v1.mp4` confere tudo de uma vez:
- nenhum corte seco dentro de um segmento e nenhum quadro do plano vizinho sobrando numa emenda. Ele lista pontos **para olhar**: no v7 aprovado acusou 6, todos
  chicotes ou clarões normais;
- número de quadros, duração, trecho preto ou parado, volume e pico.

`python F/medir_filme.py entregas/<nome>_v1.mp4` compara o movimento com o do v7 (tabela da §7B.5).

Depois, de olho: marca só onde o roteiro manda; nenhum produto, letreiro ou emblema da base; legenda fora de telas e rostos.
Ouça o vídeo inteiro uma vez. O relatório de entrega diz o que **não** foi conferido e onde o resultado ainda difere do pedido.

---

## 12. Números reais do ia22 v7

- 137 planos da base → **64 fatias**, 304 s gerados para 233 s de filme; 11 fatias com fala.
- **133 takes gerados (640 s) para usar 64**, cerca de 2 por fatia. Quase metade foi a primeira passada, refeita por causa da legenda borrada no guia.
  Com o guia limpo desde o começo, a previsão é de 1,2 a 1,4 take por fatia. É estimativa: o método ainda não rodou do zero num vídeo novo.
- Nenhuma imagem de quadro-chave. No v6 tinham sido 156.
- Dois trechos tiveram o guia recusado pela moderação (20104): um usa um take aceito antes, o outro foi feito pelo modo B.
- Movimento medido no vídeo pronto (tabela da §7B.5): mediana de movimento próprio 0,174, contra 0,345 do v6; 21% de planos calmos, contra 6%.
- Crédito: o `orcar` mostra menos que o gasto real; no hook, o draft 480p custou cerca de 160 créditos por segundo gerado. Conferir o saldo antes e depois.

---

## 13. Onde este guia vence os outros

| Outro guia diz | Aqui |
|---|---|
| Quadro de começo e de fim por plano (`receitas/seedance-cli-e-contas.md`) | Sem quadro-chave. Rosto natural e luz entram pelas **fichas**: `receitas/seedance-rosto-e-luz.md` |
| `receitas/seedance.md`: 3 a 5 planos por geração, prompt de animador | No máximo 3 planos; não descrever gestos. Roteiro, vozes e CTA de lá continuam |
| `receitas/seedance.md` §4: atuação de animador, pose exagerada | Atuação contida, nos dois modos. A anatomia do prompt sem base é a da §7B.3 |
| `receitas/seedance-fundo-vivo.md`: fundo vivo e transição dentro do take | Valem no modo B, só para o fundo e para a passagem entre lugares |
| `receitas/seedance-excelencia.md`: câmera quase parada | Concorda, mas a câmera aqui é a do clipe |
| "Vídeo da referência como guia vaza os personagens" | Não vaza com guia limpo + fichas + `RECAST` |

---

## 14. Antes de publicar

No modo A o resultado fica **muito perto do vídeo base**: mesma história, mesmos planos, mesmos movimentos. Trocar elenco, marca, letreiros e produto reduz o risco
e não o elimina. Se a base for de outra pessoa ou marca, o anúncio pode ser denunciado por direito autoral e sair do ar.
- Use como base um vídeo seu, um que você tem licença para refazer, ou uma encenação filmada com o celular (duas pessoas marcando a cena já servem de guia de movimento).
- Sem isso, use o modo B: a história, os planos e os movimentos nascem do seu roteiro.
