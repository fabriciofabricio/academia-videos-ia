# Modelos 3D grátis: como baixar da Kenney

A animação 3D do repositório monta o cenário com modelos prontos: árvores, casas, carroças, móveis, comida. Eles vêm da
**Kenney** (kenney.nl), um estúdio que publica milhares de modelos sob a licença **CC0**: domínio público, uso comercial
liberado, sem precisar dar crédito. Os modelos não vêm no repositório: cada pessoa baixa os kits que quiser usar.

## Passo a passo
1. Abra **https://kenney.nl/assets** no navegador.
2. No filtro de categorias, escolha **3D**. Cada cartão é um kit (um pacote com dezenas de modelos do mesmo estilo).
3. Clique no kit para ver as imagens. Bons para começar:
   - **Nature Kit**: árvores, pedras, flores, cercas, caminhos;
   - **Fantasy Town Kit**: casas, telhados, carroças, barracas, poço;
   - **Furniture Kit**: sala, quarto, cozinha e banheiro;
   - **Food Kit**: comida e utensílios;
   - **Castle Kit**: muralhas, torres, portões.
4. Clique em **Download**. A Kenney pergunta se você quer doar: o valor é opcional. Clique em **Continue without donating**
   (ou doe, se quiser apoiar) e o .zip baixa.
5. Mova o .zip para esta pasta (`assets/3d/`). Não precisa descompactar.
6. No terminal, na pasta do repositório:
   ```
   python animacao-3d/ferramentas/importar_kenney.py
   ```
   O importador descompacta, copia os modelos para a animação e escreve `assets/3d/CATALOGO.md`, com o nome de todos os
   modelos. Daí em diante, peça ao Claude Code: "monte o cenário com o que tem no catálogo".

## Os exemplos do curso
Os dois exemplos (`exemplo-gato` e `exemplo-castelo`) usam só o **Nature Kit** e o **Fantasy Town Kit**. Baixe esses dois para
rodar os exemplos no seu computador.

## Pelo Claude Code
Você pode pedir assim: "Quero um cenário de feira livre. Veja em kenney.nl/assets quais kits 3D têm barraca, frutas e caixotes,
me diga quais baixar e, quando eu salvar os .zip em assets/3d/, importe e me mostre o catálogo."
Quem baixa é você: o site pede um clique humano no Download.

## Outros sites
O importador aceita qualquer pacote de arquivos `.glb` (por exemplo, Quaternius e Poly Pizza). Antes de usar, leia a licença de
cada modelo: só CC0 dispensa crédito. Modelos com licença "CC-BY" pedem o nome do autor nos créditos do vídeo.

## O que fica no git
Só este guia. Os .zip, as pastas descompactadas e o catálogo ficam na sua máquina (estão no `.gitignore`).
