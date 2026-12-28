"""Prepara o vídeo base (modo A): 24 quadros por segundo, sem som, e acha cada plano -> fontes/ref/ref.mp4 e fontes/ref/planos.json
  python planos_da_base.py caminho/do/video.mp4      (use um vídeo SEU ou que você tem licença para refazer: receita §14)
Confira os cortes contra o vídeo antes de seguir; para corrigir um corte, edite o planos.json (n, ini, dur)."""
import sys
import cv2, numpy as np
from comum import B, FPS, ff, gravar

R = B / "fontes/ref/ref.mp4"


def main():
    if len(sys.argv) > 1: R.parent.mkdir(parents=True, exist_ok=True); ff("-i", sys.argv[1], "-an", "-vf", f"fps={FPS},scale=720:-2:flags=lanczos,setsar=1", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", R)
    c = cv2.VideoCapture(str(R)); ant, df, hc = None, [], []
    while True:
        ok, f = c.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2GRAY).astype(int)
        h = cv2.calcHist([cv2.resize(f, (90, 160))], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3); h = cv2.normalize(h, h).flatten()
        df.append(float(np.abs(g - ant[0]).mean()) if ant else 0.); hc.append(float(cv2.compareHist(h, ant[1], cv2.HISTCMP_CORREL)) if ant else 1.); ant = (g, h)
    if not df: raise SystemExit(f"não consegui ler {R}")
    n, df, cortes = len(df), np.array(df), [0]
    for i in range(1, n):
        loc = np.median(df[max(0, i - 6):i + 7])
        if ((df[i] > 18 and df[i] > 3 * loc) or (hc[i] < .55 and df[i] > 12)) and i - cortes[-1] >= 6: cortes.append(i)
    P = [dict(n=k, ini=round(a / FPS, 3), dur=round((b - a) / FPS, 3)) for k, (a, b) in enumerate(zip(cortes, cortes[1:] + [n]), 1)]
    gravar("fontes/ref/planos.json", P)
    for p in P: print(f"{p['n']:3d}  {p['ini']:7.2f}  dura {p['dur']:.2f}")
    print(len(P), "planos;", "duração mediana", round(float(np.median([p["dur"] for p in P])), 2), "s")


if __name__ == "__main__": main()
