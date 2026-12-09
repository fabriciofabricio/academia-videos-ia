"""Renderiza o vídeo 3D (sem som) com o Remotion.

  python animacao-3d/ferramentas/render.py NOME              final: 1080x1920, 30 quadros/s
  python animacao-3d/ferramentas/render.py NOME --rascunho   metade da resolução: para conferir tempo e movimento rápido
  python animacao-3d/ferramentas/render.py exemplo-gato      os exemplos também (precisam dos kits importados)

Saída: projetos/NOME/entregas/video_mudo.mp4 (rascunho: video_rascunho.mp4). Exemplos: animacao-3d/out/<id>.mp4.
Demora: alguns minutos por segundo de vídeo, conforme o computador. No modo econômico, você roda; o Claude Code espera.
Depois: python animacao-3d/ferramentas/montar.py NOME (som e legenda).
"""
import sys
from comum import EXEMPLOS, alvo, flags_navegador, remotion


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    rascunho = "--rascunho" in a
    nome = [x for x in a if not x.startswith("--")][0]
    cid, base, _ = alvo(nome)
    if nome in EXEMPLOS:
        saida = base.parent / f"{cid}{'_rascunho' if rascunho else ''}.mp4"
    else:
        saida = base / "entregas" / ("video_rascunho.mp4" if rascunho else "video_mudo.mp4")
    saida.parent.mkdir(parents=True, exist_ok=True)
    extra = ["--scale", "0.5", "--crf", "23"] if rascunho else ["--crf", "16"]
    remotion("render", "src/index.ts", cid, str(saida), "--codec", "h264", "--concurrency", "4",
             "--delay-render-timeout", "120000", *extra, *flags_navegador())
    print(f"pronto: {saida}")


if __name__ == "__main__":
    main()
