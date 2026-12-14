"""14/12: o Seedance falou "turpa" no t08g; troca só essa palavra pelo "turma" da gravação-guia (mesma voz).
Saída: audio/correcoes/t08g_audio.wav (áudio inteiro do take, só a palavra trocada). O pos.py lê este arquivo no lugar do som do take."""
import subprocess, numpy as np, soundfile as sf
from pathlib import Path
B = Path(__file__).resolve().parent.parent
SR = 48000
def ler(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
take = ler(B / "seedance/takes/t08g_seedance_2.5.mp4")
guia = ler(B / "audio/guia/t08g.wav")
# scribe: take "turpa" 2.98-3.32 ; guia "turma" 3.04-3.38 (mesma duração)
T0, T1, DESL = 2.93, 3.42, 0.06          # janela no take e deslocamento take->guia
X = 0.020                                 # cross-fade nas bordas
i0, i1 = int(T0 * SR), int(T1 * SR)
g = guia[i0 + int(DESL * SR): i1 + int(DESL * SR)].copy()
nucleo = slice(int(0.05 * SR), int(0.39 * SR))    # a palavra em si, para casar o volume
rms = lambda a: float(np.sqrt(np.mean(a ** 2)) + 1e-9)
g *= rms(take[i0:i1][nucleo]) / rms(g[nucleo])
n = int(X * SR)
w = np.ones(len(g), np.float32); w[:n] = np.linspace(0, 1, n); w[-n:] = np.linspace(1, 0, n)
out = take.copy()
out[i0:i1] = take[i0:i1] * (1 - w[:, None]) + g * w[:, None]
sf.write(B / "audio/correcoes/t08g_audio.wav", out, SR, subtype="FLOAT")
print("ok", len(out) / SR, "s; ganho", round(rms(take[i0:i1][nucleo]) / rms(guia[i0 + int(DESL*SR): i1 + int(DESL*SR)][nucleo]), 2))
