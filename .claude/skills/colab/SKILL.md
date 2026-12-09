---
name: colab
description: Prepara e roda o lote de vídeo open source (Wan 2.2, LTX-2.5, InfiniteTalk) no Google Colab ou no RunPod. Use nas etapas 7 a 9 dos formatos de Colab.
---

# /colab

Conceito, para explicar ao aluno quando ele perguntar:
- Modelo open source = os pesos são públicos (Wan 2.2, LTX-2.5); qualquer um pode rodar, sem pagar por vídeo.
- Ele precisa de uma GPU grande (40 GB de memória ou mais) por alguns minutos. Comprar uma custa dezenas de milhares de
  reais; alugar por hora sai centavos por clipe. O Colab Pro aluga a do Google por unidades (A100 ≈ 5,3 unidades/h); o RunPod
  cobra em dólar por hora (L40S ≈ US$ 1,09/h; o teste do ia7 inteiro custou US$ 0,24).

Passos (leia `receitas/<formato>.md`, `receitas/modelos-por-cena.md` e `receitas/acabamento-cinema.md`):
1. Modelo por cena: `cd projetos/<nome> && python ferramentas/escolher_modelo.py` e revise a escolha (Wan 2.2 rápido para
   cena simples, Wan 2.2 HQ 720p para a maioria, LTX-2.5 para fala e ação complexa).
2. Checklist de `receitas/acertar-de-primeira.md` (fim do arquivo) antes de gastar GPU. Revise o campo `movimento` de
   cada cena com `modelos-de-prompt/cena-colab.md` e liste as que fogem da regra: duas ações, "slowly", câmera sem motivo,
   algo que deveria ficar parado sem dizer.
   - Ação longa que o modelo perde no meio: quadros de meio/fim como EDIÇÃO do começo (lote de imagens, anexo = começo) e o
     campo `"guias"` na cena; ponte entre takes de fala com `"ponte"`. Formato e forças em `receitas/plano-sequencia.md`.
3. Pacote: `python ferramentas/empacotar.py [--so C03,C04]` (leva também as imagens-guia).
4. Rodar: `bash ferramentas/colab_rodar.sh "cenas --takes 2"` (o comando exato de cada formato está na receita). Ele pede a GPU,
   baixa cada clipe assim que sai e desliga a máquina no fim. Sem GPU no Colab, cai para o RunPod se houver
   `RUNPOD_API_KEY` (teto `RUNPOD_MAX_HORA`).
   - modo econômico: entregue o comando e o tempo estimado; o aluno roda.
   - modo completo: rode em segundo plano.
5. Take 1 / lote de teste aprovado (⏸) antes do lote inteiro.
6. Conferência: folha de takes, escolha em `escolhas.json`, `_cortes` para cortar antes de um defeito. Refaça só o que falhou.
7. Acabamento: `polir_local.py` e som em camadas (`sfx_mix.py`). Acelere 1,15 a 1,3× os planos sem fala.

Login do Colab: `python ferramentas/colab_auth.py` (usa `CONTA_GOOGLE` e `EMAIL_GOOGLE` do `.env`). Detalhes em
`receitas/colab-cli.md`; RunPod em `gpu/LEIA-ME.md`.
