# Seedance 2.5 pelo Dreamina

O Seedance 2.5 é o modelo de vídeo da ByteDance que roda no Dreamina (`dreamina.capcut.com`). Ele gera até 30 s por vez, com som, a partir de
referências (fichas dos personagens, cenários, objetos e uma trilha-guia de áudio). Cada geração usa créditos do seu plano — por isso **sempre** iteramos primeiro no rascunho barato (`seedance_2.5_draft` 480p) e só promovemos para 1080p os takes aprovados (em até 7 dias).

Esta pasta liga o Claude Code ao Dreamina por dois caminhos:
- **CLI `dreamina-canvas`**: sobe arquivos, cria os nós do canvas, orça, gera com `--teto`, espera e baixa (`preparar` e `orcar` são gratuitos).
- **Site no Chrome** (`dreamina_web.py`, `gerar_web.py`): dispara Generate no próprio site quando preferir rodar ou revisar pelo canvas no navegador.

O método (roteiro, imagens, prompt de animador, montagem) está em `receitas/seedance.md`. Aqui fica só a operação.

## Configurar (uma vez)
1. Crie sua conta no Dreamina (`dreamina.capcut.com`) e confira seus créditos no painel.
2. Instale a CLI oficial `dreamina-canvas` (Dreamina Canvas CLI) e a skill no ambiente (pela documentação oficial do Dreamina / `dreamina-canvas`) e
   faça o login no perfil que está no `.env` (`DREAMINA_PROFILE`, padrão `principal`):
   ```
   dreamina-canvas auth login --profile principal --no-browser     # mostra um link e um código
   dreamina-canvas auth wait --profile principal --device-code <código> --timeout 5m
   ```
   Abra o link, entre com a sua conta e confirme. O `auth wait` termina sozinho.
3. Abra o Chrome próprio do Dreamina (perfil separado, não mexe no seu Chrome):
   `python seedance/dreamina_web.py abrir`. Na primeira vez, faça o login no site. Depois fica salvo.
4. Confira: `python seedance/dreamina.py saldo`.

## Comandos
| Comando | O que faz | Gasta? |
|---|---|---|
| `python seedance/dreamina.py preparar PLANO.json --ids u01` | sobe fichas, imagens e trilha-guia, cria o nó do take | não |
| `python seedance/dreamina.py orcar PLANO.json --ids u01` | cotação do take | não |
| `python projetos/<nome>/ferramentas/fila.py PLANO.json u01` | gera um take por vez em rascunho 480p (`seedance_2.5_draft`), espera, baixa e confere | **sim** (rascunho barato) |
| `python seedance/conferir_take.py PLANO.json u01` | compara a fala do take com a trilha-guia (palavras e atraso) | não |
| `python seedance/arquivar_takes.py PLANO.json u01` | guarda o take antigo para refazer com nó novo | não |
| `python seedance/movimentos_web.py PLANO.json u01` | aplica os movimentos de câmera oficiais do site no prompt | não |
| `python seedance/dreamina.py gerar PLANO.json --ids u01 --teto 2000` | gera pela CLI com créditos (só com ok do aluno) | **sim** |

## Regras de operação
- **Um take por vez**, em `seedance_2.5_draft` 480p. Itere o take 1 até ficar perfeito e só depois solte a fila.
- **Mudou a imagem ou o prompt? Id novo** (u05 → u05b). O nó antigo não é reaproveitado.
- **Erro 20114** (o nó falha em ~1 min, sem cobrar) = filtro de conteúdo. Reescreva a ação; repetir o mesmo texto não adianta.
- **Erro 20046 "unusual activity"** = trava da conta, depois de ~20 gerações em 24 h. Pare tudo e espere horas. Insistir,
  trocar de navegador ou usar outro canal não adianta: a trava é da conta. Planeje ~20 takes por dia.
- O arquivo `seedance/PARAR_GERACAO` trava todas as filas. Apague-o só quando quiser seguir.
- O modo humano (`humano.py`) move o mouse em curva e com pausas pelo protocolo do Chrome, sem tocar no cursor do Windows.
  Ele ajuda na estabilidade da automação, mas nunca contorna a trava 20046 da conta.

## Detalhes
`receitas/seedance-cli-e-contas.md` (CLI, custos por modelo, travas e lições de operação) e
`receitas/seedance-estilo-camera.md` (Style, Camera motion e Palette do site). Gerar clicando no seu Chrome normal (conta com
Ilimitado): `seedance/gerar_uia.py` e `seedance/fila_uia.py`; versão nova de take sem apagar a antiga: `seedance/nova_versao.py`.
Board do canvas sempre organizado (fichas principais à esquerda, uma cena por linha, figurantes à direita, versões
antigas embaixo): `seedance/board.py`, chamado pelo `preparar` e por `dreamina.py organizar <takes.json> [--ver]`.
