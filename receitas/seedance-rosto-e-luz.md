# Rosto natural e luz de cinema nas fichas (animação 3D)

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11` a `ia22` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.

O que faz um rosto 3D "gritar IA" e como pedir a imagem certa. Vale para as **fichas** da animação Pixar (`receitas/animacao-pixar.md` §4), que são a única fonte de
rosto do vídeo. O molde `pixar` já traz estes blocos em `fichas.py` e `blocos_pixar.py`; leia isto para entender e para corrigir uma ficha que não passou.

**A resolução não era o problema.** O mesmo hook foi refeito três vezes em 480p: a diferença entre reprovado e aprovado estava na imagem que entrava no Seedance e na luz pedida nela.

## 1. Rosto natural (o "grito de IA")
Compare sempre o rosto em tamanho real, lado a lado com a referência. No ia22 o defeito **já estava na imagem do ChatGPT**; o
Seedance só repetiu. O conserto é na imagem.

| Sinal de IA | Como é num filme |
|---|---|
| contorno azul/branco aceso em volta do cabelo | a borda do cabelo derrete no fundo |
| luz frontal chapada | uma lâmpada macia de lado; o rosto cai para a sombra na mandíbula e na têmpora |
| blush pintado, nariz e orelha vermelhos | pele de um tom só, fosca |
| cada cacho ou mecha com brilho próprio | cabelo é uma massa escura; os fios são só sugeridos |
| sobrancelha preta de borda dura | marrom-escura, pontas esfumadas |
| branco do olho aceso, olho arregalado, linha d'água brilhando | branco acinzentado, pálpebra sobre a íris, um brilho pequeno |
| preto fechado, contraste alto | preto levantado e leitoso |
| tudo em foco (cabelo, roupa, microfone) | só olhos e boca nítidos |
| boca mexe e o resto do rosto fica parado | testa, pálpebra, nariz e boca mudam juntos, com assimetria |

Medidas do ia22 (rosto, referência x versão reprovada):
preto p5 **23 x 12** (Duda); detalhe médio do Leo **2,5 x 4,3**; variação de cor na pele do Leo **5,1 x 9,8**; luminosidade da pele dele **39 x 47**.
Na versão 3 o Leo foi para detalhe 2,7, preto 17 (igual à base) e luminosidade 37. Alvo: ficar a até 20% da referência em cada linha.

### Bloco para colar no pedido de imagem (ChatGPT)
Anexos: 1º a ficha atual; depois as fichas aprovadas do resto do elenco; **por último** um quadro de referência que serve só de LUZ E MATERIAL.
```
The LAST attached image is the LIGHT AND MATERIAL target only: copy its exposure, softness, contrast, skin rendering, hair rendering and
focus. Its person is somebody else: do not copy that identity.
ONE big soft lamp slightly above and to one side; the face turns gently from light into shadow toward the jaw, the temples and the neck.
Skin is matte satin of ONE even hue, nose and ears the same colour as the cheeks, blush barely perceptible.
Hair is one soft dark mass: strands and curls only suggested, low contrast, its outer edge melts softly into the background.
Eyebrows soft brown-black with feathered ends. Upper eyelids rest naturally over the irises, eye whites greyish and shaded by the lids,
ONE small catchlight, fine soft lashes. Lips matte with one faint sheen.
Blacks lifted and milky, overall contrast low, highlights few and small, colours slightly muted.
Shallow depth of field: only the eyes and mouth are truly sharp; hair ends, shoulders and props fall softly out of focus.
```
Ficha nova = código de elemento novo no Seedance (`LEO7` no lugar de `LEO6`), porque o estado guarda o elemento pelo código.

## 2. Luz que se comporta como luz
Toda fonte forte (neon, telão, tela de celular, vitrine, farol) **estoura, vaza e tinge** o que está perto. Sem isso o plano fica recortado.
No telão do ia22 a base tinha teto [47,31,60] e público [91,73,119] tingidos de rosa; o nosso estava em [18,15,48] e [50,44,89].
- a fonte estoura no branco e tem halo largo da própria cor;
- imagem DENTRO de um telão é vista através do brilho: leitosa, contraste baixo, preto levantado, tudo tingido;
- o ar tem névoa fina, e o fundo distante perde contraste e recebe a cor da luz;
- pele, cabelo e roupa perto da fonte recebem a cor dela.
```
LIGHT BEHAVES LIKE REAL LIGHT: the <colour> <source> is the strongest light in the room. It blooms: a wide soft halo spills over its edges
and over everything near it. The air is hazy; far blacks are lifted and tinted by that light; skin, hair and clothes near it take its colour.
```

## 3. Personagem afiado demais
Nitidez não faz personagem bom. O que deixa a cara de "slop" e o que pôr no lugar:

| Tirar | Pôr |
|---|---|
| sobrancelha arqueada e desenhada | quase reta, meio bagunçada |
| olho delineado, enorme | pálpebra simples, olho de tamanho humano |
| mandíbula e nariz de aresta | rosto oval, bochecha cheia, queixo redondo |
| corrente e fios nítidos | cabelo em ondas soltas de fio fino, pele lisa e fosca |
| contorno de néon | luz larga e macia, só de um lado |

- Anexe os colegas de elenco ("same film, same stylisation") e deixe fora a versão antiga dele, que puxa de volta.
- Mude só a cabeça de uma imagem aprovada com "keep everything IDENTICAL, redraw ONLY his head".
- Trocou o rosto, troque em tudo: takes e artes de celular em que ele aparece.
- Antes dos takes, ponha **todas as fichas do protagonista numa folha só**: é a mesma pessoa, no mesmo estilo de desenho?

## 4. Lista antes de aprovar a ficha
- [ ] algum rosto com contorno aceso, blush pintado ou olho branco demais?
- [ ] o cabelo é uma massa ou uma coleção de mechas brilhando?
- [ ] só olhos e boca estão nítidos?
- [ ] a ficha ao lado de um rosto da referência, em tamanho real, parece do mesmo filme?
