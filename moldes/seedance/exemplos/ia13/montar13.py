"""ia13 — monta "A Cara de Todo Mundo" a partir de ia13/seedance/takes/<id>_seedance_2.5*.mp4.
    python ia13/ferramentas/montar13.py [--so h01,h02] [--sem-cta]
Passos: (1) cada take em 1080x1920/24 fps com o ÁUDIO DO PRÓPRIO TAKE (preferência do usuário) e tela verde encaixada
(telas13.py); (2) CTA: narração da Clara (audio/falas/cta_*.wav) sobre recapitulação + r01/r02 + cartão de oferta;
(3) sobreposições (cartão do grupo com visualizações, cartelas SEMANA, oferta, frase final, logo) em PNG por quadro;
(4) grade "rom-com anos 2000 + referência" (dourado nas altas, verde-azulado nas sombras, halação, grão, vinheta),
legenda das falas pelos tempos da guia (sem transcrição) e áudio em -14 LUFS.
Escolhas de take/corte: ia13/seedance/escolha.json  {"h01": {"arq": "h01_seedance_2.5_v2.mp4", "ini": 0, "fim": 29}}
"""
import json, re, subprocess, sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_telas as PT  # noqa: E402
import telas13 as T13  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
SEED = BASE / "seedance"
R = BASE / "render"
SEG = R / "seg"
OV = R / "ov"
W, H, FPS = 1080, 1920, 24
FILME = {t["id"]: t for t in json.loads((BASE / "ferramentas" / "filme_gerado.json").read_text(encoding="utf-8"))}
PAL = json.loads((BASE / "audio" / "palavras.json").read_text(encoding="utf-8"))
TAKES_DIR = Path(sys.argv[sys.argv.index("--takes") + 1]) if "--takes" in sys.argv else SEED / "takes"
ESC = json.loads((SEED / "escolha.json").read_text(encoding="utf-8")) if (SEED / "escolha.json").exists() else {}
ORDEM = ["h01", "h02", "h03", "t04", "t05", "t06", "t07", "t08", "t09", "v01", "v02", "v03", "v04", "c01", "c02", "c03"]
SAIDA = (R / "teste.mp4") if "--takes" in sys.argv else RAIZ / "entregas" / "2026-12-15_faciality-cara-de-todo-mundo_ia13_v1.mp4"

# tela verde: (take, plano) -> nome da tela em telas13.TELAS
TELAS = {("t04", 2): "post_thais", ("t06", 5): "tablet_kelly", ("t09", 1): "app_livia", ("v01", 1): "selfie",
         ("v03", 2): "msg_henrique", ("r01", 1): "protocolo_clara"}
# cartelas no começo do take: take -> (texto, subtítulo)
CARTELAS = {"v01": ("SEMANA 1", "seis fotos"), "v02": ("SEMANA 2", "o corte"), "v03": ("SEMANA 3", "a pele"),
            "c01": ("4 SEMANAS DEPOIS", "o noivado")}


def run(*a, cwd=None):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True, cwd=cwd)


def dur(arq):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                          str(arq)], text=True).strip())


def arquivo(tid):
    e = ESC.get(tid, {})
    if e.get("arq"):
        return TAKES_DIR / e["arq"]
    no = FILME[tid].get("no", tid)
    cands = sorted(TAKES_DIR.glob(f"{no}_seedance_2.5*.mp4"), key=lambda p: p.stat().st_mtime)
    return cands[-1] if cands else None


def partes(tid):
    """Trechos do take usados no filme, em segundos do take: escolha.json "partes" [[a, b], [a, b, vel], ...] ou ini/fim.
    vel < 1 desacelera o trecho (ex. 0.55 no plano de celular curto demais para ler a tela)."""
    e, t = ESC.get(tid, {}), FILME[tid]
    if e.get("partes"):
        return [(float(x[0]), float(x[1]), float(x[2]) if len(x) > 2 else 1.0) for x in e["partes"]]
    return [(float(e.get("ini", 0.0)), float(e.get("fim", t["planos"][-1]["fim"])), 1.0)]


def corte(tid):
    ps = partes(tid)
    return ps[0][0], ps[-1][1]


def take_para_filme(tid, ts):
    """Tempo do take -> tempo dentro do segmento montado (None se cai num trecho cortado)."""
    acc = 0.0
    for a, b, v in partes(tid):
        if a <= ts <= b:
            return acc + (ts - a) / v
        acc += (b - a) / v
    return None


# ------------------------------------------------------------------ 1. takes
def preparar_take(tid):
    src = arquivo(tid)
    if src is None:
        print(f"  {tid}: SEM TAKE"); return None
    ps = partes(tid)
    d = sum((b - a) / v for a, b, v in ps)
    base = SEG / f"{tid}_base.mp4"
    marca = SEG / f"{tid}_partes.json"
    assinatura = json.dumps([src.name, ps])
    if not base.exists() or base.stat().st_mtime < src.stat().st_mtime or not marca.exists() or marca.read_text() != assinatura:
        fil = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)/{v}[v{i}];"
                      f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS{f',atempo={v}' if v != 1 else ''}[a{i}];"
                      for i, (a, b, v) in enumerate(ps))
        fil += "".join(f"[v{i}][a{i}]" for i in range(len(ps))) + f"concat=n={len(ps)}:v=1:a=1[vv][aa];"
        fil += f"[vv]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1[v]"
        tmp = base.with_suffix(".tmp.mkv")
        run("-i", src, "-filter_complex", fil, "-map", "[v]", "-map", "[aa]", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", tmp)
        run("-i", tmp, "-c:v", "copy", "-an", base)
        run("-i", tmp, "-vn", "-c:a", "pcm_s16le", SEG / f"{tid}.wav")
        tmp.unlink()
        marca.write_text(assinatura)
        (SEG / f"{tid}.mp4").unlink(missing_ok=True)
    final = SEG / f"{tid}.mp4"
    planos = [(k, v) for k, v in TELAS.items() if k[0] == tid]
    if planos and not final.exists():
        T13.encaixar(base, final, planos[0][1])
    elif not planos:
        final = base
    return final, SEG / f"{tid}.wav", d


# ------------------------------------------------------------------ legendas: texto do roteiro nos tempos REAIS do take
def eventos_fala(tid, desloc):
    """O Seedance refaz o tempo das falas: as palavras do roteiro são alinhadas à transcrição do próprio take
    (conferir_audio.py, ElevenLabs Scribe) e levadas para o tempo do filme (desloc = início do take no filme)."""
    import difflib
    import conferir_audio as CA
    src = arquivo(tid)
    ws = [w for w in CA.transcrever(src)["words"] if w.get("type") == "word" and CA.norm(w["text"])]
    esp = [w["t"] for p in FILME[tid]["planos"] for fid in p["fala"] for w in PAL[fid]]
    sm = difflib.SequenceMatcher(a=[CA.norm(x) for x in esp], b=[CA.norm(w["text"]) for w in ws], autojunk=False)
    ev = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "delete" or b1 == b0:
            continue
        if op == "insert":
            pares = [(ws[k]["text"], ws[k]["start"], ws[k]["end"]) for k in range(b0, b1)]
        else:
            t0, t1, n = ws[b0]["start"], ws[b1 - 1]["end"], a1 - a0
            pares = [(esp[a0 + k], t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n) for k in range(n)] if n != b1 - b0 else \
                [(esp[a0 + k], ws[b0 + k]["start"], ws[b0 + k]["end"]) for k in range(n)]
        for txt, ta, tb in pares:
            fa, fb = take_para_filme(tid, ta), take_para_filme(tid, tb)
            if fa is not None:
                ev.append({"t": txt, "a": desloc + fa, "b": desloc + (fb if fb is not None else fa + 0.3)})
    return ev


def tempo(s):
    h, s = divmod(max(0, s), 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def escrever_ass(pal, arq):
    blocos, cur = [], []
    for p in pal:
        if cur and (len(cur) == 3 or p["a"] - cur[-1]["b"] > 0.35 or p["b"] - cur[0]["a"] > 1.3
                    or re.search(r"[.?!,:]$", cur[-1]["t"])):
            blocos.append(cur); cur = []
        cur.append(p)
    if cur:
        blocos.append(cur)
    ev = []
    for bl in blocos:
        for k, p in enumerate(bl):
            fim = bl[k + 1]["a"] if k + 1 < len(bl) else p["b"] + 0.2
            partes = [(r"{\c&H7FD8FF&}" + q["t"] + r"{\c&HFFFFFF&}") if j == k else q["t"] for j, q in enumerate(bl)]
            ev.append([p["a"], fim, " ".join(partes)])
    ev.sort()
    for i in range(len(ev) - 1):
        ev[i][1] = min(ev[i][1], ev[i + 1][0])
    arq.write_text("\n".join([
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
        "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Leg,Inter SemiBold,68,&H00FFFFFF,&H00FFFFFF,&H00101010,&H78000000,0,0,0,0,100,100,0,0,1,4.5,1.5,2,90,90,520,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *[f"Dialogue: 0,{tempo(a)},{tempo(b)},Leg,,0,0,0,,{x}" for a, b, x in ev if b - a > 0.04]]) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ sobreposições (PNG por quadro)
def render_ov(nome, n_quadros, func):
    """func(t_seg) -> RGBA W x H. Grava OV/<nome>/%04d.png (só refaz se faltar)."""
    pasta = OV / nome
    if pasta.exists() and len(list(pasta.glob("*.png"))) == n_quadros:
        return pasta
    pasta.mkdir(parents=True, exist_ok=True)
    for f in pasta.glob("*.png"):
        f.unlink()
    for i in range(n_quadros):
        func(i / FPS).save(pasta / f"{i:04d}.png", compress_level=1)
    return pasta


def tela_cheia(lay, y):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(lay, ((W - lay.width) // 2, y))
    return im


def ov_cartela(txt, sub, d):
    return lambda t: tela_cheia(PT.cartela_capitulo(txt, sub, t, d), 300)


def ov_grupo(d, thumb):
    """Fim do hook: o vídeo da Paloma no grupo 'Niver da Thaís', visualizações subindo."""
    def f(t):
        p = min(1.0, t / d)
        views = int(12 + (1284 - 12) * (min(1, t / (d * 0.85)) ** 2.2))
        c = cartao_grupo13(min(1, t / 1.2), views, thumb)
        s, pad = PT.sombra(c)
        a = PT.saida(t / 0.4) * (1 - PT.suave((t - (d - 0.35)) / 0.35))
        s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
        return tela_cheia(s, 330 + int((1 - PT.saida(t / 0.5)) * 60))
    return f


def cartao_grupo13(p, views, thumb):
    from PIL import ImageDraw
    w, head = 860, 128
    im = Image.new("RGBA", (w, 820), PT.WA_FUNDO + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, head), fill=(246, 246, 246))
    av = PT.circulo(PT.recorte("THAIS", (0.25, 0.08, 0.75, 0.45)), 76)
    im.alpha_composite(av, (40, 26))
    PT.escrever(im, (136, 26), "Niver da Thaís 👑", PT.F(36, "SemiBold"), (17, 17, 17))
    PT.escrever(im, (136, 72), "Paloma, Rebeca, Thaís, Henrique +38", PT.F(27), PT.WA_CINZA)
    a = PT.saida(p / 0.4)
    if a > 0:
        bw, bx, by = 620, 24, head + 40
        bol = Image.new("RGBA", (bw, 600), (0, 0, 0, 0))
        db = ImageDraw.Draw(bol)
        db.rounded_rectangle((0, 0, bw - 1, 599), radius=18, fill=(255, 255, 255))
        PT.escrever(bol, (18, 12), "Paloma", PT.F(29, "SemiBold"), (204, 64, 118))
        th = PT.redondo(PT.cobrir(thumb, (bw - 16, 380)), 12)
        bol.alpha_composite(th, (8, 54))
        cx, cy = bw // 2, 54 + 190
        db.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=(0, 0, 0, 120))
        db.polygon([(cx - 15, cy - 25), (cx - 15, cy + 25), (cx + 27, cy)], fill=(255, 255, 255))
        PT.escrever(bol, (18, 446), "A cara da Clara 💀😂", PT.F(34), (17, 17, 17))
        PT.escrever(bol, (18, 500), f"👁 {views:,} visualizações".replace(",", "."), PT.F(30, "SemiBold"), (0, 150, 90))
        PT.escrever(bol, (bw - 18, 506), "23:48", PT.F(24), PT.WA_CINZA, "ra")
        bol = PT.redondo(bol, 18)
        bol.putalpha(bol.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(bol, (bx, by + int((1 - a) * 40)))
    return PT.redondo(im, 34)


# ------------------------------------------------------------------ montagem
def main():
    for p in (SEG, OV):
        p.mkdir(parents=True, exist_ok=True)
    so = sys.argv[sys.argv.index("--so") + 1].split(",") if "--so" in sys.argv else None
    ordem = [t for t in ORDEM if not so or t in so]
    pecas, pal, ovs, pos = [], [], [], 0.0
    for tid in ordem:
        r = preparar_take(tid)
        if r is None:
            continue
        v, a, d = r
        pecas.append((v, a, d))
        pal += eventos_fala(tid, pos)
        if tid in CARTELAS:
            txt, sub = CARTELAS[tid]
            ovs.append((pos + 0.3, render_ov(f"cartela_{tid}", int(2.4 * FPS), ov_cartela(txt, sub, 2.4))))
        if tid == "h03":   # o vídeo vai pro grupo no fim do hook (últimos 3,2 s)
            thumb = Image.open(SEG / "_thumb_h02.jpg") if (SEG / "_thumb_h02.jpg").exists() else None
            if thumb is None and (SEG / "h02_base.mp4").exists():
                run("-ss", "4.0", "-i", SEG / "h02_base.mp4", "-frames:v", "1", SEG / "_thumb_h02.jpg")
                thumb = Image.open(SEG / "_thumb_h02.jpg")
            if thumb is not None:
                ovs.append((pos + d - 3.4, render_ov("grupo_h03", int(3.4 * FPS), ov_grupo(3.4, thumb.convert("RGB")))))
        pos += d
    # CTA
    if "--sem-cta" not in sys.argv and not so:
        import cta13
        v, a, d, pal_cta, ov_cta = cta13.montar(pos)
        pecas.append((v, a, d)); pal += pal_cta; ovs += ov_cta
        pos += d
    # concatena vídeo e áudio
    lista = R / "lista.txt"
    lista.write_text("".join(f"file '{v.as_posix()}'\n" for v, _, _ in pecas), encoding="utf-8")
    run("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", R / "bruto.mp4")
    ins = []
    for _, a, d in pecas:
        ins += ["-i", a]
    fil = "".join(f"[{i}]atrim=0:{d:.3f},apad=whole_dur={d:.3f}[a{i}];" for i, (_, _, d) in enumerate(pecas))
    fil += "".join(f"[a{i}]" for i in range(len(pecas))) + f"concat=n={len(pecas)}:v=0:a=1[o]"
    run(*ins, "-filter_complex", fil, "-map", "[o]", R / "bruto.wav")
    m = json.loads(subprocess.run(["ffmpeg", "-hide_banner", "-i", str(R / "bruto.wav"), "-af",
                                   "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                                  capture_output=True, text=True).stderr.split("[Parsed_loudnorm")[-1].split("\n", 1)[1].split("}")[0] + "}")
    run("-i", R / "bruto.wav", "-af", f"highpass=f=60,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:"
        f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:linear=true",
        "-ar", "48000", R / "final.wav")
    escrever_ass(pal, R / "legenda.ass")
    # sobreposições + grade + legenda
    ins, fil, ult = ["-i", R / "bruto.mp4"], [], "[0:v]"
    # sombras verde-esmeralda/teal, médios neutros (tira o magenta), altas douradas
    grade = ("colorbalance=rs=-0.045:gs=0.035:bs=0.012:rm=-0.005:gm=0.018:bm=-0.012:rh=0.04:gh=0.022:bh=-0.045,"
             "eq=contrast=1.04:saturation=1.04:gamma=0.98,format=gbrp")   # gbrp antes do blend: em YUV a halação virava magenta
    fil.append(f"{ult}setpts=N/({FPS}*TB),{grade},split[g0][g1];[g1]curves=all='0/0 0.62/0 1/1',gblur=sigma=22,"
               f"colorchannelmixer=rr=1:gg=0.62:bb=0.38[hal];[g0][hal]blend=all_mode=screen:all_opacity=0.24,"
               f"noise=alls=6:allf=t,vignette=PI/5.2,format=yuv420p[gr]")
    ult = "[gr]"
    for i, (t0, pasta) in enumerate(ovs, 1):
        ins += ["-framerate", str(FPS), "-i", (pasta / "%04d.png")]
        fil.append(f"[{i}]setpts=PTS+{t0:.3f}/TB[o{i}];{ult}[o{i}]overlay=eof_action=pass:format=auto[v{i}]")
        ult = f"[v{i}]"
    fil.append(f"{ult}ass=legenda.ass:fontsdir=../fontes[v]")   # caminho relativo (a pasta tem espaço): ffmpeg roda em render/
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    run(*ins, "-i", R / "final.wav", "-filter_complex", ";".join(fil), "-map", "[v]", "-map", f"{len(ovs) + 1}:a",
        "-c:v", "libx264", "-crf", "20", "-maxrate", "14M", "-bufsize", "28M", "-preset", "slow", "-tune", "film", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", SAIDA, cwd=R)
    print(f"pronto: {SAIDA} ({pos:.1f} s)")


if __name__ == "__main__":
    main()
