# As técnicas do Seedance 2.5 no open source (Colab): o que dá, o que não dá e como fazer

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11` a `ia22` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.

Para quem não tem crédito no Dreamina e quer chegar perto do resultado com os modelos abertos do Colab. Testado em dezembro de 2026 em três curtas estilo Pixar.
O passo a passo do Colab está em `receitas/modelos-por-cena.md`, `receitas/plano-sequencia.md` e `receitas/acabamento-cinema.md`.

## Resumo
O Seedance recebe tudo junto numa geração: fichas, cenário, vídeos e trilha-guia. No open source nenhum modelo aceita tudo isso de uma vez. **Dá para chegar perto
combinando três peças que já rodam no nosso Colab:**
1. **LTX-2.5 A2V**: a trilha-guia faz o papel do `{AUD}` do Seedance.
2. **Guias `LTXVAddGuide`**: imagens ou um pedaço de vídeo entram em pontos exatos do clipe (campo `"guias"`).
3. **Quadros feitos com as fichas e o cenário anexados**: as referências ficam embutidas no quadro do começo, antes do vídeo.

Falta a **identidade por referência** (ficha que não é quadro). O candidato aberto é o **LTX-2.3 MSR** (Multi-Subject Reference), ainda não testado aqui.

## Tabela: cada técnica do Seedance e o equivalente no Colab

| Técnica do Seedance | Equivalente open source | Situação |
|---|---|---|
| Folha de personagem (rosto uma vez só) | Ficha no ChatGPT, anexada a TODO quadro em que a pessoa aparece | Validado |
| Cenário travado (1-3 vistas do lugar) | Imagem-mestra do lugar, feita **a partir da foto real**, anexada a todo quadro do lugar | Validado |
| Quadro do COMEÇO do plano | 1º quadro do LTX (força 0,9-1,0) | Validado |
| Quadro do MEIO = edição do começo (§4.7) | `LTXVAddGuide` no quadro ~55% (força 0,6-0,8); quadro feito como **edição** do começo | Funciona para mudança física grande; em plano de fala deixa o movimento robótico (ver "Movimento natural") |
| Quadro do FIM | Guia ~1 s **antes** do fim (no último quadro o LTX congela) | Validado |
| Trilha-guia única (falas + efeitos no tempo certo) | Linha do tempo única do filme fatiada por plano → áudio do LTX **A2V** (a boca e a ação nascem em volta do som) | Validado |
| Riso/suspiro só se estiver no áudio | Igual: o A2V só mexe a boca com o que está no áudio | Mesma regra |
| "1 s a mais e NO new shot" | Clipe +0,5-1 s; prompt "one continuous shot, no cuts, no new shot" (o LTX-2.5 tem multi-shot nativo e corta sozinho) | Validado |
| Ponte entre blocos (últimos 2-4 s do anterior como vídeo de referência) | `LTXVAddGuide` aceita **vídeo** (8n+1 quadros) no quadro 0: os últimos 17-25 quadros do take anterior continuam o movimento | Validado com limite: só quando o plano seguinte começa no mesmo enquadramento (`"ponte": {"de": "P12a", "quadros": 17}`; ver "Vídeo-ponte") |
| Câmera por pré-visualização (Director Stage) | `wan22_cam` (Fun Camera) | Em teste |
| Atuação copiada de vídeo do celular | `wan22_ctl` (pose/profundidade de um vídeo) | Em teste (deformou ao levantar, ia7) |
| Estender um take bom | Extensão do LTX-2.5 para frente e para trás (workflow da comunidade) | A testar |
| Fichas como referência DURANTE a geração (sem ser quadro) | **LTX-2.3 MSR V2** (LoRA Apache 2.0, até 5 sujeitos, papel por referência: identidade, objeto, fundo). Alternativas mais antigas: Wan VACE com imagem de referência, Phantom, MAGREF, Kaleido | **Não testado.** Exige o LTX-2.3 (outro modelo base) e o nó ComfyUI-Licon-MSR |
| Rascunho barato → final | 2 takes por plano a 704x1280; SeedVR2 + RIFE só no take escolhido | Validado |

## Vídeo-ponte (o fim do take anterior entra no seguinte)
- A fala com `"ponte": {"de": "P12a", "quadros": 17}` pega os últimos 17 quadros do take `P12a`, gerado antes no **mesmo lote**, e os põe no começo do take novo.
- A trilha-guia do take com ponte começa onde a ponte começa, para a boca e a ação continuarem no tempo. Na montagem, corte o take anterior nesse ponto.
- A cadeia é sequencial: um take ruim no meio obriga a refazer os seguintes. Com 2 takes por plano, o `a` continua o `a` e o `b` continua o `b`.
- **O que o teste mostrou:** a emenda some. Mas com o quadro do meio em **outro enquadramento** (de frente → de perfil; aberto → close), o LTX fez uma fusão
  transparente, um fantasma entre 0,9 e 1,6 s, nos dois takes. Regras:
  - ponte só quando o plano seguinte começa no MESMO enquadramento;
  - com ponte, sem quadro do meio: o prompt conduz a ação;
  - mudança grande de ângulo = corte seco no movimento;
  - confira os quadros entre 0,8 e 1,8 s de todo take com ponte.

## O que o open source ainda NÃO faz como o Seedance
- **Bloco de 15-30 s com vários planos e cortes planejados numa geração.** O LTX-2.5 vai até ~20 s e tem multi-shot, mas
  nos nossos testes o corte que ele inventa é imprevisível. Regra: **um plano por clipe** e corte na montagem, no movimento.
- **Identidade 100% presa sem quadro-guia.** Com o rosto pequeno ou de perfil, o LTX "deriva". Por isso todo quadro de começo leva a ficha anexada,
  com o rosto do peito para cima quando a pessoa fala.
- **Vários rostos falando no mesmo plano.** O A2V pode mexer a boca errada. Ouvinte de costas ou de boca fechada no quadro,
  e 2 takes.

## Movimento natural
A primeira versão do curta saiu com movimento "bem não natural". O culpado principal foi o **quadro do meio com força 0,7**: o LTX é obrigado a passar por duas poses
fixas e salta de uma para a outra, como um boneco. O que vale:
- **Plano de fala no LTX-2.5: só o quadro do começo.** A trilha-guia já conduz o corpo e a boca. A guia do meio só entra se a ação exigir uma mudança física que o modelo
  não faria sozinho, e então com força ≤ 0,45.
- **Plano sem fala (ação, física): Wan 2.2 HQ 720p com primeiro e último quadro**, depois RIFE (`receitas/acabamento-cinema.md`). O Wan interpola o caminho com peso e inércia melhores.
- **Atuação humana escrita em todo plano:** respira, pisca, troca o peso do corpo, antecipa e continua os gestos. Uma ação principal por plano.
- **Prompt negativo do LTX e do Wan**: "slow motion, stiff, robotic, mannequin, puppet, floating, morphing".
- **Montagem:** RIFE 48 fps → 24 fps misturando pares de quadros (desfoque de movimento), grão leve, planos sem fala do Wan a 1,05 a 1,2x. Plano com fala não acelera: a boca adianta.

## Fontes
- LTX-2.3 MSR V2 (LoRA multi-sujeito, Apache 2.0): [comfyui-wiki.com](https://comfyui-wiki.com/en/news/2026-07-11-licon-msr-v2-multi-subject-reference),
  [huggingface.co/jongking/LTX-2.3-Multiple-Subject-Reference](https://huggingface.co/jongking/LTX-2.3-Multiple-Subject-Reference)
- Kaleido (multi-sujeito aberto): [arxiv.org/html/2510.18573v1](https://arxiv.org/html/2510.18573v1); MAGREF: [arxiv.org/html/2505.23742v1](https://arxiv.org/html/2505.23742v1)
- LTX-2.5 (pesos abertos, ComfyUI, multi-shot, extensão): [docs.comfy.org](https://docs.comfy.org/tutorials/video/ltx/ltx-2-5),
  [huggingface.co/Lightricks/LTX-2.5](https://huggingface.co/Lightricks/LTX-2.5), [github.com/Lightricks/ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo),
  [workflows de extensão](https://huggingface.co/javawock7618/comfy-ltx-2.x-workflows)
