"""12 quadros por take, um take por linha: para conferir rosto, mão, roupa e quem devia ficar parado.
  python folha_takes.py folha.jpg P0030a P0030b ..."""
import sys
import cv2, numpy as np
from comum import FPS, take


def main():
    if len(sys.argv) < 3: print(__doc__); return
    R, n, w, h = [], 12, 150, 267
    for t in sys.argv[2:]:
        c = cv2.VideoCapture(str(take(t))); q = []
        while True:
            ok, i = c.read()
            if not ok: break
            q.append(cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA))
        if not q: print(t, "FALTA"); continue
        o = []
        for k in range(n):
            j = min(len(q) - 1, int((k + .4) / n * len(q))); i = q[j].copy(); s = (t + " " if not k else "") + f"{j / FPS:.1f}"
            for cor, e in (((0, 0, 0), 3), ((0, 255, 255), 1)): cv2.putText(i, s, (3, 13), 0, .42, cor, e)
            o.append(i)
        R.append(np.hstack(o))
    if R: cv2.imwrite(sys.argv[1], np.vstack(R), [1, 88]); print("olhe:", sys.argv[1])


if __name__ == "__main__": main()
