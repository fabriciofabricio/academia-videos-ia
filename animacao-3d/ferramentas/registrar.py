"""Registra no Remotion os vídeos de animacao-3d/src/videos/<nome>/ (cada um exporta Cena e FRAMES).

  python animacao-3d/ferramentas/registrar.py

Roda sozinho no kit/novo.py, no npm run estudio, no stills.py e no render.py: quase nunca é preciso chamar à mão.
Grava src/videos/registro.ts (gerado; fora do git).
"""
from comum import VIDEOS, id_composicao


def registrar():
    VIDEOS.mkdir(parents=True, exist_ok=True)
    nomes = sorted(d.name for d in VIDEOS.iterdir() if (d / "Cena.tsx").exists())
    linhas = ["// gerado por animacao-3d/ferramentas/registrar.py: não edite à mão", 'import type React from "react";']
    linhas += [f'import {{ Cena as C{i}, FRAMES as F{i} }} from "./{n}/Cena";' for i, n in enumerate(nomes)]
    linhas.append("export const VIDEOS: { id: string; Cena: React.FC; frames: number }[] = [")
    linhas += [f'  {{ id: "{id_composicao(n)}", Cena: C{i}, frames: F{i} }},' for i, n in enumerate(nomes)]
    linhas.append("];\n")
    novo = "\n".join(linhas)
    arq = VIDEOS / "registro.ts"
    if not arq.exists() or arq.read_text(encoding="utf-8") != novo:
        arq.write_text(novo, encoding="utf-8", newline="\n")
    return nomes


if __name__ == "__main__":
    n = registrar()
    print(f"{len(n)} vídeo(s) registrado(s): {', '.join(n) or '-'} (+ exemplo-gato e exemplo-castelo)")
