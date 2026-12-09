---
name: continuar
description: Retoma um vídeo de onde parou, lendo o checklist do projeto. Use no começo de uma sessão ou quando o aluno disser 'continuar', 'onde paramos'.
---

# /continuar

1. `python kit/estado.py todos`. Se houver mais de um projeto em andamento, pergunte qual.
2. `python kit/estado.py ver <nome>`: etapas feitas, a próxima e as notas.
3. Leia só a seção da receita (`receitas/<formato>.md`) que cobre a próxima etapa, e o `MODO` no `.env`.
4. Diga ao aluno em 3 linhas: onde parou, o que vem agora e o que vai custar. Siga com a skill da etapa.
