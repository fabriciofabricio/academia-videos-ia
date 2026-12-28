# Receitas: o que ler, em que ordem, e o que ainda vale

Atualizado em 28/12/2026. **Estado:** **padrão** = seguir · **obrigatória** = ler antes de agir · consulta = abrir quando precisar.

## 1. Para fazer um vídeo do zero

| Passo | Ler | Para quê |
|---|---|---|
| 1 | [acertar-de-primeira](acertar-de-primeira.md) | o que já deu retrabalho; escolher o motor vendo o limite (seção 0) |
| 2 | [copy-novela-anuncio](copy-novela-anuncio.md) | roteiro de anúncio longo ou novela de venda, para qualquer produto |
| 3 | a receita do formato (tabela abaixo) | do começo ao fim |
| 4 | no Seedance: [seedance-direcao](seedance-direcao.md) e [seedance-erros](seedance-erros.md) | antes de escrever qualquer prompt |
| 5 | no Colab: [modelos-por-cena](modelos-por-cena.md) e [acabamento-cinema](acabamento-cinema.md) | modelo de cada cena e acabamento de todo plano |

## 2. Qual receita, por tipo de vídeo

| Tipo de vídeo | Receita | Projeto criado com |
|---|---|---|
| **Animação 3D estilo Pixar no Seedance** (com ou sem vídeo base) | **[animacao-pixar](animacao-pixar.md)** | `--formato pixar` |
| Qualquer outro estilo no Seedance (realista, anime, herói) | [seedance](seedance.md) | `--formato seedance` |
| Hook ou cena de conflito em grupo num lugar só | [seedance-hook](seedance-hook.md) | (dentro do projeto Seedance) |
| Narração + apresentador (Colab) | [narracao](narracao.md) | `--formato narracao` |
| Diálogo fotorrealista com lip-sync (Colab) | [realista](realista.md) | `--formato realista` |
| Cutscene de PS2 com lip-sync (Colab) | [ps2](ps2.md) | `--formato ps2` |
| História cantada, Suno (Colab) | [cantado](cantado.md) | `--formato cantado` |
| Recriar referência só com música (Colab) | [recriacao](recriacao.md) | `--formato recriacao` |
| Filme cinematográfico (Colab) | [cinematico](cinematico.md) | `--formato cinematico` |
| História Pixar longa só no Colab | [pixar-vsl](pixar-vsl.md) | `--formato cinematico` |
| Desenho 3D por código, sem GPU | [animacao-3d](animacao-3d.md) | `--formato animacao3d` |

## 3. Todas, por assunto

### Roteiro e copy
| Receita | Estado | Conteúdo |
|---|---|---|
| [copy-novela-anuncio](copy-novela-anuncio.md) | **padrão** | o esqueleto universal com tempos, regras de cada bloco, tabela por produto, molde para preencher e checklist |
| [copy-anuncios-longos](copy-anuncios-longos.md) | consulta | estudo de 18 anúncios de 6 a 24 min: hooks, mentor, mecanismo, a virada para a venda, ritmo de corte |
| [copy-publico-maduro](copy-publico-maduro.md) | consulta | estudo de 4 anúncios para mulheres de 55 a 65: invisibilidade no lugar da humilhação, mentora da mesma idade |
| [romantasia](romantasia.md) | consulta | féricos, vampiros e lobisomens como novela de anúncio, com um conceito completo de exemplo |
| [seedance-roteiros-base](seedance-roteiros-base.md) | consulta | o que se repete em 11 vídeos de referência |
| [seedance-copy](seedance-copy.md) | consulta | erros de copy, continuidade e câmera de um vídeo real |

### Seedance 2.5
| Receita | Estado | Conteúdo |
|---|---|---|
| [animacao-pixar](animacao-pixar.md) | **padrão** (animação Pixar) | fichas, vídeo-guia ou decupagem escrita, atuação contida, montagem e medidas |
| [seedance](seedance.md) | **padrão** (outros estilos) | takes por referência, som, montagem (§6 e §7b3), CTA (§7c), estilos (§8) |
| [seedance-direcao](seedance-direcao.md) | **obrigatória** | planta do lugar + CÂMERA / QUADRO / AÇÃO em todo plano |
| [seedance-erros](seedance-erros.md) | **obrigatória** | todo erro que já obrigou a regerar, com o conserto; a seção I é a da animação Pixar |
| [seedance-hook](seedance-hook.md) | **padrão** do hook de conflito | planta única, continuidade, luz, som e olhares |
| [seedance-rosto-e-luz](seedance-rosto-e-luz.md) | consulta | rosto 3D sem cara de IA e luz que vaza, para as fichas |
| [seedance-fundo-vivo](seedance-fundo-vivo.md) | consulta | figurantes que se mexem de verdade; zoom e chicote dentro do take |
| [seedance-cli-e-contas](seedance-cli-e-contas.md) | consulta: CLI, contas, créditos, travas | o caminho de quadro de começo e de meio que aparece nela foi substituído |
| [seedance-excelencia](seedance-excelencia.md) | consulta | comparação com uma referência: planos curtos, closes |
| [seedance-estilo-camera](seedance-estilo-camera.md) | consulta, sem teste A/B | Style, Camera motion e Palette do site |

### Colab e modelos abertos
| Receita | Estado | Conteúdo |
|---|---|---|
| [modelos-por-cena](modelos-por-cena.md) | **obrigatória** antes de todo lote | Wan 2.2 rápido, Wan 2.2 HQ, LTX-2.5 |
| [acabamento-cinema](acabamento-cinema.md) | **padrão** | Wan HQ 720p, RIFE, pós, som em camadas |
| [plano-sequencia](plano-sequencia.md) | consulta | câmera que segue a ação sem corte |
| [seedance-no-colab](seedance-no-colab.md) | consulta | cada técnica do Seedance e o equivalente aberto; movimento natural no LTX |
| [colab-cli](colab-cli.md) | consulta | Colab pela linha de comando |

## 4. Quando duas receitas discordam
1. O `CLAUDE.md` da raiz vence todas.
2. Em animação estilo Pixar no Seedance, vence a [animacao-pixar](animacao-pixar.md) (tabela da §13 de lá).
3. Nos outros estilos do Seedance, vence a [seedance](seedance.md).
4. Entre duas do mesmo assunto, vence a de data mais nova.
5. Erro novo entra primeiro em [seedance-erros](seedance-erros.md) e depois na receita do formato.
