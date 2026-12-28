# Molde Pixar (animação 3D no Seedance 2.5, padrão de 24/12/2026)

As ferramentas do vídeo aprovado (ia22 v7, 3 min 53 s, 137 planos), reescritas para servir a qualquer vídeo.
`python kit/novo.py NOME --formato pixar` copia tudo para `projetos/NOME/ferramentas/`. Receita completa: `receitas/animacao-pixar.md`.

**Você edita um arquivo só, o `filme.py`**: elenco, falas, planos, gerações, legenda da base e cartela. Ele vem com três planos reais de
exemplo. As imagens de tela ficam no `telas.py` e o texto das fichas no `fichas.py`.

**Dois modos, que podem conviver no mesmo filme:**
- **A, com vídeo base:** um vídeo seu, ou que você tem licença para refazer, guia o movimento.
- **B, sem vídeo base:** o quadro, a câmera e as ações pequenas vão escritos.

## Ordem dos comandos
Rode na raiz do repositório. `F` é `projetos/NOME/ferramentas`. As linhas "só A" saem do caminho no modo B.

| # | Comando | O que faz | Só siga se |
|---|---|---|---|
| 1 | `python F/planos_da_base.py video.mp4` | só A: prepara a base e acha os cortes | os cortes batem com o vídeo |
| 2 | `python F/fichas.py luz 12.5` e `python F/fichas.py` | monta o lote das fichas; gere com `chatgpt/chatgpt.py lote` | **você aprovou as fichas** |
| 3 | áudio final em `audio/musica.mp3`, texto em `audio/letra.txt` | a voz é a definitiva | |
| 4 | `python F/alinhar.py` | segundo de cada linha; preencha `FALAS`, `PLANOS` e `GERACOES` no `filme.py` | nenhuma linha com CONFERIR |
| 5 | `python F/alinhar.py guias` | voz-guia de cada fala | |
| 6 | `python F/guia.py planos` | só A: velocidade de cada plano | nada marcado como lento |
| 7 | `python F/fatias.py tempos` | duração das gerações; no modo B, escreva as ações nesses tempos | |
| 8 | `python F/fatias.py json` | prompts e fatias | duração do filme = duração do áudio |
| 9 | `python F/apaga_legenda.py teste 9.0`, depois sem argumento | só A: limpa a legenda queimada (LaMa) | em tamanho real, sem costura |
| 10 | `python F/fatias.py guias` | vídeos-guia e áudios-guia | |
| 11 | `python seedance/dreamina.py orcar projetos/NOME/seedance/takes_a.json` | custo (grátis; antes rode o `preparar`) | **o aluno aprovou o gasto** |
| 12 | `python F/fila.py --teto N P0010 P0030` | **teste: uma geração sem fala e uma com fala** | as duas passam na linha 13 |
| 13 | A: `python F/confere.py folha.jpg P0010a` · B: `folha_takes.py` e `vida.py take P0030a` | confere o take | semelhança ≥ 0,45 e o olho aprova |
| 14 | `python F/fila.py --teto N` | o resto | |
| 15 | `python F/labial.py P0010a P0030a` | encaixa a boca na voz | todas as palavras reconhecidas |
| 16 | `python F/montar.py --previa`, depois `--versao v1` | montagem | |
| 17 | `python F/verificar.py entregas/NOME_v1.mp4` e `medir_filme.py` | conferência final | dentro da faixa do v7 |

## Arquivos
| Arquivo | Para quê |
|---|---|
| `blocos_pixar.py` | os textos aprovados: ficha, estilo global, prompt dos dois modos. `python blocos_pixar.py` prova que eles refazem os dois prompts reais |
| `guia.py`, `fatias.py` | tempo de cada plano, prompts e guias |
| `telas.py`, `rastreio.py` | arte de celular e TV encaixada na tela verde do take |
| `legenda.py` | palavra falada em amarelo, com um pulo |
| `montar.py` | junta tudo. `escolha.json` guarda os ajustes por plano (outro take, início, velocidade, boca) |
| `par.py`, `folha_takes.py`, `vida.py`, `medir_filme.py` | ver e medir |
| `exemplos/prompts-aprovados.json` | dois prompts reais: P0050j (modo A, com fala) e P0900p (modo B) |
| `exemplos/casos_de_tela.py` | TV maior que o quadro, tela com faíscas, letreiro com letra errada |

## O que já foi testado
- Com os dados do vídeo aprovado, este molde refaz os 64 prompts e os tempos das 64 gerações, sem nenhuma diferença. Os planos com fala que
  remontei ficaram iguais aos do vídeo entregue, fora a compressão.
- **Ainda não foi feito um vídeo novo do zero com ele**, e a `fila.py` não gerou nenhum take nesta versão. Comece pela linha 12 (duas gerações).
- O modo B tem um único plano gerado e aprovado. No seu primeiro vídeo sem base, gere só o hook e olhe antes de gastar no resto.

## Avisos
- Código **20104**: a moderação recusou o vídeo-guia. Não reenvie nem altere o clipe para passar. Use um take já aceito ou o modo B.
- O modo A sai muito perto do vídeo base. Trocar elenco e marca reduz o risco de denúncia por direito autoral, mas ele continua existindo. Leia o §14 da receita.
