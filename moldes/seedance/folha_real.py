"""Folha dos planos REAIS de um take gerado (cortes detectados pelo ffmpeg, não os previstos).

uso: python projetos/<nome>/ferramentas/folha_real.py <id>   ->  projetos/<nome>/render/folhas/<arquivo>_real.jpg
Cada plano: 2 quadros (25% e 75%) com o intervalo em segundos do arquivo bruto.
"""
import re, subprocess, sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
TAKES = BASE / "seedance" / "takes"


def arquivo(tid):
    fs = sorted(TAKES.glob(f"{tid}*_seedance*.mp4"), key=lambda p: p.stat().st_mtime)
    if not fs:
        sys.exit(f"sem take {tid}")
    return fs[-1]


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def cortes(p, lim=0.25):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-vf", f"select='gt(scene,{lim})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    ts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    d = dur(p)
    pts = [0.0] + [t for t in ts if t > 0.4] + [d]
    return [(round(a, 2), round(b, 2)) for a, b in zip(pts, pts[1:]) if b - a > 0.3]


def quadro(p, t, w=300):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1", "-vf", f"scale={w}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def main():
    tid = sys.argv[1]
    p = arquivo(tid)
    pl = cortes(p)
    ims = []
    for i, (a, b) in enumerate(pl, 1):
        par = [quadro(p, a + (b - a) * f) for f in (0.25, 0.75)]
        w, h = par[0].size
        c = Image.new("RGB", (w * 2 + 6, h), "white")
        c.paste(par[0], (0, 0)); c.paste(par[1], (w + 6, 0))
        d = ImageDraw.Draw(c)
        f = ImageFont.truetype("arialbd.ttf", 22)
        d.rectangle([0, 0, 190, 30], fill="black")
        d.text((6, 3), f"R{i} {a:.1f}-{b:.1f}", fill="yellow", font=f)
        ims.append(c)
    col = 3
    W, H = ims[0].size
    linhas = (len(ims) + col - 1) // col
    folha = Image.new("RGB", (col * W + (col - 1) * 10, linhas * H + (linhas - 1) * 10), "white")
    for k, im in enumerate(ims):
        folha.paste(im, ((k % col) * (W + 10), (k // col) * (H + 10)))
    out = BASE / "render" / "folhas" / f"{p.stem}_real.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    folha.save(out, quality=82)
    (BASE / "render" / "folhas" / f"{p.stem}_real.json").write_text(json.dumps(pl), encoding="utf-8")
    print(out)
    print(pl)


if __name__ == "__main__":
    main()
