"""Conferência final do vídeo montado:  python verificar.py entregas/NOME_v1.mp4
Duração e quadros, volume e pico, trecho preto ou parado, e pedaço do plano vizinho sobrando numa emenda (1 a 9 quadros)."""
import re, subprocess, sys
import cv2, numpy as np
from comum import FPS, duracao, ler


def mede(*a): return subprocess.run(["ffmpeg", "-hide_banner", *a], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr


def main():
    if len(sys.argv) < 2: print(__doc__); return
    f = sys.argv[1]; print(f"duração {duracao(f):.2f} s")
    print("som:", *re.findall(r"I:\s+-?[\d.]+ LUFS|Peak:\s+-?[\d.]+ dBFS", mede("-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"))[-2:], "(alvo: -14 LUFS, pico até -1)")
    print("preto ou parado:", re.findall(r"black_start:[^\n]*|freeze_(?:start|duration): [\d.]+", mede("-i", f, "-an", "-vf", "scale=360:-1,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0015:d=0.3", "-f", "null", "-")) or "limpo")
    c = cv2.VideoCapture(f); a, D = None, [0.]
    while True:
        ok, q = c.read()
        if not ok: break
        q = cv2.resize(q, (54, 96), interpolation=cv2.INTER_AREA)[:60].astype(np.float32)      # sem a faixa da legenda
        if a is not None: D.append(float(np.abs(q - a).mean()))
        a = q
    E, t = {}, 0
    for r in ler("seedance/filme.json"):
        for p in r["planos"]: E[t] = p["n"]; t += p["quadros"]
    K = [i for i in range(2, len(D) - 2) if D[i] > 7 and D[i] - 1.6 * max(D[i - 1], D[i + 1]) > 3]; ruim = 0
    for k in K:
        m = min(E, key=lambda x: abs(x - k))
        if 0 < abs(k - m) <= 9: ruim += 1; print(f"  {k / FPS:.2f} s: corte a {k - m:+d} quadros da emenda do plano {E[m]}. Olhe ali: se for pedaço do plano vizinho, ajuste \"ini\" no escolha.json")
    print(len(D), "quadros,", len(E), "planos,", len(K), "cortes secos;", "nenhuma sobra de plano vizinho" if not ruim else f"{ruim} ponto(s) para olhar (chicote e clarão da própria cena também aparecem aqui)")


if __name__ == "__main__": main()
