"""As gerações do filme (uma "fatia" = uma geração do Seedance), a partir do filme.py.
  python fatias.py tempos            duração de cada geração e em que segundo dela entra cada plano e cada fala (escreva as ações do modo B nesses tempos)
  python fatias.py json              grava seedance/filme.json, seedance/takes_a.json (modo A) e seedance/takes_b.json (modo B)
  python fatias.py guias [ids]       vídeos-guia e áudios-guia -> seedance/guias/ (o .ok em render/guia/ marca guia inteiro)
  python fatias.py voz [ids]         só os áudios-guia"""
import math, sys
from concurrent.futures import ProcessPoolExecutor
from comum import B, FPS, LENTO, MODELO, ff, gravar
import blocos_pixar as BP, filme as F, guia as G
from alinhar import fala


def _falas(g, ps, X):
    r = []
    for s, n, quem, tom in g.get("falas", []):
        f = fala(s); p = next(p for p in ps if p["n"] == n)
        r.append(dict(f, n=n, quem=quem, tom=tom, na=round(p["ini"] + (f["a"] - p["t"]) * X, 3), nb=round(p["ini"] + (f["b"] - p["t"]) * X, 3)))
    return r


def _modo_a(g):
    a, b = g["planos"]; P = [n for n in F.PLANOS if a <= n <= b]; X = LENTO if g.get("falas") else 1.
    if len(P) > 3: raise SystemExit(f"geração {a}-{b}: {len(P)} planos. No máximo 3: com 4 o modelo inventa um plano no fim")
    q = [G.quadros(n) for n in P]; nat = [G.base(n)["dur"] * FPS for n in P]; s = sum(q); d = max(4, math.ceil(s * X / FPS - .05)); T = int(d * FPS / X); m = q[:]; E = T - s
    if d > 8: print(f"AVISO: a geração {a}-{b} ficou com {d} s; o ideal é de 4 a 8 s")
    if E < 0: m[-1] += E
    else:      # sobra de tempo: primeiro mais filmagem da própria base, depois desacelera tudo por igual
        cap = [max(0, round(c) - v) if F.PLANOS[n].get("sobra", True) else 0 for n, c, v in zip(P, nat, q)]; c = sum(cap); u = min(1, E / c) if c else 0; m = [v + int(k * u) for v, k in zip(m, cap)]
        if X == 1: z = T / sum(m); m = [round(v * z) for v in m]
        m[-1] += T - sum(m)
    ps, c = [], 0
    for n, o, k, w in zip(P, q, m, nat):
        ia = round(c * X); ib = d * FPS if n == P[-1] else round((c + k) * X); v = X if k <= w + 1 or X > 1 else k / max(o, w)
        ps.append(dict(n=n, t=G.INI[n], quadros=o, ini=round(ia / FPS, 3), fim=round(ib / FPS, 3), gq=k, gl=ib - ia, v=round(v, 4))); c += k
    return dict(id=f"P{int(a * 10):04d}", modo="A", dur=d, planos=ps, falas=_falas(g, ps, X))


def _modo_b(g):
    P = g["sem_base"]; X = LENTO if g.get("falas") else 1.; q = [G.quadros(p["n"]) for p in P]; d = max(4, math.ceil(sum(q) * X / FPS - .05)); T = int(d * FPS / X)
    m = [round(v * T / sum(q)) for v in q]; m[-1] += T - sum(m); ps, c = [], 0
    for p, o, k in zip(P, q, m):
        ia = round(c * X); ib = d * FPS if p is P[-1] else round((c + k) * X)
        ps.append(dict(n=p["n"], t=p["t"], quadros=o, ini=round(ia / FPS, 3), fim=round(ib / FPS, 3), v=round(X if X > 1 else min(1.25, k / o), 4))); c += k
    return dict(id=f"P{int(P[0]['n'] * 10):04d}", modo="B", dur=d, planos=ps, falas=_falas(g, ps, X))


def fatias():
    R = sorted([dict(_modo_b(g) if "sem_base" in g else _modo_a(g), g=g) for g in F.GERACOES], key=lambda r: r["planos"][0]["t"])
    tem = [p["n"] for r in R for p in r["planos"]]; falta = set(G.INI) - set(tem); dup = {n for n in tem if tem.count(n) > 1}
    if falta or dup: raise SystemExit(f"planos sem geração: {sorted(falta)}; planos em duas gerações: {sorted(dup)}")
    return R


def json_():
    R = fatias(); EL = {k: dict(nome=f"{v.split(' (')[0]} {k}", imagem=f"imagens/{k}.jpg", auxiliares=[], descricao=v) for k, v in F.ELENCO.items()}; Q = dict(A=[], B=[])
    for r in R:
        g, i = r["g"], r["id"]; fl = [(f["na"], f["nb"], f["quem"], f["txt"], f["tom"]) for f in r["falas"]]; el = [(k, F.ELENCO[k]) for k in g["els"]]
        if r["modo"] == "A": p = BP.prompt_fatia(i, el, [(x["ini"], x["fim"], F.PLANOS[x["n"]]["desc"]) for x in r["planos"]], g["quem"], g.get("muda", ""), fl)
        else: p = BP.prompt_sem_guia(el, [(x["quadro"], x["camera"], x["acoes"]) for x in g["sem_base"]], fl, g.get("reforcos", []))
        Q[r["modo"]].append(dict(id=i + F.LETRA.get(i, "a"), cena="FILME", titulo="", duracao=r["dur"], elementos=g["els"], imagens=[x[1] for x in g.get("reforcos", [])],
                                 videos=[i] if r["modo"] == "A" else [], **({"audio": f"guias/{i}.wav"} if fl else {}), prompt=p))
    gravar("seedance/filme.json", [{k: v for k, v in r.items() if k != "g"} for r in R])
    for m, estilo in (("A", BP.ESTILO_COM_GUIA), ("B", BP.ESTILO_SEM_GUIA)):
        usados = {k for s in Q[m] for k in s["elementos"]}
        if Q[m]: gravar(f"seedance/takes_{m.lower()}.json", dict(nome=F.NOME, projeto=F.PROJETO_DREAMINA, proporcao="9:16", modelo_padrao=MODELO, resolucoes={MODELO: "480p"}, estilo_global=estilo,
                        elementos={k: v for k, v in EL.items() if k in usados}, imagens=F.IMAGENS, videos={s["videos"][0]: f"guias/{s['videos'][0]}.mp4" for s in Q[m] if s["videos"]}, sequencias=Q[m]))
    n = sum(p["quadros"] for r in R for p in r["planos"]); print(f"{len(R)} gerações, {sum(r['dur'] for r in R)} s gerados para {n / FPS:.2f} s de filme (o áudio tem de ter a mesma duração)")
    if not F.PROJETO_DREAMINA: print("AVISO: preencha PROJETO_DREAMINA no filme.py antes de subir ao canvas")


def voz(r):
    """áudio-guia com a duração da geração e a voz no segundo escrito no prompt (silêncio antes e depois)"""
    if not r["falas"]: return
    c, fc = [], []
    for k, f in enumerate(r["falas"]):
        c += ["-i", B / f"audio/guia/{f['s']}.wav"]; a, b = max(0, f["a"] - f["t0"] - .06), f["b"] - f["t0"] + .12
        fc.append(f"[{k}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,atempo={1 / LENTO:.5f},afade=t=in:d=0.02,adelay={int(max(0, f['na'] - .06) * 1000)}:all=1,asetpts=N/SR/TB,apad[x{k}]")
    n = len(fc); c += ["-f", "lavfi", "-t", r["dur"], "-i", "anullsrc=r=48000:cl=stereo"]; fc.append(f"[{n}]" + "".join(f"[x{k}]" for k in range(n)) + f"amix={n + 1}:normalize=0:duration=first[o]")
    ff(*c, "-filter_complex", ";".join(fc), "-map", "[o]", "-t", r["dur"], "-ar", "48000", B / f"seedance/guias/{r['id']}.wav")


def guia(r):
    O = B / "render/guia"; L = []
    if r["modo"] == "A":
        import cv2; cv2.setNumThreads(2)
        for p in r["planos"]:
            a = O / f"{r['id']}_{p['n']}.mp4"; G.plano(p["n"], p["gq"], a)
            if p["gl"] != p["gq"]:
                z = a.with_suffix(".l.mp4"); ff("-i", a, "-vf", f"setpts=PTS*{p['gl'] / p['gq']:.5f},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,tpad=stop_mode=clone:stop_duration=1",
                                                "-frames:v", p["gl"], "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-threads", "2", z); z.replace(a)
            L.append(f"file '{a.as_posix()}'\n")
        t = O / f"{r['id']}.txt"; t.write_text("".join(L), encoding="utf-8")
        ff("-f", "concat", "-safe", "0", "-i", t, "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "-threads", "2", B / f"seedance/guias/{r['id']}.mp4")
    voz(r); (O / f"{r['id']}.ok").touch(); return r["id"]


def main():
    c, ids = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if c not in ("tempos", "json", "guias", "voz"): print(__doc__); return
    for d in ("seedance/guias", "render/guia"): (B / d).mkdir(parents=True, exist_ok=True)
    if c == "tempos":
        for r in fatias(): print(r["id"], "modo", r["modo"], f"{r['dur']} s |", " ".join(f"plano {p['n']}: {p['ini']:.1f}-{p['fim']:.1f}" for p in r["planos"]), "|", " ".join(f"{f['quem']} fala {f['na']:.1f}-{f['nb']:.1f}: {f['txt']}" for f in r["falas"]))
    elif c == "json": json_()
    else:
        R = [r for r in fatias() if not ids or r["id"] in ids]
        if c == "voz": [voz(r) for r in R]
        else:
            with ProcessPoolExecutor(4) as ex:
                for i in ex.map(guia, R): print(i, "guia pronto", flush=True)


if __name__ == "__main__": main()
