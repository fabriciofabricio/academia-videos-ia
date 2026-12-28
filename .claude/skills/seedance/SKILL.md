---
name: seedance
description: Planeja e gera os takes no Seedance 2.5 pelo Dreamina: trilha-guia, prompt de animador, fila de um take por vez e conferência. Use nas etapas 7 a 9 dos formatos seedance e pixar.
---

# /seedance

## Formato `pixar` (animação 3D)
Siga `receitas/animacao-pixar.md` e a tabela de comandos do `projetos/<nome>/ferramentas/LEIA-ME.md`; o resto desta skill é dos outros estilos.
1. Pergunte se o aluno tem um vídeo base próprio ou licenciado: com ele, modo A; sem ele, modo B.
2. Preencha só o `ferramentas/filme.py` (elenco, falas, planos, gerações). `fatias.py tempos` mostra os segundos; `fatias.py json` escreve os prompts.
3. `orcar` e ok do aluno (⏸), depois o teste de duas gerações: uma sem fala e uma com fala. Confira com `confere.py` (A) ou `folha_takes.py` + `vida.py` (B).
4. Só então o lote: `fila.py --teto N`. Código 20104: não reenvie nem altere o vídeo-guia; faça o plano pelo modo B. Código 20046: pare tudo.

## Outros estilos
Leia `receitas/seedance.md` (método) e `seedance/LEIA-ME.md` (operação). Antes de escrever qualquer prompt de take, leia
`receitas/seedance-direcao.md` e `receitas/seedance-erros.md`; hook/conflito em grupo: `receitas/seedance-hook.md`. O exemplo
mais completo de prompt dirigido (SET MAP, CAMERA/IN FRAME/ACTION, luz por lugar, figurantes "BACKGROUND LIFE", fala longa
partida na pausa, versão nova de nó) é `moldes/seedance/exemplos/ia13/takes_ia13.py`. As ferramentas do projeto são a cópia do molde do
ia11 em `projetos/<nome>/ferramentas/`: adapte os blocos marcados no `moldes/seedance/LEIA-ME.md`.

1. **Trilha-guia (etapa 7):** troque os `TAKES` e `EFEITOS` do `filme.py` pelo seu roteiro (os ids das falas são os do
   `roteiro.json`) e rode `python projetos/<nome>/ferramentas/trilhas_guia.py`. Níveis: fala −22, efeito −30, ambiente −38 LUFS.
2. **Prompt de animador:** adapte o `plano_takes.py` (elementos, imagens, planos) seguindo `modelos-de-prompt/take-seedance.md`. Regras obrigatórias: 3 a 5 planos de 1,5 a 4 s, Plano 1 já com ação contínua (sem pose estática), objetos reais do cenário em movimento, OTS/âncora espacial em closes, câmera parada `>= 0,3 s` antes da fala e **texto 100% positivo** (proibido `"never slow motion"`, `"never at the camera lens"`, `"eyes WIDE OPEN"`, `"no subtitles"`, `"no green"` e `"Soundtrack:"` em diálogo — use `Production Audio:` para áudio seco ou `Audio Track:` com os segundos exatos `Beat 1 (a-b s)...` no cantado, sem letras sensíveis de moderação). Rode-o: sai `seedance/takes.json`.
   Todo take leva o SET MAP do lugar e, em lugar social, o bloco "BACKGROUND LIFE" (figurantes com área e ação; o fundo
   reage nas cenas de escândalo). Sem toque no corpo (20105). Rode `python projetos/<nome>/ferramentas/auditar_prompts.py`
   e resolva os achados antes de seguir.
3. `python seedance/dreamina.py preparar projetos/<nome>/seedance/takes.json --ids u01` e `orcar` (nada disso gasta).
   Mostre o custo ao aluno e peça ok com teto (`--teto`) antes de gerar em `seedance_2.5_draft` (480p). Só promova para 1080p após aprovar o rascunho (validade de 7 dias).
4. **Take 1 (etapa 8):** `python projetos/<nome>/ferramentas/fila.py projetos/<nome>/seedance/takes.json u01`. Folha de
   quadros do take e conferência da fala (`seedance/conferir_take.py`). Itere com id novo (u01b, u01c) até ficar perfeito (⏸).
5. **Fila (etapa 9):** os outros takes, um por vez. Planeje ~20 por dia. Erro 20114: reescreva a ação. Erro 20046: pare.
   Conta com Ilimitado e site recusando o Chrome de automação: `python seedance/fila_uia.py <takes.json> <fila.txt>` gera
   clicando no Chrome normal do aluno (receitas/seedance-cli-e-contas.md, "Gerar clicando no seu Chrome normal").
6. **Revisão de cada take:** `python projetos/<nome>/ferramentas/folha_real.py <id>` (planos reais) + conferência da fala.
   Defeito → procure o caso em `receitas/seedance-erros.md`, conserte o mínimo, id novo (`seedance/nova_versao.py
   <takes.json> antigo=novo`, o take antigo nunca é apagado), auditor, e registre o caso novo na tabela.
   Board do canvas: o `preparar` deixa no padrão (fichas principais à esquerda, uma cena por linha via campo `"cena"`,
   figurantes à direita, versões antigas embaixo); confira com `seedance/dreamina.py organizar <takes.json> --ver`
   (receitas/seedance.md §5b).

Para ensinar o caminho manual: mostre o prompt de um take inteiro e como subir as referências no canvas do Dreamina à mão.
Depois mostre que o `preparar` + `fila` fazem o mesmo para todos os takes, conferindo cada um.
