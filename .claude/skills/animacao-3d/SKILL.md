---
name: animacao-3d
description: Animação 3D (formato animacao3d) — modelos grátis da Kenney, cenário, personagem 2D e câmera no Remotion, stills, render e montagem. Use nas etapas 3, 5, 6 e 8 do formato animacao3d ou quando o aluno pedir um vídeo 3D/desenho.
---

# /animacao-3d

Leia `receitas/animacao-3d.md` (só a seção da etapa atual) e o modo em `.env` (MODO=economico ou completo).

1. **Kits 3D (etapa 3).** Se `animacao-3d/public/assets/` estiver vazio, guie o aluno por `assets/3d/LEIA-ME.md`: abrir
   kenney.nl/assets, filtro 3D, Download, "Continue without donating", salvar o .zip em `assets/3d/`. Sugira os kits pelo lugar
   da história. Depois rode `python animacao-3d/ferramentas/importar_kenney.py` e leia só o trecho útil do `assets/3d/CATALOGO.md`.
2. **Cena (etapa 5).** Trabalhe só em `animacao-3d/src/videos/<nome>/`:
   - `story.ts`: `TOTAL` = total do `tempos.json` × 30; um `T_*` por batida do roteiro; `MODELOS` só com nomes do catálogo;
     `CENARIO`; caminho do personagem; 3 a 5 `PLANOS`;
   - `world.ts`: só layout. Não edite `src/base/` nem os exemplos;
   - rode `cd animacao-3d; npm run checar` e corrija os erros antes de qualquer still.
3. **Stills.** `python animacao-3d/ferramentas/stills.py <nome>` (1 quadro do meio de cada plano).
   - Modo econômico: não abra a folha. Peça ao aluno para descrever o problema com o número do quadro. No máximo 2 rodadas;
     depois, trave `TOTAL` e `PLANOS` (anote com `python kit/estado.py nota`).
   - Modo completo: pode abrir `revisao/stills.jpg` (só a folha, uma imagem) e propor a correção.
4. **Render (etapa 6).** Modo econômico: entregue o comando (`render.py <nome> --rascunho`, depois sem `--rascunho`) e espere o
   aluno avisar. Modo completo: rode você, em segundo plano.
5. **Som e montagem (etapa 8).** Efeitos com `eleven.py efeito`, tempos dos `T_*` em `audio/sons.json`, trilha em
   `audio/trilha/`. `python animacao-3d/ferramentas/montar.py <nome>` gera `entregas/<nome>_vN.mp4`. Peça aprovação (⏸).
6. Erro "não achei o modelo kit/x": o kit não foi importado. Mostre de qual kit baixar.
