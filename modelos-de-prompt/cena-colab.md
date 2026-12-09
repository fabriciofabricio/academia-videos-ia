# Imagem de cena e prompt de movimento (Colab: Wan 2.2 e LTX-2.5)

No Colab, a imagem da cena é o **primeiro quadro** do vídeo. Por isso ela já tem que estar no começo da ação, limpa e com
uma ação só. O prompt de movimento diz o que acontece a partir dela.

## Imagem da cena
```
<BLOCO DE ESTILO do formato (estilos.md)>
<Quem está na cena, cada um com a ficha anexada: "first attached image = LUCAS: copy his face, hair and skin EXACTLY">
<Onde está o corpo de cada um (em pé no chão, atrás da mesa, a um passo da janela), para onde olha, o que segura e com qual
mão ("ONE single phone in his right hand, the left hand empty")>
<Enquadramento: plano, ângulo e lente ("TIGHT CLOSE-UP… only head, neck and top of shoulders, long lens")>
Keep faces and the key action in the upper two thirds. No text, no letters, no logos. Vertical 9:16.
```
Regras que vieram de defeitos reais (`receitas/acertar-de-primeira.md` §2):
- nada de reflexo ou vidro entre a câmera e o rosto;
- celular com a tela verde chapada #00FF00, virada para a câmera (o app entra por código);
- quem fala olha para quem ouve, e quem ouve fica de boca fechada;
- lugar que precisa estar vazio: "nobody else enters or sits down" no movimento.

## Prompt de movimento
```
<Uma ação simples, com direção clara>. <O que não muda: "the phone stays in the same place, its screen stays flat green">.
<Câmera: parada, na mão, avanço lento>. Nobody else enters.
```
- Uma ação por cena. A imagem é o ANTES da ação; o fim do clipe é a ação em curso.
- Nunca escreva "slowly": os modelos já saem lentos. Na montagem, acelere 1,15 a 1,3× os planos sem fala.
- O modelo de cada cena vem do `escolher_modelo.py` (`receitas/modelos-por-cena.md`).
