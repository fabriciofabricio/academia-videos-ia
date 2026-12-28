---
name: montar
description: Monta o vídeo: takes ou clipes, voz, fundo, música, legenda palavra por palavra, cartela e −14 LUFS. Use na etapa 11.
---

# /montar

0. Formato `pixar`: `labial.py <ids>` (boca na voz), `montar.py --previa`, `montar.py --versao v1`, `verificar.py` e `medir_filme.py` (`receitas/animacao-pixar.md` §10 e §11).
   Os itens abaixo são dos outros formatos.
1. Use o `montar.py` do projeto (cópia do molde). Seedance: `python projetos/<nome>/ferramentas/montar.py --audio-orig --parcial`
   para a prévia e sem `--parcial` para a versão completa. `--audio-orig` (padrão desde 12/12) usa o áudio do PRÓPRIO take:
   a troca pela gravação do ElevenLabs + Demucs soou comprimida e foi reprovada. Colab: o comando da receita do formato.
2. O que a montagem faz e por quê (explique quando o aluno perguntar):
   - a voz é a do próprio take: o Seedance recria a voz da guia na boca, mas às vezes atrasa uma fala (até +4 s). Meça com a
     transcrição do take (`moldes/seedance/exemplos/ia13/conferir_audio.py` ou `seedance/conferir_take.py`), corte o ar morto
     e faça a legenda pelos tempos reais da transcrição;
   - revise pelos cortes REAIS do take (`projetos/<nome>/ferramentas/folha_real.py <id>`), não pelos tempos previstos;
   - plano de celular curto demais para ler a tela: desacelere só aquele trecho (0,55×) em vez de gerar de novo;
   - uma trilha só no filme inteiro (`trilha_unica.py`), abaixando por conversa (`mixar.py`): se um take trouxe música inventada, separe a voz dele com o Demucs;
   - som e legenda posicionados pela duração real de cada pedaço (quadros ÷ fps); confira com `sincronia.py` no começo, no meio e no fim;
   - `varrer.py` no vídeo pronto: sobra de tela verde e quadro invertido;
   - correções de roteiro na própria montagem: cortar o meio de um take, fala fora de quadro, segurar o último quadro;
   - legenda palavra por palavra (a palavra falada em amarelo), cartela só com claims do site, −14 LUFS.
3. Transições: corte no movimento, sem efeito de editor. Planos sem fala acelerados 1,15 a 1,3× quando parecerem lentos.
   Correção pequena depois: refaça só o trecho, em versão nova. Render de mais de 10 minutos: processo separado, para não morrer com a janela.
4. Gere a v1 em `projetos/<nome>/entregas/` e peça aprovação (⏸). Junte todas as notas antes de mexer.
