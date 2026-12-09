# Animação 3D (Remotion + three.js)

Vídeo vertical 1080×1920 com cara de desenho: personagem 2D (uma imagem recortada) andando num mundo 3D feito com modelos grátis
da Kenney, contorno de tinta e correção de cor. Tudo roda no seu computador, sem GPU alugada e sem gerar vídeo com IA: a câmera,
o tempo e o cenário são código, então qualquer ajuste sai igual em todo render.

Os dois exemplos em `exemplos/` mostram o resultado:
- `castelo.mp4`: o sabonete atravessando a ponte do castelo (narração, legenda e trilha);
- `gato.mp4`: "Ninguém em casa", o gato gigante na cidade.

## Instalar (uma vez)
1. Node.js: `winget install OpenJS.NodeJS.LTS` (feche e abra o terminal).
2. Na raiz do repositório: `python doutor.py --instalar` (roda o `npm install` aqui dentro; uns 300 MB).
3. Modelos 3D: siga `assets/3d/LEIA-ME.md` (Nature Kit e Fantasy Town Kit para os exemplos).

## Um vídeo novo
```
python kit/novo.py meu-video --formato animacao3d "Título"
```
Cria `projetos/meu-video/` (áudio, revisão, entregas, checklist) e o código da cena em `animacao-3d/src/videos/meu-video/`:
- `story.ts`: a linha do tempo. Duração, tempos-chave (`T_*`), cenário, caminho do personagem e os planos de câmera;
- `world.ts`: o mundo. Céu, luz, chão, onde cada modelo fica e o personagem;
- `Cena.tsx`: junta tudo (quase nunca precisa mexer).

A imagem do personagem (PNG com fundo transparente, de corpo inteiro) vai em `animacao-3d/public/videos/meu-video/personagem.png`.
Sem ela, aparece um boneco provisório.

## Os comandos
| Comando | O que faz |
|---|---|
| `python animacao-3d/ferramentas/importar_kenney.py` | importa os .zip da Kenney de `assets/3d/` e atualiza o catálogo |
| `cd animacao-3d` e `npm run estudio` | abre o Remotion Studio no navegador: arraste a linha do tempo e veja cada quadro |
| `python animacao-3d/ferramentas/stills.py NOME [quadros]` | quadros parados e uma folha de conferência em `projetos/NOME/revisao/` |
| `python animacao-3d/ferramentas/render.py NOME --rascunho` | vídeo em meia resolução, para conferir tempo e movimento |
| `python animacao-3d/ferramentas/render.py NOME` | vídeo final sem som: `projetos/NOME/entregas/video_mudo.mp4` |
| `python animacao-3d/ferramentas/montar.py NOME` | junta voz, efeitos, trilha e legenda: `projetos/NOME/entregas/NOME_vN.mp4` |
| `cd animacao-3d` e `npm run checar` | confere o código (TypeScript) sem abrir nada |

Os exemplos também rodam: `stills.py exemplo-gato`, `render.py exemplo-castelo` (saem em `animacao-3d/out/`).

## Quanto custa e quanto demora
- Dinheiro: zero. Os modelos são CC0 e o render é no seu computador.
- Tempo de render: depende do computador. Num notebook sem placa de vídeo dedicada, conte alguns minutos por segundo de vídeo
  no final e um quarto disso no rascunho.
- Limite do Claude: o que mais gasta é ajustar câmera e cenário em várias rodadas. Veja a receita (`receitas/animacao-3d.md`).

## Pastas
```
animacao-3d/
  src/base/        o motor: palco (câmera, pós-processamento), contorno de tinta, cor, carregar modelos da Kenney
  src/modelo/      o modelo copiado para cada vídeo novo (não edite: edite a cópia em src/videos/NOME/)
  src/exemplos/    os dois exemplos completos (gato: simples; castelo: avançado, com sombreamento próprio)
  src/videos/      os seus vídeos (fora do git)
  public/assets/   os kits importados (fora do git)
  ferramentas/     importar_kenney, registrar, stills, render, montar
  exemplos/        os MP4 dos exemplos, em prévia leve
```
