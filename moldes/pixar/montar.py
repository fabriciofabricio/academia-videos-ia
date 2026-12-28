"""Montagem: cada plano sai da sua geração, já no tempo da trilha. Sem nitidez, zoom, tremor ou transição de editor: o movimento vem todo do take.
  python montar.py --previa [--so P0010,P0030]     render/previa.mp4 (o que ainda não tem take entra com o guia, no modo A, ou preto)
  python montar.py --versao v1                     entregas/NOME_v1.mp4
Filme longo (10 min ou mais de render): --separado roda num processo próprio, que não morre se a sessão fechar; log em render/montagem.log, termina com FIM.

Ajustes por plano em escolha.json (o labial.py também grava lá):
  "P0010": "b"          usa o take P0010b (padrão: a letra mais nova)
  "p2": {"src": "P0010c",  outro take;   "ini": 0.4,  segundo do take em que o plano começa;   "v": 1.0,  velocidade;
         "mapa": [[t_take, t_no_plano], ...],  boca na voz;   "borra"/"some": [x0, y0, x1, y1]  área (0 a 1) com rótulo ou emblema de terceiro}"""
import hashlib, io, json, math, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from comum import B, FPS, MODELO, RAIZ, duracao, ff, ler, saida_video, take
import filme as F
from legenda import legenda

R, S, W, H = B / "render", B / "render/seg", 1080, 1920
ES = ler("escolha.json", {}); FA = ler("seedance/filme.json"); _Q = {}
INFO = {n: p for n, p in F.PLANOS.items()} | {p["n"]: p for g in F.GERACOES for p in g.get("sem_base", [])}


def acha(i):
    if i in ES: return take(i + ES[i])
    fs = sorted((B / "seedance/takes").glob(f"{i}?_{MODELO}.mp4")); return fs[-1] if fs else None


def fixo(f):
    """o Seedance entrega quadros com tempo variável: tudo a 24 fixos antes de medir ou cortar"""
    c = R / "cfr" / f.name; c.parent.mkdir(parents=True, exist_ok=True)
    if not c.exists() or c.stat().st_mtime < f.stat().st_mtime:
        t = c.with_suffix(".parte.mp4"); ff("-i", f, "-an", "-vf", f"fps={FPS}", "-c:v", "libx264", "-crf", "6", "-preset", "fast", "-pix_fmt", "yuv420p", t); t.replace(c)
    return c


def saltos(f):
    """diferença entre quadros vizinhos, para achar o corte real"""
    if f in _Q: return _Q[f]
    c = cv2.VideoCapture(str(f)); a, D = None, [0.]
    while True:
        ok, q = c.read()
        if not ok: break
        q = cv2.resize(q, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32)
        if a is not None: D.append(float(np.abs(q - a).mean()))
        a = q
    _Q[f] = D; return D


def corte(f, t):
    """o corte de verdade perto do instante previsto (até 7 quadros)"""
    if t < .05: return 0
    D = saltos(f); k = round(t * FPS); nota = lambda x: D[x] - 1.5 * max(D[x - 1], D[x + 1]); j = max(range(max(2, k - 7), min(len(D) - 2, k + 8)), key=lambda x: nota(x) - .35 * abs(x - k), default=k)
    return j if j < len(D) - 1 and nota(j) > 4 else k


def limpa(i, e):
    h, w = i.shape[:2]
    if e.get("borra"):      # rótulo de terceiro num canto: borra só ali, com borda suave
        x0, y0, x1, y1 = e["borra"]; m = np.zeros((h, w), np.float32); m[max(0, int(y0 * h)):int(y1 * h), int(x0 * w):int(x1 * w)] = 1; m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]; i = (i * (1 - m) + cv2.GaussianBlur(i, (0, 0), 7) * m).astype(np.uint8)
    if e.get("some"):       # emblema de terceiro: reconstrói pelo que está em volta
        x0, y0, x1, y1 = e["some"]; m = np.zeros((h, w), np.uint8); cv2.ellipse(m, (int((x0 + x1) / 2 * w), int((y0 + y1) / 2 * h)), (int((x1 - x0) / 2 * w), int((y1 - y0) / 2 * h)), 0, 0, 360, 255, -1)
        j = cv2.inpaint(i, m, 5, cv2.INPAINT_TELEA); k = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None] / 255.; i = (i * (1 - k) + cv2.GaussianBlur(j, (0, 0), 1.2) * k).astype(np.uint8)
    return i


def plano(x):
    """um plano pronto, com o número EXATO de quadros (um a mais ou a menos e a boca desliza até o fim do filme)"""
    r, k, p = x; n, N = p["n"], p["quadros"]; e = ES.get(f"p{n}", {}); P = INFO[n]; f0 = take(e["src"]) if "src" in e else acha(r["id"]); out = dict(n=n, t=p["t"], N=N, falta=f0 is None or not f0.exists())
    if out["falta"]:
        f = B / f"seedance/guias/{r['id']}.mp4"
        if not f.exists():
            out["arq"] = S / f"preto_{N}.mp4"
            if not out["arq"].exists(): ff("-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}", "-frames:v", N, "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-vf", "setsar=1", out["arq"])
            return out
        e = {}
    else: f = fixo(f0)
    a = corte(f, p["ini"]); b = corte(f, p["fim"]) if k + 1 < len(r["planos"]) else len(saltos(f)); v = p["v"]
    v = e.get("v", min(v, (b - a - .5) / N) if b - a < N * v else v); a = e["ini"] * FPS if "ini" in e else a; tela = None if out["falta"] else P.get("tela"); arte = 0
    if tela:
        import telas; arte = (B / "ferramentas/telas.py").stat().st_mtime
    sig = json.dumps([str(f), f.stat().st_mtime, a, b, v, N, tela, arte, P.get("pb"), e]); arq = out["arq"] = S / f"p{n}_{hashlib.md5(sig.encode()).hexdigest()[:10]}.mp4"
    if arq.exists(): return out
    c = cv2.VideoCapture(str(f)); Q = []
    while True:
        ok, i = c.read()
        if not ok: break
        Q.append(i)
    ks = [a + q * v + .25 for q in range(N)]
    if e.get("mapa"):       # cada palavra do take cai na palavra da trilha; antes e depois, velocidade natural
        mt, mc = ([m[j] * FPS for m in e["mapa"]] for j in (0, 1)); ks = [mt[0] + (q - mc[0]) * v if q < mc[0] else mt[-1] + (q - mc[-1]) * v if q > mc[-1] else float(np.interp(q, mc, mt)) for q in range(N)]; ks = [max(a, x) + .25 for x in ks]
    h, w = Q[0].shape[:2]; br = arq.with_suffix(".b.mp4"); g = saida_video(br, w, h, 7, ("-vf", f"scale={W}:-2:flags=lanczos", "-preset", "fast"))
    for x_ in ks: g.stdin.write(limpa(Q[max(0, int(min(b - 1, len(Q) - 1, x_)))], e).tobytes())
    g.stdin.close(); g.wait()
    if tela: t = arq.with_suffix(".t.mp4"); telas.encaixar(br, t, tela, *P.get("faixa", (0., 1.))); t.replace(br)
    ff("-i", br, "-vf", f"hqdn3d=0.5:0.4:1.2:1.2,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}" + (",hue=s=0" if P.get("pb") else "") + ",setsar=1", "-frames:v", N, "-r", FPS,
       "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", arq); br.unlink()
    q = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(arq)], capture_output=True, text=True).stdout.strip().strip(",") or 0)
    if q != N: arq.unlink(); raise RuntimeError(f"plano {n}: {q} quadros em vez de {N}")
    return out


def cartela(c, N, anterior):
    """logo da marca e textos sobre o último quadro desfocado; entra com um golpe leve"""
    from PIL import Image, ImageDraw, ImageFilter
    from telas import fonte
    r = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.3", "-i", str(anterior), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    fu = Image.blend(Image.open(io.BytesIO(r)).convert("RGB").filter(ImageFilter.GaussianBlur(46)), Image.new("RGB", (W, H), (14, 10, 22)), .52); art = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(art); y = 620
    try:
        from kit.config import marca
        m = marca(B); lg = m.get("_logo_branco") or m.get("_logo")
        if lg and not lg.endswith(".svg"): i = Image.open(lg).convert("RGBA"); i.thumbnail((620, 330)); art.alpha_composite(i, ((W - i.width) // 2, y)); y += i.height + 60
    except (SystemExit, OSError): print("AVISO: cartela sem logo (confira marca/marca.json do projeto)")
    for txt, tam in c["linhas"]:
        f = fonte(tam)
        while d.textlength(txt, font=f) > W * .88: f = fonte(f.size - 2)
        d.text((W / 2, y), txt, font=f, fill=(255, 255, 255, 255), anchor="ma"); y += int(f.size * 1.35)
    o = S / "cartela.mp4"; g = saida_video(o, W, H, 14, ("-preset", "medium", "-vf", "setsar=1"))
    for k in range(N):
        z = 1 + .16 * math.exp(-k / 2.2); a = art.resize((int(W * z), int(H * z)), Image.LANCZOS); x, y0 = (a.width - W) // 2, (a.height - H) // 2; q = fu.convert("RGBA"); q.alpha_composite(a.crop((x, y0, x + W, y0 + H))); g.stdin.write(np.asarray(q.convert("RGB"))[..., ::-1].tobytes())
    g.stdin.close(); g.wait(); return o


def main():
    a = sys.argv[1:]; opt = lambda n, d=None: a[a.index(n) + 1] if n in a else d
    if "--previa" not in a and "--versao" not in a: print(__doc__); return
    S.mkdir(parents=True, exist_ok=True)
    if "--separado" in a:
        a.remove("--separado"); c = f'"{sys.executable}" "{__file__}" ' + " ".join(a)
        if sys.platform == "win32":
            log = R / "montagem.log"; ps = f"(Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{{CommandLine='cmd /c \"{c} > \"{log}\" 2>&1 & echo FIM >> \"{log}\"\"'}}).ProcessId"
            print("processo", subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip(), "| acompanhe:", log)
        else: subprocess.Popen(f"({c}; echo FIM) > '{R / 'montagem.log'}' 2>&1", shell=True, start_new_session=True)
        return
    so = opt("--so"); X = [(r, k, p) for r in FA if not so or r["id"] in so.split(",") for k, p in enumerate(r["planos"])]
    if not X: raise SystemExit("nenhuma geração com esse id")
    for f in {acha(r["id"]) for r, _, _ in X} - {None}: f.exists() and fixo(f)
    with ThreadPoolExecutor(4) as ex: ev = list(ex.map(plano, X))
    falta = [e["n"] for e in ev if e["falta"]]
    if falta: print("sem take:", falta)
    if falta and "--versao" in a: raise SystemExit("não entrego com plano sem take. Use --previa para ver o que já existe")
    t0 = round(ev[0]["t"] * FPS) / FPS; arqs = [e["arq"] for e in ev]; N = sum(e["N"] for e in ev)
    if F.CARTELA and not so: n = round(duracao(B / F.AUDIO) * FPS) - round(F.CARTELA["t"] * FPS); arqs.append(cartela(F.CARTELA, n, arqs[-1])); N += n
    dv = N / FPS; da = duracao(B / F.AUDIO)
    if not so and abs(da - dv) > .1: print(f"AVISO: o vídeo tem {dv:.2f} s e o áudio {da:.2f} s. Ajuste FIM ou CARTELA no filme.py")
    (R / "lista.txt").write_text("".join(f"file '{x.as_posix()}'\n" for x in arqs), encoding="utf-8"); ff("-f", "concat", "-safe", "0", "-i", R / "lista.txt", "-c", "copy", R / "corte.mp4")
    ord_ = sorted((e["t"] - t0, INFO[e["n"]].get("leg", 1190)) for e in ev); altura = lambda t: next((y for x, y in reversed(ord_) if x <= t), ord_[0][1])
    L = [dict(l, ws=[dict(w, a=w["a"] - t0, b=w["b"] - t0) for w in l["ws"]]) for l in ler("audio/linhas.json") if l["b"] > t0 and l["a"] < t0 + sum(e["N"] for e in ev) / FPS]; legenda(L, altura, R / "legenda.ass", F.TROCAS)
    out = R / "previa.mp4" if "--previa" in a else B / f"entregas/{F.NOME}_{opt('--versao')}.mp4"; out.parent.mkdir(exist_ok=True)
    ff("-i", R / "corte.mp4", "-ss", t0, "-t", dv, "-i", B / F.AUDIO, "-filter_complex", "[0:v]ass=legenda.ass:fontsdir=../fontes[v]", "-map", "[v]", "-map", "1:a",
       "-af", f"loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000,afade=t=out:st={max(0, dv - .6):.2f}:d=0.6", "-t", dv, "-c:v", "libx264", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M",
       "-preset", "fast" if "--previa" in a else "medium", "-pix_fmt", "yuv420p", "-r", FPS, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out, cwd=R)
    print("pronto:", out, f"{dv:.2f} s")


if __name__ == "__main__": main()
