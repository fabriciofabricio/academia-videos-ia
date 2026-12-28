---
name: revisar
description: Faz o checklist de entrega e conduz a rodada de notas do vídeo. Use na etapa 12, antes de entregar.
---

# /revisar

## Checklist de entrega
- [ ] 1080×1920, 30 fps, −14 LUFS (`ffprobe` e `ebur128`).
- [ ] Boca e voz juntas no começo, no meio e no fim (`sincronia.py`); nenhuma sobra de tela verde (`varrer.py`).
- [ ] A música não cobre a fala nem recomeça nos cortes.
- [ ] Formato `pixar`: `verificar.py` e `medir_filme.py` passaram; no modo A, o aluno foi avisado do risco de direito autoral.
- [ ] Legenda bate com a fala e não cobre rosto nem produto.
- [ ] Cartela e falas só com promessas do site, lido há menos de 14 dias.
- [ ] Nenhum take com defeito à vista: mão a mais, rosto trocado, objeto sumindo, boca mexendo em quem não fala.
- [ ] Lugar social com gente viva no fundo (festa, bar, café, salão, rua); posições dos personagens iguais de um plano
      para o outro; ninguém olha para a lente.
- [ ] Cada defeito achado e corrigido virou linha nova em `receitas/seedance-erros.md` (o que, por quê, conserto, regra).
- [ ] Sem selo "AI" no canto, sem tela preta ou silêncio sobrando no fim.
- [ ] O arquivo final tem o nome `NOME_vN.mp4` e uma linha no `ESTADO.md` com o que mudou.

## Notas
1. Peça todas as notas de uma vez, com o tempo de cada uma (ex.: "0:42 a mão some").
2. Classifique: resolve na montagem (corte, fala fora de quadro) / refaz imagem / refaz take. Resolva primeiro o que não gera
   nada de novo.
3. Junte o que precisa de geração numa rodada só. No máximo 2 rodadas de notas por versão.
4. Ao entregar: relatório curto com o gasto (créditos, unidades, dólares), o tempo e 3 lições para o próximo vídeo.
   `python kit/estado.py feita <nome> 12 "entregue vN"`.
