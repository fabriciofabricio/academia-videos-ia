"""Peças que todos os scripts do padrão Pixar usam: pastas, leitura dos dados do filme, ffmpeg e a chave do ElevenLabs.
Os dados do vídeo ficam em filme.py (o único arquivo que se edita para um vídeo novo)."""
import json, re, subprocess, sys, unicodedata
from pathlib import Path

B = Path(__file__).resolve().parents[1]          # projetos/<nome>
RAIZ = B.parents[1]                              # raiz do repositório
sys.path[:0] = [str(Path(__file__).resolve().parent), str(RAIZ)]
FPS = 24
MODELO = "seedance_2.5_draft"
LENTO = 1.4                                      # geração com fala: guia e voz 1,4x mais lentos; a montagem devolve a velocidade
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass


def ler(rel, padrao=None):
    f = B / rel
    if not f.exists():
        if padrao is None: raise SystemExit(f"falta {f} (veja a ordem dos comandos em ferramentas/LEIA-ME.md)")
        return padrao
    return json.loads(f.read_text(encoding="utf-8"))


def gravar(rel, dados):
    f = B / rel; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")


def ff(*a, cwd=None): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, cwd=cwd)


def duracao(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def take(t):
    """arquivo de um take pelo id com a letra (P0050b)"""
    return B / f"seedance/takes/{t}_{MODELO}.mp4"


def chave():
    from kit.config import exigir
    return exigir("ELEVENLABS_API_KEY")


def simples(s):
    """palavra sem acento, pontuação e maiúscula, para comparar o que foi ouvido com o que está na letra"""
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def saida_video(arq, w, h, crf=14, extra=()):
    """abre um ffmpeg que recebe quadros BGR pela entrada padrão"""
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                             "-an", *extra, "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
