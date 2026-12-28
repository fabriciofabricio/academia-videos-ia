---
name: imagens
description: Gera fichas de personagem, cenários, produto e efeitos em lote pela conta do ChatGPT ou do Gemini do aluno. Use nas etapas 5 e 6.
---

# /imagens

Leia antes: `receitas/acertar-de-primeira.md` (seções 0 e 2) e os modelos em `modelos-de-prompt/`.

1. **Pergunte o motor** (ChatGPT ou Gemini) mostrando o limite: `python chatgpt/chatgpt.py contas` e
   `python gemini/gemini.py contas`. Fichas e cenas saem do mesmo motor.
2. **Fichas primeiro (etapa 5).** Para cada personagem: retrato (meio corpo, fundo cinza) e depois a folha de 3 painéis
   (frente, perfil, costas) usando o retrato como anexo. Uma ficha por roupa. Monte o lote em
   `projetos/<nome>/lote-imagens.json` (formato em `gemini/LEIA-ME.md`) e rode:
   `python chatgpt/chatgpt.py lote projetos/<nome>/lote-imagens.json --so R1,R2` (ou `gemini/gemini.py lote ...`).
   **Pare e peça aprovação (⏸).**
   Formato `pixar`: a ficha é outra (cintura para cima, um rosto só, proporção humana, 4:5). Use `ferramentas/fichas.py` e `receitas/animacao-pixar.md` §4; rosto
   com cara de IA: `receitas/seedance-rosto-e-luz.md`. Esse formato não usa cenário nem quadro inicial.
3. **Etapa 6.** Cenários 9:16 (um por lugar): vazio só para lugar PRIVADO (quarto, banheiro, consultório). Lugar SOCIAL
   (festa, bar, café, salão, loja, livraria, rua, sala de espera) é gerado vazio e depois EDITADO para `<LUGAR>_VIVO` (anexo =
   o vazio, `FIM_LUGAR_VIVO` do `estilo_imagens.py`) com figurantes de área e ação fixas, deixando livres os lugares e
   caminhos dos protagonistas (exemplo: `CENARIOS_VIVOS` em `moldes/seedance/exemplos/ia13/imagens_ia13.py`). Lugar
   público vazio parece falso: o vídeo copia o vazio. Depois: produto a partir da foto real (anexo
   `marca/produtos/<id>/foto.png`, copiada da marca pelo `kit/novo.py`; sem ela, peça a foto ao aluno), referência de cada
   efeito. Faça a **auditoria take a take**: liste o que cada take exige do lugar (porta à vista, TV ligada, cor do sofá) e
   confira em cada imagem. Toda imagem em que o produto aparece leva a foto como anexo.
4. **Formatos do Colab:** o quadro de cada cena sai do `roteiro.json`/`cenas.json`: o primeiro quadro do plano, já no começo
   da ação, uma ação só (`modelos-de-prompt/cena-colab.md`). Quadros de meio e fim são edição do começo (anexo = começo).
5. Antes de rodar, passe cada prompt pela lista de defeitos de `receitas/acertar-de-primeira.md` §2 (reflexo na frente do
   rosto, celular sem tela verde, quem ouve de boca aberta, texto na imagem, coadjuvante sem ficha anexada).
6. Revisão:
   - modo econômico: monte a folha de revisão e peça que o aluno descreva o que está errado;
   - modo completo: abra a folha e confira você mesmo.
   Para corrigir, crie um item novo com código novo (`E01` → `E01b`), a imagem anterior como anexo e o prompt "keep it
   IDENTICAL, change ONLY ...". Assim a versão anterior não se perde. Rode só ele: `--so E01b`. Uma versão por vez, só do
   que foi apontado.
7. Ao terminar a rodada, rode `contas` de novo e diga quanto ela gastou do limite.

Para ensinar o caminho manual: escreva o prompt completo no chat, explique cada bloco (estilo, personagem com a ficha anexada,
lugar, ação no começo, enquadramento, "keep faces in the upper two thirds", 9:16) e deixe o aluno colar no ChatGPT ou no
Gemini. Depois mostre que o lote faz as 30 imagens sozinho, pela mesma conta.
