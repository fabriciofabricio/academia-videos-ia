"""Modo A: o take ao lado da base, nos mesmos instantes. Guia em cima, take embaixo.
  python confere.py folha.jpg P0010a P0040b ...
Mostra também a semelhança de composição de cada plano (0 a 1): abaixo de 0,45 o plano foi inventado."""
import sys
import cv2, numpy as np
from comum import B, ler, take


def quadros(f, w=240):
    c = cv2.VideoCapture(str(f)); fps = c.get(5); Q = []
    while True:
        ok, i = c.read()
        if not ok: return Q, fps
        Q.append(cv2.resize(i, (w, w * 16 // 9), interpolation=cv2.INTER_AREA))


def sim(a, b):
    a, b = (cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 4) for x in (a, b)); return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def main():
    if len(sys.argv) < 3: print(__doc__); return
    FA = {r["id"]: r for r in ler("seedance/filme.json")}; L, n = [], 14; w = 1900 // n
    for t in sys.argv[2:]:
        if not take(t).exists(): print(t, "FALTA"); continue
        r = FA[t[:-1]]
        if r["modo"] == "B": print(t, "é do modo B: use folha_takes.py e vida.py"); continue
        A, fa = quadros(B / f"seedance/guias/{t[:-1]}.mp4"); T, ft = quadros(take(t)); o = []
        for p in r["planos"]:
            s = [max(sim(A[min(len(A) - 1, int(x * fa))], T[min(len(T) - 1, max(0, int((x + z) * ft)))]) for z in (-.12, 0, .12)) for x in np.linspace(p["ini"] + .12, p["fim"] - .12, 6)]
            o.append(f"plano {p['n']}: {np.mean(s):.2f}" + (" <<<" if min(s) < .45 else ""))
        print(t, " | ".join(o))
        for Q, q in ((A, fa), (T, ft)): L.append(np.hstack([cv2.resize(Q[min(len(Q) - 1, int((k + .5) * r["dur"] / n * q))], (w, w * 16 // 9)) for k in range(n)]))
        cv2.putText(L[-2], t, (4, 20), 0, .6, (0, 255, 255), 2)
    if L: cv2.imwrite(sys.argv[1], np.vstack(L), [1, 88]); print("olhe:", sys.argv[1])


if __name__ == "__main__": main()
