"""Mede se um take/vídeo está VIVO. Rode na pasta do projeto (ou com caminho completo).
  python ferramentas/vida.py take P0010a P0030a ...              folha a 8 q/s (render/vida/<take>.jpg) + câmera, movimento, % parado
  python ferramentas/vida.py take P0030a@0.95-4.2              só o trecho que vai entrar no corte (é este que precisa passar)
  python ferramentas/vida.py fundo P0030a 1 4 0 0 100 30       só a faixa do fundo (x0 y0 x1 y1 em %): área que se mexe + tira do recorte
  python ferramentas/vida.py comparar ref.mp4@0-17.5 nosso.mp4   as mesmas medidas lado a lado
O take NÃO tem meta de movimento. No vídeo aprovado, plano de escuta mede câmera 0,01 e plano de ação 2,5; a saída só diz o tipo do plano
(calmo, médio, de ação). Confira se o tipo é o que a cena pede e meça o filme inteiro com o medir_filme.py.
Fundo de plano aberto com gente: >= 18% da área se mexendo (aprovados 19 a 44%, reprovados 0 a 14%); plateia vista de muito longe mede baixo mesmo viva.
O número não vê tudo: OLHE as folhas."""
import sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
B = Path(__file__).resolve().parents[1]; O = B/"render/vida"
META = dict(parado=12, cam=0.09, fundo=18)
cv2.setNumThreads(1)

def acha(x):
    """'P0010a', 'P0010a@1.1-3.2', caminho.mp4 ou caminho.mp4@0-15 -> (arquivo, início, fim)"""
    x, _, t = x.partition("@"); a, b = map(float, t.split("-")) if t else (0.0, 1e9)
    if Path(x).exists(): return Path(x), a, b
    fs = sorted((B/"seedance/takes").glob(f"{x}_*.mp4"), key=lambda p: p.stat().st_mtime) or sorted((B/"seedance/takes").glob(f"{x}.mp4"))
    if not fs: sys.exit(f"não achei o take {x} em {B/'seedance/takes'}")
    return fs[-1], a, b

def quadros(f, a, b):
    c = cv2.VideoCapture(str(f)); fps = c.get(5) or 24; n = round(a*fps)
    if n: c.set(1, n)
    while n/fps < b:
        ok, q = c.read()
        if not ok: break
        yield n/fps, q
        n += 1

def medir(f, a, b, w=180, h=320):
    """por quadro: tempo, diferença, câmera (x, y, zoom) e movimento próprio com a câmera descontada, em % da largura"""
    d = cv2.DISOpticalFlow_create(1); Y, X = np.mgrid[0:h:6, 0:w:6]; P = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32); ant, R = None, []
    m = (P[:, 1] < h*.594) | (P[:, 1] > h*.644)      # fora da faixa da legenda
    for t, q in quadros(f, a, b):
        g = cv2.cvtColor(cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA), 6)
        if ant is not None:
            D = d.calc(ant, g, None)[Y.ravel(), X.ravel()]
            M, _ = cv2.estimateAffinePartial2D(P[m], P[m]+D[m], method=cv2.RANSAC, ransacReprojThreshold=.6, maxIters=300)
            M = M if M is not None else np.float32([[1, 0, 0], [0, 1, 0]]); ct = M @ np.float32([w/2, h/2, 1])-np.float32([w/2, h/2])
            res = np.linalg.norm(P[m]+D[m]-(P[m] @ M[:, :2].T+M[:, 2]), axis=1)
            R.append([t, float(cv2.absdiff(g, ant).mean()), ct[0]/w*100, ct[1]/w*100, (np.hypot(M[0, 0], M[1, 0])-1)*100, res.mean()/w*100])
        ant = g
    return np.array(R, float)

def resumo(A):
    cam = np.hypot(A[:, 2], A[:, 3]); n = A[:, 1] < 18; z = A[np.abs(A[:, 4]) > 4][:, 0]
    return dict(cam=float(np.median(cam[n])), proprio=float(np.median(A[n, 5])), parado=float(100*np.mean((cam < .05) & (A[:, 5] < .12))),
                zoom=sorted({round(float(x), 1) for x in z}), nz=len(z))

def linha(nome, r):
    # padrão Pixar: não existe meta por take. Plano de escuta é quase parado, plano de ação se mexe muito; o que se mede contra o v7 é o FILME (medir_filme.py)
    tipo = "plano calmo" if r["proprio"] < .08 or r["parado"] >= 30 else "plano de ação" if r["proprio"] > .32 else "plano médio"
    return f"{nome:<26} parado {r['parado']:3.0f}%  câmera {r['cam']:.3f}  movimento próprio {r['proprio']:.3f}  quadros de zoom rápido {r['nz']} {r['zoom'][:8]}  -> {tipo}"

def take(x):
    f, a, b = acha(x); O.mkdir(parents=True, exist_ok=True); s = O/f"{Path(x.split('@')[0]).stem}.jpg"
    t = ["-t", f"{b-a}"] if b < 1e8 else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), *t, "-i", str(f), "-vf", "fps=8,scale=190:-1,tile=12x4", "-frames:v", "1", str(s)], check=True)
    return linha(x, resumo(medir(f, a, b)))+f"\n{'':<27}olhe: {s}"

def fundo(x, a, b, r):
    f, _, _ = acha(x); d = cv2.DISOpticalFlow_create(1); ant, V, T = None, [], []
    for t, q in quadros(f, a, b):
        H, W = q.shape[:2]; q = q[int(r[1]*H/100):int(r[3]*H/100), int(r[0]*W/100):int(r[2]*W/100)]; g = cv2.cvtColor(q, 6); w = q.shape[1]
        if ant is not None:
            F = d.calc(ant, g, None); Y, X = np.mgrid[0:g.shape[0]:8, 0:w:8]; P = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32); D = F[Y.ravel(), X.ravel()]
            M, _ = cv2.estimateAffinePartial2D(P, P+D, ransacReprojThreshold=.6)
            R = np.linalg.norm(P+D-(P @ M[:, :2].T+M[:, 2]), axis=1) if M is not None else np.zeros(1); V.append((R > .004*W).mean()*100)
        ant = g
        if len(T) < 8 and t >= a+(b-a)*len(T)/8: T.append(cv2.resize(q, (300, int(300*q.shape[0]/w))))
    O.mkdir(parents=True, exist_ok=True); s = O/f"fundo_{f.stem}.jpg"
    cv2.imwrite(str(s), np.vstack([np.hstack(T[k:k+4]) for k in (0, 4)]) if len(T) == 8 else np.hstack(T)); v = float(np.median(V))      # mediana: a transição não infla o número
    print(f"{x} fundo {a}-{b} s: {v:.1f}% da área se mexe por conta própria", "-> PAPEL DE PAREDE" if v < 5 else "-> fraco para plano aberto" if v < META["fundo"] else "ok", f"\n  olhe: {s}")

if __name__ == "__main__":
    k = sys.argv[1:] or ["-h"]
    if k[0] in ("take", "comparar") and len(k) > 1:
        with ThreadPoolExecutor(3) as ex:
            for r in ex.map(take if k[0] == "take" else lambda x: linha(Path(x.split("@")[0]).name[-26:], resumo(medir(*acha(x)))), k[1:]): print(r)
    elif k[0] == "fundo" and len(k) >= 4: fundo(k[1], float(k[2]), float(k[3]), [float(x) for x in k[4:8]] or [0, 0, 100, 30])
    else: print(__doc__)
