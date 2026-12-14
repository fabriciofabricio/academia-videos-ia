"""Folha de revisão de um take: 3 quadros por plano (começo, meio, fim) com o rótulo do plano.
    python ia13/ferramentas/folha_take.py h01 [arquivo.mp4]   -> ia13/render/folhas/<arquivo>.jpg
"""
import json, subprocess, sys
from pathlib import Path

from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent.parent
FILME = {t["id"]: t for t in json.loads((BASE / "ferramentas" / "filme_gerado.json").read_text(encoding="utf-8"))}
tid = sys.argv[1]
t = FILME[tid]
arq = Path(sys.argv[2]) if len(sys.argv) > 2 else sorted((BASE / "seedance" / "takes").glob(f"{t['no']}_seedance_2.5*.mp4"),
                                                          key=lambda p: p.stat().st_mtime)[-1]
out = BASE / "render" / "folhas"
out.mkdir(parents=True, exist_ok=True)
w, h = 180, 320
linhas = []
for p in t["planos"]:
    ims = []
    for f in (0.12, 0.5, 0.9):
        ts = p["ini"] + (p["fim"] - p["ini"]) * f
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(arq), "-frames:v", "1", "-vf", f"scale={w}:{h}",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        from io import BytesIO
        ims.append(Image.open(BytesIO(r.stdout)).convert("RGB") if r.stdout else Image.new("RGB", (w, h)))
    linhas.append((p, ims))
cols = 3
F = Image.new("RGB", (w * cols * 2 + 10, h * ((len(linhas) + 1) // 2)), "white")
for k, (p, ims) in enumerate(linhas):
    x0, y0 = (k % 2) * (w * cols + 10), (k // 2) * h
    for i, im in enumerate(ims):
        F.paste(im, (x0 + i * w, y0))
    ImageDraw.Draw(F).text((x0 + 4, y0 + 4), f"P{p['n']} {p['ini']:.1f}-{p['fim']:.1f} {','.join(p['fala'])}", fill=(255, 255, 0))
dst = out / f"{arq.stem}.jpg"
F.save(dst, quality=82)
print(dst)
