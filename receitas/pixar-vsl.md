# Vídeo-história Pixar 3D (VSL) — receita do ia8 "O Espelho" (01/12/2026)

> Esta é a receita do **Colab** (LTX-2.5). Para animação Pixar no **Seedance**, siga `receitas/animacao-pixar.md` (padrão desde 24/12/2026).

> **Como ler esta receita:** ela conta como o vídeo de exemplo foi feito, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). O passo a passo resumido de cada etapa está no `CLAUDE.md` e nas skills; aqui fica o detalhe e o porquê.

Molde: m1707520464419296 (VSL 3D de ~9 min, corte a cada ~2,9 s, metáforas visuais, legenda pequena centralizada,
cartelas de lugar/tempo). Tudo em `projetos/<nome>/` serve de modelo; copie as ferramentas para o projeto novo.

## Etapas
1. **História** em atos, ~45 falas curtas (1 frase por plano), 70-80 planos de ~3 s. Fonte única: `definir.py`
   (VOZES, FALAS, PERS, FICHAS, CEN, IMGS, PLANOS) → `imagens.json`, `roteiro.json`, `planos.json`.
2. **Fichas** no ChatGPT: gere a mais "Pixar" primeiro e anexe-a como âncora de estilo nas outras
   ("STYLE REFERENCE… DIFFERENT person"); o "depois" do glow-up precisa ser CLARAMENTE visível (sobrancelha, olheira, pele).
3. **Vozes** `ferramentas/vozes.py`: ElevenLabs v3 /with-timestamps (tempos por palavra), só vozes limpas (Bia, Dani,
   fernanda, Roberta), confira por transcrição. **Som** `ferramentas/som.py`: 1 trilha por ato (music_v1) + SFX.
4. **Colab**: tudo no **LTX-2.5** (falas A2V e coberturas com áudio mudo), 2 takes:
   `colab_ia8.py --ltx-tudo --motores ltx --takes-ltx 2 --takes-cob 2` → `colab_rodar.sh "falas --seed 5000"
   "cenas --res 720x1280 --takes 1" "polir --so <cenas>_t1"`. Wan só nos planos com 1º+último quadro (time-lapse):
   `wan22` rápido 720p. **Não** use `wan22_hq` em lote (2,3 h/plano na L4). A100: ~40 s/clipe; 147 clipes ≈ 1h50.
5. **Revisão**: `folha_takes.py --por 7` → olhe as folhas → `escolhas.json`. Vício do LTX: inventa uma 2ª pessoa ou faz
   corte interno; nesses planos use o outro take ou InfiniteTalk. Corr boca×voz baixa em plano aberto/sorriso é normal.
6. **Montagem** `montar_ia8.py --saida v1`: tempo da voz manda, atraso de boca corrigido no vídeo, telas de celular
   (`tela_celular.py`), legenda ASS pequena, cartelas, trilha por ato, -14 LUFS. Entrega com CRF 19 (o grão pesa).

## Custo de referência (ia8)
ChatGPT ~75 imagens; ElevenLabs 48 falas + 5 trilhas + 22 SFX; Colab ~15 unidades (piloto L4 + lote A100).
