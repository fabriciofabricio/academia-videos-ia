---
name: musica-cantada
description: Escreve estilo e letra para uma música cantada no Suno e ajusta a música ao vídeo. Use no formato cantado (Trilha 4).
---

# /musica-cantada

Leia `receitas/cantado.md`, seções 2 e 3.

1. Cada ato da história vira uma seção da letra (tags do Suno em inglês, letra em português do Brasil).
2. Escreva o **estilo** (gênero, voz, instrumentos, a virada de clima) e o **estilo negativo**. Explique por que o gênero
   combina com o público (no ia3: sofrência na primeira metade e virada para piseiro no glow-up).
3. Caminho manual: o aluno cola estilo e letra no Suno (modo Custom), gera 2 versões e escolhe de ouvido.
   Se o Claude do aluno tiver o conector do Suno, você pode gerar e baixar por ele, confirmando os créditos antes.
4. Salve a música em `projetos/<nome>/audio/trilha/musica.mp3`, alinhe a letra (tempo de cada palavra) e corte a introdução
   para o vídeo começar já cantando, num número inteiro de quadros.
5. **Se for animar no Seedance 2.5:** passe no prompt `Audio Track:` com os **segundos exatos de cada frase cantada** (`Beat 1 (0.28-3.38 s)...`) para a animação não cair no ritmo lento da balada, descreva ação contínua já no Plano 1 usando objetos reais do cenário, ancore closes por OTS e **nunca cole versos ou descrições de despir/beijo na cama** (dispara moderação 20114 / Community Guidelines).
