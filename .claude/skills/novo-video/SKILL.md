---
name: novo-video
description: Cria um projeto de vídeo a partir de um formato do curso e preenche a ficha do filme com o aluno. Use quando o aluno quiser começar um vídeo novo.
---

# /novo-video

1. `python kit/novo.py --formatos`. Ajude o aluno a escolher o formato pelo objetivo:
   - Por **motor de vídeo** (aula t7-a8): **Seedance 2.5** (`seedance`: ingredientes separados, sem quadro inicial pronto, 3–5 planos por take, texto 100% positivo) × **Colab Open Source** (quadros compostos de início/meio/fim, 1 plano por clipe, RIFE/cinema, lip-sync separado).
   - Por **tipo de imagem e áudio** (aula t7-a9): **Animado** (Pixar, PS2, 3D, anime — foge do Uncanny Valley e aceita reações exageradas) × **Realista** (`realista`, `cinematico` — exige atuação contida e pele natural); **Cantado** (`cantado` — Suno sem exigir lip-sync exato) × **Narrado / Dublado** (`narracao`, `seedance`, `realista` — exige voz limpa `eleven_v4` compatível com o personagem, 1 falante por plano e lip-sync preciso).
   - Formatos: animação 3D estilo Pixar → `pixar` (com ou sem vídeo base); diálogo em anime ou outro estilo → `seedance`; diálogo realista → `realista`; narração com apresentador → `narracao`; música cantada → `cantado`; recriar referência → `recriacao`; filme/VSL → `cinematico`; cutscene de jogo → `ps2`; desenho 3D sem GPU → `animacao3d`. Diga a aula do formato (Trilhas 6, 7 e 8).
2. Nome curto, com hífen: `python kit/novo.py <nome> --formato <formato> "Título"`.
3. Ficha do filme, numa pergunta só (AskUserQuestion quando couber): objetivo, público, duração, tom, referência, o que não
   pode, produto (da marca cadastrada). Grave em `projetos/<nome>/projeto.json > ficha`. As promessas vêm do `marca.json`.
4. Leia a receita do formato (`receitas/<formato>.md`) só nas seções 0 e 1, e diga ao aluno o custo e o tempo de referência.
5. Mostre a ficha e peça aprovação (⏸). Depois: `python kit/estado.py feita <nome> 1 "resumo da ficha"`.
6. Próximo passo: `/roteiro`.
