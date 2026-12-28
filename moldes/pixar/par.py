"""Dois ou mais vídeos lado a lado num trecho, nos mesmos instantes (a base primeiro).
  python par.py saida.jpg QUADROS_POR_S INI FIM base.mp4 take.mp4@0.2      (@0.2 = o vídeo está 0,2 s atrasado)"""
import sys
import cv2, numpy as np


def main():
    if len(sys.argv) < 6: print(__doc__); return
    o, q, a, b = sys.argv[1], *map(float, sys.argv[2:5]); L = []; n = round((b - a) * q) + 1; w = int(1900 / n)
    for v in sys.argv[5:]:
        v, _, d = v.partition("@"); c = cv2.VideoCapture(v); fps = c.get(5); F = []
        while True:
            ok, i = c.read()
            if not ok: break
            F.append(i)
        L.append(np.hstack([cv2.resize(F[min(len(F) - 1, max(0, round((a + float(d or 0) + k / q) * fps)))], (w, w * 16 // 9), interpolation=cv2.INTER_AREA) for k in range(n)]))
    cv2.imwrite(o, np.vstack(L), [1, 92])


if __name__ == "__main__": main()
