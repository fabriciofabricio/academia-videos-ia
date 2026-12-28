"""Mede se a boca e a voz continuam juntas no filme pronto, comparando com o take cru.
    python projetos/<nome>/ferramentas/sincronia.py filme.mp4 seedance/takes/t08.mp4 95.0      (95.0 = segundo do FILME no meio de uma fala do t08)
Diferença perto de 0 = certo. Meça um take do começo, um do meio e um do fim: se a diferença cresce, a montagem somou durações arredondadas.
O conserto é usar a duração real de cada pedaço (quadros ÷ fps) para posicionar som e legenda.
Precisa de 1,6 s de take inteiro (sem corte e sem mudança de velocidade) a partir do segundo dado."""
import subprocess, sys
import numpy as np


def ler(arq, ss, d, *a): return subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(d), "-i", arq, *a, "-"], capture_output=True, check=True).stdout


def quadros(arq, ss, d):
    b = ler(arq, ss, d, "-vf", "fps=24,scale=90:160,crop=90:80:0:20,format=gray", "-f", "rawvideo")
    x = np.frombuffer(b, np.uint8).reshape(-1, 80 * 90).astype(float); return (x - x.mean(1, keepdims=True)) / (x.std(1, keepdims=True) + 1e-6)


def som(arq, ss, d): return np.frombuffer(ler(arq, ss, d, "-ac", "1", "-ar", "8000", "-af", "highpass=200,lowpass=3400", "-f", "f32le"), np.float32)


def main():
    if len(sys.argv) < 4: print(__doc__); return
    f, t, T = sys.argv[1], sys.argv[2], float(sys.argv[3])
    q, r = quadros(f, T, .8), quadros(t, 0, 60); n = len(q)
    e = [((q - r[i:i + n]) ** 2).mean() for i in range(len(r) - n)]; tv = int(np.argmin(e)) / 24
    x, y = som(f, T, 1.6), som(t, 0, 60); L = len(y) + len(x)
    c = np.fft.irfft(np.fft.rfft(y, L) * np.conj(np.fft.rfft(x, L)), L)[:len(y)]; ta = int(np.argmax(np.abs(c))) / 8000
    print(f"{T:.1f} s: imagem no take {tv:.2f} s, som {ta:.2f} s, diferença {1000 * (ta - tv):+.0f} ms (até 60 ms ninguém nota)")


if __name__ == "__main__": main()
