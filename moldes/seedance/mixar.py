"""Junta diálogo + música sem a trilha cobrir a voz. A música abaixa por CONVERSA, e não a cada palavra: com sidechain comum ela voltava
ao nível da voz em toda pausa e "bombeava" (reprovado num vídeo de exemplo).
    python projetos/<nome>/ferramentas/mixar.py dialogo.wav musica.wav saida.wav [--abaixa 13] [--musica 1.0]
dialogo.wav = tudo o que não é música (falas, narração, passos). Os três no mesmo tempo, desde o segundo 0.
Alvo: diálogo 12 a 16 dB acima da música durante a conversa; o programa mede e avisa. Vídeo já pronto? Troque só o som:
    ffmpeg -i video.mp4 -i saida.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -af loudnorm=I=-14:TP=-1.5 video_v2.mp4
"""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt

SR = 48000
CAVA_VOZ = 0.5      # tira mais isto da faixa de 1 a 4 kHz da música (0,5 = -6 dB), onde a voz é entendida
PAUSA = 1.6         # pausa menor que isto (s) não deixa a música voltar
ANTES, DEPOIS = 0.35, 0.6       # abre antes da fala e segura depois dela


def ler(p):
    tmp = Path(tempfile.mkdtemp()) / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vn", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", str(tmp)], check=True)
    return sf.read(str(tmp), dtype="float32")[0]


def conversas(d, passo):
    """Trechos com fala: energia de 300 a 3400 Hz em quadros de 20 ms, juntando pausas curtas e descartando estalos."""
    voz = sosfiltfilt(butter(4, [300, 3400], btype="band", fs=SR, output="sos"), d.mean(1)).astype("float32")
    nq = len(d) // passo
    e = 10 * np.log10(np.mean(voz[:nq * passo].reshape(nq, passo) ** 2, axis=1) + 1e-12)
    reg = []
    for i in np.where(e > -44)[0]:
        if reg and (i - reg[-1][1]) * 0.02 < PAUSA: reg[-1][1] = i + 1
        else: reg.append([i, i + 1])
    return [(a, b) for a, b in reg if (b - a) * 0.02 >= 0.15], nq


def mixar(d, m, abaixa=13.0):
    """-> (mistura, música já abaixada, conversas)"""
    n = len(d); m = np.pad(m[:n], ((0, max(0, n - len(m))), (0, 0))).copy(); passo = int(0.02 * SR)
    reg, nq = conversas(d, passo)
    alvo = np.zeros(nq, "float32")
    for a, b in reg: alvo[max(0, a - int(ANTES / 0.02)):min(nq, b + int(DEPOIS / 0.02))] = 1
    env = np.zeros(nq, "float32"); desce, volta = 0.02 / 0.25, 0.02 / 0.9
    for k in range(1, nq):
        p = env[k - 1]; env[k] = min(alvo[k], p + desce) if alvo[k] > p else max(alvo[k], p - volta)
    env = np.interp(np.arange(n) / passo, np.arange(nq), env).astype("float32")
    faixa = sosfiltfilt(butter(2, [1000, 4000], btype="band", fs=SR, output="sos"), m, axis=0).astype("float32")
    m = (m - CAVA_VOZ * env[:, None] * faixa) * (10 ** (-abaixa * env / 20))[:, None].astype("float32")
    return d + m, m, reg


def main():
    a = sys.argv[1:]; opt = lambda n, d: float(a[a.index(n) + 1]) if n in a else d
    if len(a) < 3: print(__doc__); return
    d, m = ler(a[0]), ler(a[1]) * opt("--musica", 1.0)
    mix, mus, reg = mixar(d, m, opt("--abaixa", 13.0))
    sf.write(a[2], mix, SR, subtype="FLOAT")
    q = lambda x: 10 * np.log10(np.mean(np.concatenate([x[int(i * .02 * SR):int(j * .02 * SR)] for i, j in reg]) ** 2) + 1e-12) if reg else 0
    dif = q(d) - q(mus)
    print(f"{len(reg)} conversas, {sum(j - i for i, j in reg) * .02:.0f} s de fala. Diálogo {dif:.1f} dB acima da música (alvo: 12 a 16)." +
          ("" if 12 <= dif <= 16 or not reg else f" Ajuste com --musica {opt('--musica', 1.0) * 10 ** ((dif - 14) / 20):.2f}"))


if __name__ == "__main__": main()
