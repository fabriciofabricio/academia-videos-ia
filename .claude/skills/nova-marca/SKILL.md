---
name: nova-marca
description: Cria ou atualiza a ficha de uma marca e dos produtos a partir do site, com as promessas que podem ir no vídeo. Use quando o aluno disser 'nova marca', 'cadastrar produto' ou antes do primeiro roteiro de uma marca.
---

# /nova-marca

Por que existe: o vídeo só pode prometer o que o site do produto promete, lido no dia. Promessa inventada derruba o anúncio
e a confiança da marca.

1. Peça o site da marca e o link da página de cada produto.
2. Copie `marcas/_modelo/` para `marcas/<slug>/`.
3. Leia cada página (WebFetch) e salve o texto em `marcas/<slug>/produtos/<id>/pagina.md`.
4. Preencha o `marca.json` **só com o que a página diz**: promessa principal, benefícios, provas (números exatamente como
   escritos), oferta, frases da página. Dedução vai em `notas_do_claude`. Ponha a data em `lido_em`.
5. Peça ao aluno: o logo em PNG transparente (e a versão branca) e uma foto real de cada produto (`produtos/<id>/foto.png`).
6. Pronúncia: nome estrangeiro ou inventado vai em `pronuncia` (`[regex, grafia falada]`). Teste de ouvido na etapa de vozes.
7. Mostre a lista de promessas permitidas e proibidas e peça ok. Grave `MARCA=<slug>` no `.env` se for a marca padrão.

Pelo caminho manual (para ensinar): o aluno pode colar o texto da página no chat e pedir "liste só o que este texto promete,
com as palavras dele". O repositório guarda isso num lugar só, e todo roteiro lê dali.
