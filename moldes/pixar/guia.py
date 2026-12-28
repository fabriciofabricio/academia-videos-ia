"""Modo A: põe cada plano da BASE no tempo da NOSSA trilha (interpolado por fluxo óptico quando desacelera), limpo e sem som.
  python guia.py planos       mostra, plano a plano, onde ele entra e a velocidade. Nenhum deve correr mais de 1,12x (aí ele é cortado)
Os vídeos-guia de cada geração saem do  python fatias.py guias."""
import sys
import cv2, numpy as np
from comum import B, FPS, ler, saida_video
import filme as F

REF = B / "fontes/ref/ref.mp4"


def inicios():
    """{nº do plano: segundo em que começa}, dos dois modos, em ordem; e quem vem depois de cada um"""
    I = {n: p["t"] for n, p in F.PLANOS.items()} | {p["n"]: p["t"] for g in F.GERACOES for p in g.get("sem_base", [])}
    O = sorted(I, key=I.get); return I, dict(zip(O, [I[n] for n in O[1:]] + [F.FIM]))


INI, PROX = inicios(); _P = None


def base(n):
    """plano da base que empresta o movimento ao nosso plano n, com a duração útil"""
    global _P
    if _P is None: _P = {p["n"]: p for p in ler("fontes/ref/planos.json")}
    p = _P[F.PLANOS[n].get("base", n)]; return dict(p, dur=min(p["dur"], F.PLANOS[n].get("max", 1e9)))


def quadros(n): return round(PROX[n] * FPS) - round(INI[n] * FPS)


def tempos(n, N=None):
    """-> quadros a produzir, segundo da base em que começa, velocidade"""
    d = base(n)["dur"]; N = N or quadros(n); o = N / FPS; v = d / o
    if v > 1.12: a = min(F.PLANOS[n].get("pula", 0), max(0, d - o * 1.05)); return N, a, min(1.05, (d - a) / o)      # sobra base: corta em vez de correr
    return N, 0, v


def quadros_usados(n, N):
    N, a, v = tempos(n, N); p = base(n); f0 = round(p["ini"] * FPS); nb = round((p["ini"] + p["dur"]) * FPS) - f0
    return [f0 + k for k in range(nb) if a * FPS - 2 <= k <= a * FPS + N * v + 2]


def limpa(i, n):
    """marcas de terceiros. Rosto e boca nunca são tocados: o borrão aparece no take"""
    h, w = i.shape[:2]; P = F.PLANOS[n]
    if P.get("emblema"):      # emblema branco pequeno sobre cor forte: reconstrói pela cor em volta
        hs = cv2.cvtColor(i, cv2.COLOR_BGR2HSV); m = ((hs[..., 2] > 185) & (hs[..., 1] < 95)).astype(np.uint8); nn, l, st, _ = cv2.connectedComponentsWithStats(m); s = np.zeros_like(m)
        for j in range(1, nn):
            x, y, a, b, ar = st[j]
            if not 60 < ar < 7000 or b > .09 * h: continue
            q = np.s_[max(0, y - 9):min(h, y + b + 9), max(0, x - 9):min(w, x + a + 9)]; an = hs[q][m[q] == 0]
            if len(an) and np.median(an[:, 1]) > 150 and np.median(an[:, 2]) > 110: s[q] |= (l[q] == j).astype(np.uint8)
        if s.any(): i = cv2.inpaint(i, cv2.dilate(s, np.ones((13, 13), np.uint8)), 5, cv2.INPAINT_TELEA)
    if P.get("borra"):        # rótulo de produto: passam só composição e movimento
        a, b = P["borra"]; y0, y1 = int(a * h), int(b * h); r = i[y0:y1]; f = cv2.GaussianBlur(r, (0, 0), 11); k = np.arange(y1 - y0)
        g = np.clip(np.minimum(k, k[::-1]) / 40 + (1 if (a, b) == (0, 1) else 0), 0, 1)[:, None, None]; i = i.copy(); i[y0:y1] = (r * (1 - g) + f * g).astype(np.uint8)
    return i


def plano(n, N, saida):
    N, a, v = tempos(n, N); p = base(n); c = cv2.VideoCapture(str(REF)); f0 = round(p["ini"] * FPS); nb = round((p["ini"] + p["dur"]) * FPS) - f0; c.set(1, f0); Q = []
    for k in range(nb):
        ok, i = c.read()
        if not ok: break
        if a * FPS - 2 <= k <= a * FPS + N * v + 2:
            f = B / f"render/limpo/{f0 + k:05d}.png"; i = limpa(cv2.imread(str(f)) if f.exists() else i, n)
        Q.append(i)
    if not Q: raise SystemExit(f"plano {n}: a base não tem quadros em {p['ini']} s")
    D = cv2.DISOpticalFlow_create(1); H, W = Q[0].shape[:2]; gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); fl = {}
    w = saida_video(saida, W, H, 14, ("-threads", "2"))
    for k in range(N):
        x = min(a * FPS + k * v, len(Q) - 1); j = int(x); u = x - j
        if j + 1 >= len(Q) or u < .08 or u > .92 or v >= .97: q = Q[min(len(Q) - 1, round(x))]
        else:
            if j not in fl:
                g = [cv2.resize(cv2.cvtColor(z, cv2.COLOR_BGR2GRAY), None, fx=.5, fy=.5) for z in (Q[j], Q[j + 1])]; fl = {j: tuple(cv2.resize(D.calc(g[s], g[1 - s], None), (W, H)) * 2 for s in (0, 1))}
            A, Z = fl[j]; q0 = cv2.remap(Q[j], gx - A[..., 0] * u, gy - A[..., 1] * u, 1, borderMode=1); q1 = cv2.remap(Q[j + 1], gx - Z[..., 0] * (1 - u), gy - Z[..., 1] * (1 - u), 1, borderMode=1)
            q = cv2.addWeighted(q0, 1 - u, q1, u, 0)
        w.stdin.write(q.tobytes())
    w.stdin.close(); w.wait(); return n


if __name__ == "__main__":
    for n in F.PLANOS:
        N, a, v = tempos(n); print(f"plano {n}: entra em {INI[n]:.2f} s, {N} quadros, velocidade {v:.2f}" + (f", pula {a:.2f} s da base" if a else "") + ("   <<< base curta: fica lento" if v < .6 else ""))
