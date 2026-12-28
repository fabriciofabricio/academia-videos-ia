# Academia de Vídeos com IA: o repositório

O repositório que acompanha as aulas. Cada aula ensina a fazer pelo Claude Code, e no fim mostra o atalho daqui: o comando
que faz a mesma coisa sozinho, pela sua conta (**ChatGPT**, **Gemini**, **ElevenLabs**, **Suno**, **Google Colab / RunPod** e **Dreamina / Seedance 2.5**).

- **Para instalar do zero:** [COMECE-AQUI.md](COMECE-AQUI.md)
- **Como integrar todas as contas e ferramentas:** [INTEGRACOES.md](INTEGRACOES.md)
- **Seedance 2.5 × Open Source no Colab (o que funciona em cada um):** [receitas/seedance.md](receitas/seedance.md) · [receitas/modelos-por-cena.md](receitas/modelos-por-cena.md)
- **Todas as receitas, a ordem de leitura e o que ainda vale:** [receitas/LEIA-ME.md](receitas/LEIA-ME.md)
- **Animação 3D estilo Pixar no Seedance 2.5 (padrão desde 24/12/2026):** [receitas/animacao-pixar.md](receitas/animacao-pixar.md) · ferramentas em [moldes/pixar/](moldes/pixar/LEIA-ME.md)
- **Copy de anúncio longo para qualquer produto:** [receitas/copy-novela-anuncio.md](receitas/copy-novela-anuncio.md)
- **Novela/anúncio cinematográfico no Seedance 2.5, do roteiro ao take** (o caminho que dá o resultado dos vídeos de exemplo):
  1. copy e estrutura: [receitas/copy-novela-anuncio.md](receitas/copy-novela-anuncio.md) · [receitas/seedance-copy.md](receitas/seedance-copy.md) · [receitas/seedance-roteiros-base.md](receitas/seedance-roteiros-base.md)
  2. hook de conflito: [receitas/seedance-hook.md](receitas/seedance-hook.md)
  3. direção de câmera e planta do lugar: [receitas/seedance-direcao.md](receitas/seedance-direcao.md)
  4. todo erro que já obrigou a regerar, com o conserto: [receitas/seedance-erros.md](receitas/seedance-erros.md)
  5. método completo e montagem: [receitas/seedance.md](receitas/seedance.md) · operação: [receitas/seedance-cli-e-contas.md](receitas/seedance-cli-e-contas.md)
  6. exemplo real completo (roteiro, imagens, prompts, montagem, CTA): [moldes/seedance/exemplos/](moldes/seedance/exemplos/LEIA-ME.md)

## Como se usa
Abra o Claude Code na pasta (`claude`) e use as skills:

| Skill | Para quê | Aula |
|---|---|---|
| `/configurar` | conectar as contas e escolher o modo (econômico ou completo) | Trilha 0 |
| `/modo` | trocar entre econômico (Pro) e completo (Max) | Trilha 0 |
| `/nova-marca` | ler o site da marca e dos produtos e guardar as promessas permitidas | Trilhas 1 e 5 |
| `/novo-video` | criar o projeto e preencher a ficha do filme | Trilha 5 |
| `/roteiro` | roteiro, lista de takes e teste de lógica | Trilha 5 |
| `/vozes` | vozes no Voice Design, falas, conferência, efeitos e música | Trilha 3 |
| `/imagens` | fichas, cenários, produto e efeitos, em lote pela sua conta | Trilha 1 |
| `/colab` | escolher o modelo de cada cena e rodar o lote na GPU (Colab ou RunPod) | Trilha 2 |
| `/musica-cantada` | estilo e letra para o Suno, e a música no ritmo do vídeo | Trilha 4 |
| `/seedance` | trilha-guia, prompt de animador e fila de takes no Dreamina | Trilha 7 |
| `/montar` | montagem, legenda, música e cartela | Trilha 6 |
| `/animacao-3d` | cenário e modelos grátis Kenney + câmera no Remotion (sem GPU) | Trilha 6 |
| `/revisar` | checklist de entrega e rodada de notas | Trilha 9 |
| `/continuar` | retomar o vídeo de onde parou | todas |

## Formatos
`python kit/novo.py --formatos` lista os formatos. Cada um tem uma receita em `receitas/` e um molde em `moldes/`.

| Formato | Receita | Exemplo real |
|---|---|---|
| `pixar` | `receitas/animacao-pixar.md` | ia22, novelinha cantada 3D (3 min 53 s, 137 planos) |
| `seedance` | `receitas/seedance.md` | ia11, desodorante Frescor da Mata (Pixar, ~2 min) |
| `narracao` | `receitas/narracao.md` | ia1, sabonete Alma da Roça (narração + apresentador) |
| `realista` | `receitas/realista.md` | ia6, diálogo fotorrealista com lip-sync |
| `ps2` | `receitas/ps2.md` | ia5, cutscene de PS2 com lip-sync |
| `cantado` | `receitas/cantado.md` | ia3, história cantada |
| `recriacao` | `receitas/recriacao.md` | ia2, recriação só com música |
| `cinematico` | `receitas/cinematico.md` | ia7 e ia8, filme e VSL longa |
| `animacao3d` | `receitas/animacao-3d.md` | castelo e gato (`animacao-3d/exemplos/`), desenho 3D sem GPU |

## Pastas
| Pasta | O que tem |
|---|---|
| `kit/` | criar projeto (`novo.py`), checklist (`estado.py`), configuração (`config.py`) |
| `gemini/`, `chatgpt/` | imagens em lote pela sua conta, sem API paga (`LEIA-ME.md` em cada pasta) |
| `elevenlabs/` | todo o som: vozes, falas, conferência, efeitos e música (`elevenlabs/LEIA-ME.md`) |
| `gpu/` | GPU alugada por hora (RunPod) como reserva do Colab |
| `seedance/` | ponte com o Dreamina (Seedance 2.5) |
| `moldes/` | ferramentas de um vídeo aprovado de cada formato, copiadas para cada projeto novo |
| `animacao-3d/` | animação 3D no computador (Remotion + modelos grátis da Kenney); guia em `animacao-3d/LEIA-ME.md` |
| `assets/3d/` | onde você salva os kits baixados da Kenney (guia passo a passo em `assets/3d/LEIA-ME.md`) |
| `receitas/` | o passo a passo de cada formato, com custos e lições reais (índice em `receitas/LEIA-ME.md`) |
| `modelos-de-prompt/` | prompts-base para fichas, cenários, produto, efeitos e takes |
| `marcas/` | modelo da ficha de marca |
| `projetos/` | os seus vídeos (ficam fora do git) |

`python doutor.py` confere a instalação a qualquer momento (`--rede` testa as chaves, `--contas` mostra os limites).
