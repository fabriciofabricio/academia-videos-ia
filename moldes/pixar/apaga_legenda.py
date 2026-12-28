"""Apaga a legenda queimada no vídeo base reconstruindo o que está atrás dela (LaMa, na CPU) -> render/limpo/NNNNN.png
Borrar não serve: a faixa borrada vira uma costura horizontal que o Seedance copia na manga, no pescoço e na mão.
  python apaga_legenda.py [P0010 ...]      só os quadros que as gerações usam (rode depois de  python fatias.py json)
  python apaga_legenda.py teste 12.5       limpa um instante -> render/teste_legenda.png (antes | máscara | depois): olhe em tamanho real
Ajuste LEGENDA_BASE e LEGENDA_CLARA no filme.py até a máscara pegar só as letras. Baixa o modelo uma vez (197 MB, modelos/lama/)."""
import sys, urllib.request
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from comum import B, FPS, RAIZ, ler
import filme as F

URL = "https://github.com/enesmsahin/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt"
MODELO = RAIZ / "modelos/lama/big-lama.pt"; O = B / "render/limpo"; REF = B / "fontes/ref/ref.mp4"; _S = None


def baixar():
    if MODELO.exists(): return
    MODELO.parent.mkdir(parents=True, exist_ok=True); print("baixando o LaMa (197 MB)...", flush=True)
    t = MODELO.with_suffix(".parte"); urllib.request.urlretrieve(URL, t); t.replace(MODELO)


def rede():
    global _S
    if _S is None:
        import torch; torch.set_num_threads(2); _S = torch.jit.load(str(MODELO), map_location="cpu").eval()
    return _S


def mascara(i, t):
    """letras claras e sem cor dentro das faixas, com folga para o contorno e a sombra (que cai para baixo e para a direita)"""
    h, w = i.shape[:2]; M = np.zeros((h, w), np.uint8); z = h / 1280; el = int(25 * z) | 1
    for a, b, t0, t1 in F.LEGENDA_BASE:
        if not t0 <= t <= t1: continue
        y0, y1, x0, x1 = int(a * h), int(b * h), int(.05 * w), int(.95 * w); r = i[y0:y1, x0:x1].astype(int)
        m = ((r.min(2) > F.LEGENDA_CLARA) & (r.max(2) - r.min(2) < 28)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(m); s = np.zeros_like(m)
        for j in range(1, n):
            if st[j, 4] > 30 * z * z and 9 * z < st[j, 3] < 60 * z and st[j, 2] < 150 * z: s[l == j] = 1
        if s.sum() > 60 * z * z: M[y0:y1, x0:x1] |= cv2.dilate(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (el, el)), anchor=(el // 2 + 3, el // 2 + 4))
    return M


def apaga(i, t):
    M = mascara(i, t)
    if not M.any(): return i
    import torch
    h, w = i.shape[:2]; o = i.copy(); K = 1.8      # trabalha em tamanho menor, só na janela em volta das letras
    n, _, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(M, np.ones((41, 161), np.uint8)))
    for x, y, cw, ch, _a in st[1:n]:
        cx, cy = x + cw // 2, y + ch // 2; W = min(w, int(np.ceil(max(cw + 30, 260) / K / 16) * 16 * K)); H = min(h, int(np.ceil((ch + 130) / K / 16) * 16 * K))
        ww, hh = int(round(W / K / 16)) * 16, int(round(H / K / 16)) * 16; x0, y0 = int(np.clip(cx - W // 2, 0, w - W)), int(np.clip(cy - H // 2, 0, h - H))
        S = np.s_[y0:y0 + H, x0:x0 + W]; q, m = o[S], M[S]; a = cv2.resize(q, (ww, hh), interpolation=cv2.INTER_AREA); b = (cv2.resize(m, (ww, hh), interpolation=cv2.INTER_AREA) > 0).astype(np.float32)
        with torch.no_grad(): r = rede()(torch.from_numpy((a[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1).copy())[None], torch.from_numpy(b)[None, None])[0].numpy().transpose(1, 2, 0)[..., ::-1]
        r = cv2.resize(np.clip(r * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC); k = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)[..., None]
        o[S] = (q * (1 - k) + r * k).astype(np.uint8)
    return o


def lote(ks):
    cv2.setNumThreads(1); c = cv2.VideoCapture(str(REF)); c.set(1, ks[0]); p = ks[0]
    for k in ks:
        while p <= k: ok, i = c.read(); p += 1
        if not ok or (O / f"{k:05d}.ok").exists(): continue
        r = apaga(i, k / FPS)
        if r is not i: cv2.imwrite(str(O / f"{k:05d}.png"), r, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        (O / f"{k:05d}.ok").touch()


def main():
    baixar()
    if sys.argv[1:2] == ["teste"]:
        t = float(sys.argv[2]); c = cv2.VideoCapture(str(REF)); c.set(1, round(t * FPS)); _, i = c.read(); s = B / "render/teste_legenda.png"; s.parent.mkdir(exist_ok=True)
        cv2.imwrite(str(s), np.hstack([i, cv2.cvtColor(mascara(i, t) * 255, cv2.COLOR_GRAY2BGR), apaga(i, t)])); print("olhe:", s); return
    import guia as G
    O.mkdir(parents=True, exist_ok=True); V = set()
    for r in ler("seedance/filme.json"):
        if r["modo"] == "A" and (len(sys.argv) < 2 or r["id"] in sys.argv[1:]):
            for p in r["planos"]: V |= set(G.quadros_usados(p["n"], p["gq"]))
    V, L = sorted(V), []
    for k in V:
        if L and k == L[-1][-1] + 1 and len(L[-1]) < 24: L[-1].append(k)
        else: L.append([k])
    print(len(V), "quadros", flush=True)
    with ProcessPoolExecutor(4) as ex:
        for n, _ in enumerate(ex.map(lote, L), 1): print(f"{n}/{len(L)}", end=" ", flush=True)
    print("\npronto. Confira o guia em tamanho real, na altura da legenda, antes de gerar.")


if __name__ == "__main__": main()
