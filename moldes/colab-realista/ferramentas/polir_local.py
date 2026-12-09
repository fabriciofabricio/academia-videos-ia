"""Acabamento "cara de Seedance" para clipes open source (Wan/LTX), sem GPU. Pedido de 30/11/2026 (novela cr01): o Wan ao
lado do Seedance parecia menos fluido e menos profissional. Faz, nesta ordem:
  1. 48 fps (saída do RIFE no Colab) -> 24 fps misturando pares de quadros = desfoque de movimento de câmera de cinema;
  2. câmera: aproximação suave (ease-in-out) + balanço de câmera na mão (senos lentos, subpixel) + ampliação Lanczos p/ 720x1280;
  3. cor: aproxima média e contraste (LAB) de um clipe de referência (o Seedance da mesma cena), na força --cor;
  4. grão de filme leve e nitidez suave (ffmpeg), H.264 CRF 14.

    python ferramentas/polir_local.py ENTRADA.mp4 SAIDA.mp4 [--ref seedance.mp4] [--zoom 0.07] [--balanco 1]
                                          [--cor 0.6] [--grao 5] [--fps 24] [--w 720 --h 1280] [--seed 7]
"""
import argparse, subprocess, sys
import cv2
import numpy as np


def ler(caminho):
    cap = cv2.VideoCapture(caminho)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    qs = []
    while True:
        ok, q = cap.read()
        if not ok:
            break
        qs.append(q)
    cap.release()
    if not qs:
        sys.exit(f"sem quadros em {caminho}")
    return qs, fps


def para_fps(qs, fps, alvo, borrao=True):
    """Reamostra para 'alvo' fps. Se a origem tem ~2x o alvo (48 -> 24), mistura cada par: desfoque de movimento natural.
    borrao=False (--sem-borrao): pega 1 a cada k, sem misturar. ia7 (30/11): em movimento rápido a mistura vira IMAGEM
    FANTASMA (corpo duplicado ao levantar); use --sem-borrao em planos com ação rápida."""
    if fps >= alvo * 1.8 and not borrao:
        k = int(round(fps / alvo))
        return qs[::k]
    if fps >= alvo * 1.8:
        k = int(round(fps / alvo))
        return [np.mean(np.stack(qs[i:i + k]).astype(np.float32), axis=0).astype(np.uint8) for i in range(0, len(qs) - k + 1, k)]
    n = int(round(len(qs) * alvo / fps))
    return [qs[min(len(qs) - 1, int(i * fps / alvo))] for i in range(n)]


def estat_lab(qs):
    amostra = qs[:: max(1, len(qs) // 12)]
    lab = np.concatenate([cv2.cvtColor(q, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32) for q in amostra])
    return lab.mean(0), lab.std(0) + 1e-3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("saida")
    ap.add_argument("--ref"); ap.add_argument("--cor", type=float, default=0.6)
    ap.add_argument("--zoom", type=float, default=0.07, help="aproximação total (0.07 = 7%% mais perto no fim)")
    ap.add_argument("--balanco", type=float, default=1.0, help="intensidade do balanço de câmera na mão (0 = tripé)")
    ap.add_argument("--grao", type=float, default=5); ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--w", type=int, default=720); ap.add_argument("--h", type=int, default=1280)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sem-borrao", action="store_true", help="48->24 fps sem misturar pares (evita imagem fantasma em ação rápida)")
    a = ap.parse_args()

    qs, fps = ler(a.entrada)
    qs = para_fps(qs, fps, a.fps, borrao=not a.sem_borrao)
    n = len(qs)
    h0, w0 = qs[0].shape[:2]
    rng = np.random.default_rng(a.seed)
    fases = rng.uniform(0, 2 * np.pi, 6)

    if a.ref:
        refq, _ = ler(a.ref)
        m_s, s_s = estat_lab(qs)
        m_r, s_r = estat_lab(refq)

    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{a.w}x{a.h}",
                             "-r", f"{a.fps:g}", "-i", "-",
                             "-vf", f"unsharp=5:5:0.35,noise=alls={a.grao:g}:allf=t", "-c:v", "libx264", "-crf", "14",
                             "-preset", "slow", "-pix_fmt", "yuv420p", a.saida], stdin=subprocess.PIPE)
    base = max(a.w / w0, a.h / h0) * 1.025          # 2,5% de folga: o balanço nunca mostra borda
    for i, q in enumerate(qs):
        t = i / max(1, n - 1)
        ease = 0.5 - 0.5 * np.cos(np.pi * t)
        s = base * (1 + a.zoom * ease)
        tt = i / a.fps
        dx = a.balanco * (2.2 * np.sin(2 * np.pi * 0.31 * tt + fases[0]) + 1.1 * np.sin(2 * np.pi * 0.73 * tt + fases[1]))
        dy = a.balanco * (1.8 * np.sin(2 * np.pi * 0.27 * tt + fases[2]) + 0.9 * np.sin(2 * np.pi * 0.61 * tt + fases[3]))
        rot = a.balanco * (0.12 * np.sin(2 * np.pi * 0.19 * tt + fases[4]))
        M = cv2.getRotationMatrix2D((w0 / 2, h0 / 2), rot, s)
        M[0, 2] += a.w / 2 - w0 / 2 + dx
        M[1, 2] += a.h / 2 - h0 / 2 + dy
        out = cv2.warpAffine(q, M, (a.w, a.h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        if a.ref and a.cor > 0:
            lab = cv2.cvtColor(out, cv2.COLOR_BGR2LAB).astype(np.float32)
            alvo = (lab - m_s) / s_s * s_r + m_r
            lab = lab + a.cor * (alvo - lab)
            out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        proc.stdin.write(out.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"{a.saida}: {n} quadros a {a.fps:g} fps, {a.w}x{a.h}")


if __name__ == "__main__":
    main()
