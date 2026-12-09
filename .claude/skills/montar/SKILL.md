---
name: montar
description: Monta o vídeo: takes ou clipes, voz, fundo, música, legenda palavra por palavra, cartela e −14 LUFS. Use na etapa 11.
---

# /montar

1. Use o `montar.py` do projeto (cópia do molde). Seedance: `python projetos/<nome>/ferramentas/montar.py --parcial` para a
   prévia e sem `--parcial` para a versão completa. Colab: o comando da receita do formato.
2. O que a montagem faz e por quê (explique quando o aluno perguntar):
   - a voz do ElevenLabs entra deslocada sobre a boca do take (o Seedance refaz a voz; a original tem qualidade de estúdio);
   - fundo do take sem a voz (Demucs) + ambiente do lugar;
   - música por ato, baixa, abaixando sob a fala;
   - correções de roteiro na própria montagem: cortar o meio de um take, fala fora de quadro, segurar o último quadro;
   - legenda palavra por palavra (a palavra falada em amarelo), cartela só com claims do site, −14 LUFS.
3. Transições: corte no movimento, sem efeito de editor. Planos sem fala acelerados 1,15 a 1,3× quando parecerem lentos.
4. Gere a v1 em `projetos/<nome>/entregas/` e peça aprovação (⏸). Junte todas as notas antes de mexer.
