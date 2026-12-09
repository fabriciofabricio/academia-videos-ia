# Receita: animação 3D (Remotion + modelos grátis da Kenney)

Formato `animacao3d`. Aula: t6-a1. Exemplos: `animacao-3d/exemplos/castelo.mp4` e `gato.mp4`.

Short vertical de 15 a 60 s com cara de desenho: personagem 2D num mundo 3D. Não usa GPU alugada nem gera vídeo com IA.
O Claude Code escreve o código da cena; o seu computador desenha cada quadro. Por isso cada ajuste sai previsível, e o custo é
só o limite do Claude e o tempo de render.

## Antes de começar
- Instalação: `animacao-3d/LEIA-ME.md` (Node.js e `python doutor.py --instalar`).
- Kits 3D: `assets/3d/LEIA-ME.md`. Escolha o lugar da história pelo que os kits têm. Uma história que pede um lugar sem kit
  (fundo do mar, nave, hospital) obriga a construir o mundo do zero: é a etapa que mais gasta limite.

## As etapas (`python kit/estado.py ver NOME`)
1. **Ficha do filme** (`/novo-video`): `python kit/novo.py NOME --formato animacao3d "Título"`.
2. **Roteiro** (`/roteiro`): 140 a 150 palavras para 40 s. Escreva as falas em `roteiro.json` e, ao lado, as batidas da ação
   (o que acontece em cada momento: entra, pula, a porta abre). Cada batida vira um tempo `T_*` no `story.ts`.
3. **Kits 3D**: baixe da Kenney os kits do lugar e rode `python animacao-3d/ferramentas/importar_kenney.py`. O Claude Code
   escolhe os modelos pelo `assets/3d/CATALOGO.md`.
4. **Vozes e falas** (`/vozes`): `python elevenlabs/eleven.py falas NOME` e `colar NOME`. O `tempos.json` dá a duração total
   (`TOTAL` no `story.ts`) e o tempo de cada palavra: cada reação visual cai 0 a 3 quadros antes da palavra.
5. **Cenário, personagem e câmera** (`/animacao-3d`):
   - `story.ts`: `TOTAL`, os `T_*`, `MODELOS`, `CENARIO`, o caminho do personagem (`PX`, `PZ`, `PY`), estica e achata
     (`SX`, `SY`) e os `PLANOS` de câmera;
   - `world.ts`: só o que aparece e onde. Não mexa no motor (`src/base/`): é lá que está o visual aprovado;
   - personagem: PNG recortado, de corpo inteiro, em `animacao-3d/public/videos/NOME/personagem.png`. Dá para gerar no
     ChatGPT ou no Gemini (`/imagens`) com fundo liso e recortar;
   - confira com `npm run checar` (dentro de `animacao-3d/`) e depois `python animacao-3d/ferramentas/stills.py NOME`.
6. **Render**: `render.py NOME --rascunho` para conferir tempo e movimento; `render.py NOME` para o final.
7. **Efeitos e trilha**: `python elevenlabs/eleven.py efeito NOME pulo 1 "cartoon boing jump"`; anote em
   `audio/sons.json` com o tempo do `T_*` (`[{"arquivo": "sfx/pulo.mp3", "t": 5.0, "db": -4}]`). Trilha em `audio/trilha/`
   (`eleven.py musica`).
8. **Montagem**: `python animacao-3d/ferramentas/montar.py NOME`. Voz, efeitos, trilha abaixando sob a fala, legenda palavra
   por palavra e −14 LUFS.
9. **Revisão** (`/revisar`).

## Regras de câmera (dos exemplos aprovados)
- Câmera parada, ou quase, quando alguém fala. Movimento só com motivo: seguir quem entra, revelar o lugar.
- Três tamanhos de plano bastam: geral (o lugar), médio (a ação), close (a reação).
- Nada a menos de 1,5 m da lente (vira um borrão gigante) e a câmera nunca dentro de uma casa ou árvore.
- Troque de plano num salto grande de posição; uma mudança pequena parece erro de corte.

## Pro x Max: onde o limite vai
A etapa 5 é a mais cara: o Claude Code lê e reescreve o `story.ts` e o `world.ts`, e cada rodada de ajuste repete isso.
- **Plano Pro (limite menor):**
  - comece do modelo ou do exemplo-gato e mude só os valores; não peça um mundo novo;
  - escolha um lugar que os kits já têm;
  - você abre os stills e descreve o problema em texto, com o número do quadro ("quadro 150: a árvore tampa o rosto"). Não
    peça ao Claude para olhar as imagens: imagem gasta muito limite;
  - no máximo 2 rodadas de stills; depois disso, trave a câmera;
  - você roda os renders: o render não gasta limite, só esperar por ele dentro da conversa;
  - etapa 5 numa conversa nova, com `/clear` antes.
- **Plano Max (limite generoso):**
  - o Claude Code pode abrir a folha de stills e propor a correção sozinho;
  - pode rodar o render e o rascunho por conta própria;
  - pode criar um objeto novo com formas simples (o sabonete do exemplo-castelo é assim).
- Nos dois: o render não gasta limite nenhum. Em notebook sem placa de vídeo, deixe o render final rodando e vá fazer outra coisa.

## Erros que já aconteceram
- Cor estranha nos modelos (tudo azulado): cada kit tem a sua textura. Importe cada kit pelo importador, nunca copie os .glb
  de kits diferentes para a mesma pasta.
- Render travado em "delayRender": um modelo citado não existe. O erro diz qual e de que kit baixar.
- Caminho com espaço ou muito longo quebrava o render no Windows: as ferramentas já usam `C:\remotion-tmp` e limpam no fim.
