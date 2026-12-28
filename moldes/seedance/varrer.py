"""Varre o vídeo pronto atrás de sobra de tela verde (#00FF00) e de quadro com as cores invertidas (flash de câmera mal gerado).
    python projetos/<nome>/ferramentas/varrer.py entregas/NOME_v1.mp4
Mostra os segundos a olhar. Planta e roupa verde-limão também acusam: confira no vídeo."""
import subprocess, sys
import numpy as np

W, H, Q = 270, 480, 24


def main():
    if len(sys.argv) < 2: print(__doc__); return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"fps={Q},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    verde, inv, ant, i, k = [], [], None, 0, W * H * 3
    while len(b := p.stdout.read(k)) == k:
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16); r, g, z = a[..., 0], a[..., 1], a[..., 2]
        if int(((g > 150) & (g - r > 85) & (g - z > 45)).sum()) > 12: verde.append(i / Q)
        c = a[::8, ::8].mean(2).ravel(); c = c - c.mean()      # negativo: a imagem vira o oposto da anterior
        if ant is not None and (d := np.linalg.norm(c) * np.linalg.norm(ant)) > 0 and float(c @ ant) / d < -.5: inv.append(i / Q)
        ant = c; i += 1
    def faixas(x):
        f = []
        for t in x:
            if f and t - f[-1][1] <= .5: f[-1][1] = t
            else: f.append([t, t])
        return ", ".join(f"{a:.1f}-{b:.1f}" if b > a else f"{a:.1f}" for a, b in f) or "nada"
    print(f"{i / Q:.0f} s vistos\nverde em: {faixas(verde)}\ncores invertidas em: {faixas(inv)}")


if __name__ == "__main__": main()
