---
name: seedance
description: Planeja e gera os takes no Seedance 2.5 pelo Dreamina: trilha-guia, prompt de animador, fila de um take por vez e conferência. Use nas etapas 7 a 9 do formato seedance.
---

# /seedance

Leia `receitas/seedance.md` (método) e `seedance/LEIA-ME.md` (operação). As ferramentas do projeto são a cópia do molde do
ia11 em `projetos/<nome>/ferramentas/`: adapte os blocos marcados no `moldes/seedance/LEIA-ME.md`.

1. **Trilha-guia (etapa 7):** troque os `TAKES` e `EFEITOS` do `filme.py` pelo seu roteiro (os ids das falas são os do
   `roteiro.json`) e rode `python projetos/<nome>/ferramentas/trilhas_guia.py`. Níveis: fala −22, efeito −30, ambiente −38 LUFS.
2. **Prompt de animador:** adapte o `plano_takes.py` (elementos, imagens, planos) seguindo `modelos-de-prompt/take-seedance.md`. Regras obrigatórias: 3 a 5 planos de 1,5 a 4 s, Plano 1 já com ação contínua (sem pose estática), objetos reais do cenário em movimento, OTS/âncora espacial em closes, câmera parada `>= 0,3 s` antes da fala e **texto 100% positivo** (proibido `"never slow motion"`, `"never at the camera lens"`, `"eyes WIDE OPEN"`, `"no subtitles"`, `"no green"` e `"Soundtrack:"` em diálogo — use `Production Audio:` para áudio seco ou `Audio Track:` com os segundos exatos `Beat 1 (a-b s)...` no cantado, sem letras sensíveis de moderação). Rode-o: sai `seedance/takes.json`.
3. `python seedance/dreamina.py preparar projetos/<nome>/seedance/takes.json --ids u01` e `orcar` (nada disso gasta).
   Mostre o custo ao aluno e peça ok com teto (`--teto`) antes de gerar em `seedance_2.5_draft` (480p). Só promova para 1080p após aprovar o rascunho (validade de 7 dias).
4. **Take 1 (etapa 8):** `python projetos/<nome>/ferramentas/fila.py projetos/<nome>/seedance/takes.json u01`. Folha de
   quadros do take e conferência da fala (`seedance/conferir_take.py`). Itere com id novo (u01b, u01c) até ficar perfeito (⏸).
5. **Fila (etapa 9):** os outros takes, um por vez. Planeje ~20 por dia. Erro 20114: reescreva a ação. Erro 20046: pare.

Para ensinar o caminho manual: mostre o prompt de um take inteiro e como subir as referências no canvas do Dreamina à mão.
Depois mostre que o `preparar` + `fila` fazem o mesmo para todos os takes, conferindo cada um.
