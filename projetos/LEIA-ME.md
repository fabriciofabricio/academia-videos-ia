# projetos/

Cada vídeo mora numa pasta daqui, criada por `python kit/novo.py NOME --formato FORMATO` (ou pela skill `/novo-video`).
Tudo o que está aqui fica fora do git: imagens, áudio e takes são pesados e são seus.

Dentro de cada projeto:
| Arquivo ou pasta | O que é |
|---|---|
| `projeto.json` | ficha do filme, vozes (voice_id por papel), ajustes de voz, pronúncia |
| `roteiro.json` | as falas: `{"falas": [{"id", "papel", "texto", "take"}]}` |
| `ESTADO.md` | checklist das 12 etapas (`python kit/estado.py ver NOME`) |
| `ferramentas/` | cópia do molde do formato, adaptada para este vídeo |
| `imagens/` | fichas, cenários, produto, efeitos |
| `audio/` | vozes (prévias), falas, sfx, trilha, guia |
| `seedance/` ou `colab/`, `saida/`, `render/` | o que o motor de vídeo usa e devolve |
| `entregas/` | o MP4 final |
