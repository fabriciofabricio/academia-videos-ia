---
name: roteiro
description: Escreve o roteiro do vídeo com falas curtas, lista de takes e o teste de lógica de cada take. Use na etapa 2 de um projeto.
---

# /roteiro

Leia: `projetos/<nome>/projeto.json` (ficha), `marca.json` (promessas) e a seção de roteiro da receita do formato.
Anúncio longo ou novela de venda, em qualquer formato: leia **antes** `receitas/copy-novela-anuncio.md` (esqueleto com tempos, molde da §8 e checklist da §9). Público
feminino maduro: `receitas/copy-publico-maduro.md`. Fantasia romântica: `receitas/romantasia.md`.
Formato Seedance (novela/anúncio-história): leia também `receitas/seedance-copy.md` (protocolo de copy e direção, com os erros
de copy que já custaram retrabalho), `receitas/seedance-roteiros-base.md` (a estrutura das novelas que mais convertem),
`receitas/seedance-hook.md` (hook de conflito em grupo) e `receitas/seedance.md` §7c (CTA em narração). Exemplo de roteiro
pronto: `moldes/seedance/exemplos/ia13/ROTEIRO.md`.

1. Estrutura do anúncio-história: gancho nos primeiros 2 s, problema, virada com o produto, prova, chamada. Em anúncio longo, preencha
   primeiro o molde da `receitas/copy-novela-anuncio.md` §8 e mostre ao aluno: motor, ferida, mentor, mecanismo e payoff. Duração pela
   ficha: palavras ÷ ~150 a 180 por minuto.
2. Falas curtas, faladas, sem frase-fórmula de IA ("não é X, é Y", "muda X, não Y", "menos X, mais Y").
3. Lista de takes (Seedance: 7 a 14 s cada, 3 a 5 planos; Colab: cenas de 3 a 8 s), cada um num lugar só.
4. **Teste de lógica de cada take**, escrito: o personagem sabe o que o espectador sabe? Objetos, roupas e luz continuam
   de um take para o outro? Porta já aberta quando alguém entra? Diálogo com movimento (corte a cada ~3 s)?
5. Salve o texto em `projetos/<nome>/ROTEIRO.md` e as falas em `roteiro.json`:
   `{"falas": [{"id": "f01", "papel": "lucas", "texto": "[nervous] Tá! Tá ótimo!", "take": "T01"}]}`.
   As marcações de emoção entre colchetes vão em inglês.
6. Anúncio longo: passe o checklist da §9 da receita de copy. Mostre ao aluno o roteiro e o teste de lógica, e peça aprovação (⏸). Depois `kit/estado.py feita <nome> 2 "..."`.

Para ensinar o caminho manual: mostre o prompt que você usaria num chat comum ("Você é roteirista de anúncios... ficha:
... promessas permitidas: ... escreva ... e faça o teste de lógica de cada take") e explique cada parte.
