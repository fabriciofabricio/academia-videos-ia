# Exemplos reais (para ler e imitar, não para rodar como estão)

São as ferramentas **exatamente como ficaram** em vídeos aprovados. Os nomes de personagem, take e arquivo são os do vídeo
original. Para um vídeo novo, copie o molde (`kit/novo.py`) e use estes arquivos como referência do que escrever.

## `ia13/` — novela realista feminina, comédia romântica anos 2000 (Seedance 2.5, 720p)
Público feminino, crítica a harmonização/botox, 18 takes, hook de flagra em festa. É o exemplo mais completo de direção.
| Arquivo | O que mostra |
|---|---|
| `ROTEIRO.md`, `roteiro.json` | roteiro com hook, virada, prova e CTA em narração; falas com marcação de emoção |
| `imagens_ia13.py` | retratos, fichas de 3 painéis por roupa, cenários com o LOOK do filme, `CENARIOS_VIVOS` (lugar social povoado por edição) |
| `takes_ia13.py` | o gerador de prompts: blocos de estilo, `LUZ` por lugar, `VIVO`, `FIGURANTES` ("BACKGROUND LIFE") e reação do fundo (`FIGURANTES_TAKE`), SET MAP por take, `P()` com CAMERA/IN FRAME/ACTION, fala longa partida na pausa real (`parte=`), versão nova de nó (`VERSAO`) |
| `trilhas_guia.py` | trilha-guia sem ambiente (fala −22, efeito −30) e efeitos do ElevenLabs |
| `conferir_audio.py` | transcreve o take (Scribe) e mede o atraso de cada fala em relação à guia |
| `remendar_fala.py` | conserta só a frase que o Seedance embolou: voz direta do ElevenLabs no tempo da boca, fundo do próprio take, prévia antes e depois |
| `folha_take.py` | folha de 3 quadros por plano previsto |
| `telas13.py`, `pos_telas.py`, `tela_app.py`, `tela_celular.py` | telas de celular/tablet desenhadas por código e encaixadas no verde #00FF00 do take |
| `montar13.py` | montagem: partes por take (com desaceleração `[a, b, 0.55]`), tela verde, cartelas, color grade de comédia romântica (gbrp + halation), legenda alinhada à transcrição do take, −14 LUFS |
| `cta13.py` | CTA em narração com recortes dos takes reais, app em tela cheia, oferta e cartela final |

## `ia12/` — drama realista (Seedance 2.5)
| Arquivo | O que mostra |
|---|---|
| `pos.py` | pós-produção: telas verdes rastreadas, notificações, cartelas, CTA, som |
| `trocar_palavra_t08g.py` | troca UMA palavra errada do take pela mesma palavra da guia, sem regerar |
| `hook2_sem_chiado.py` | refaz a voz com chiado direto do ElevenLabs, partida nas pausas, para aprovar |

## `lote/` — quatro vídeos no mesmo motor (herói realista, 3D, dois animes)
| Arquivo | O que mostra |
|---|---|
| `motor_takes.py` | gerador compacto de prompts: calcula os tempos pelas palavras gravadas, parte fala longa na pausa real, escreve SET MAP, luz, som e planos |
| `takes_exemplo.py` | os 3 primeiros takes do herói realista, prontos para ler como modelo de direção (luta, chegada, reação) |

O exemplo do método base (ia11, comédia Pixar) é o próprio molde, na pasta acima.
