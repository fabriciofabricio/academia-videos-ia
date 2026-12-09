"""Quadros parados (stills) de um vídeo 3D, para conferir enquadramento e cenário ANTES do render.

  python animacao-3d/ferramentas/stills.py NOME [QUADRO ...]     ex.: stills.py frescor-3d 0 90 150 300
  python animacao-3d/ferramentas/stills.py exemplo-gato

Sem QUADROS: 6 quadros espalhados pelo vídeo. Cada still leva uns segundos (o Remotion prepara a cena a cada um).
Saída: projetos/NOME/revisao/stills/fNNNN.png e a folha projetos/NOME/revisao/stills.jpg (exemplos: animacao-3d/out/<id>/).
Modo econômico: você abre a folha e descreve o que está errado, com o número do quadro.
"""
import subprocess, sys
from comum import EXEMPLOS, RAIZ, alvo, total_quadros, flags_navegador, remotion


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    nome, quadros = a[0], [int(x) for x in a[1:]]
    cid, base, story = alvo(nome)
    if not quadros:
        tot = total_quadros(story) or 300
        quadros = [round(tot * k / 6) for k in range(6)]
    pasta = base / "stills" if nome in EXEMPLOS else base / "revisao" / "stills"
    pasta.mkdir(parents=True, exist_ok=True)
    for q in quadros:
        remotion("still", "src/index.ts", cid, str(pasta / f"f{q:04d}.png"), "--frame", str(q), *flags_navegador())
    folha = pasta.parent / "stills.jpg"
    imgs = [pasta / f"f{q:04d}.png" for q in quadros]
    ent = sum((["-i", str(i)] for i in imgs), [])
    cols = min(3, len(imgs)); lin = -(-len(imgs) // cols)
    rot = "".join(f"[{k}:v]scale=360:640,drawtext=fontfile=fontes/Montserrat-Black.ttf:text='{q}':x=12:y=12:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.6[v{k}];"
                  for k, q in enumerate(quadros))
    lay = "|".join(f"{(k % cols) * 360}_{(k // cols) * 640}" for k in range(len(imgs)))
    filtro = rot + "".join(f"[v{k}]" for k in range(len(imgs))) + f"xstack=inputs={len(imgs)}:layout={lay}:fill=black"
    if len(imgs) == 1:
        filtro = rot.rstrip(";").replace("[v0]", "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", filtro, "-q:v", "3", str(folha)], check=True, cwd=RAIZ)
    print(f"{len(imgs)} stills em {pasta}  ·  folha: {folha}  ({cols}x{lin})")


if __name__ == "__main__":
    main()
