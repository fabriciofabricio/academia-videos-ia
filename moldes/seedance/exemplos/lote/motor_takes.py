"""Motor de prompts usado em quatro vídeos do mesmo lote (herói realista, 3D e dois animes): cada projeto define ESTILO, EL, IMG, LUGAR e TAKES
num arquivo próprio e chama gerar(). Ele calcula os tempos pelas palavras gravadas, parte a fala longa na pausa real e escreve o prompt inteiro.
Lê roteiro.json e audio/palavras.json do projeto; não gasta nada.
Plano = P(tipo, câmera, quadro, ação, fala, quem, dur, som). Gera seedance/takes.json e ferramentas/filme_gerado.json."""
import json, math, os, re
from pathlib import Path
def P(tipo, cam, quadro, acao, fala=None, quem=None, dur=None, som=None, antes=0.45, depois=0.9):
    return dict(tipo=tipo, cam=cam, quadro=quadro, acao=acao, fala=fala, quem=quem, dur=dur, som=som or [], antes=antes, depois=depois)
def T(id, cena, titulo, lugar, els, imgs, mapa, planos, vo=None, extra=""):
    return dict(id=id, cena=cena, titulo=titulo, lugar=lugar, els=els, imgs=imgs, mapa=mapa, planos=planos, vo=vo or [], extra=extra)
VIVO = ("Acting: every character is alive in every shot, with anticipation, weight, follow-through, natural blinks and a small gesture of their own; "
        "listeners react with lips closed. The camera settles before each line. Eyelines stay on scene partners. "
        "A named character is on screen only in the shots whose IN FRAME names them, exactly once; the background holds only anonymous people.")
SOM = ("Dry un-scored production audio only: dialogue and physical foley, zero background music. Every word complete and clearly articulated.")
FIM = "After the last shot there is no new shot: it holds with subtle breathing and gentle ambient life until the very end."
def expandir(planos, pal, lim=5.6):
    """Fala que deixaria o plano longo demais: corta na pausa real mais perto do meio para um close mais fechado do MESMO falante."""
    out = []
    for p in planos:
        if p["fala"]:
            ws = pal[p["fala"]]; tot = ws[-1]["fim"] - ws[0]["ini"]
            c = [i for i in range(1, len(ws)) if re.search(r"[.,:?!]$", ws[i-1]["t"]) and ws[i-1]["fim"] - ws[0]["ini"] >= 1.2 and ws[-1]["fim"] - ws[i]["ini"] >= 1.2]
            if p["antes"] + tot + p["depois"] > lim and c:
                k = min(c, key=lambda i: abs(ws[i-1]["fim"] - ws[0]["ini"] - tot/2)); q = p["quem"]
                out += [{**p, "corte": k, "parte": "A"}, {**P(f"Close-up of {q}, head and shoulders, three-quarter view", "same side and eye height as the previous shot, 85mm",
                        f"{q}'s head and shoulders with air around the hair, in perfectly crisp focus from first to last frame, whole head in frame, the camera keeps a constant distance, the same place softly blurred behind", f"{q} keeps the same pose and eyeline", p["fala"], q, depois=p["depois"]), "corte": k, "parte": "B"}]
                continue
        out.append(p)
    return out
def gerar(base, nome, estilo, EL, IMG, LUGAR, TAKES, genero):
    base = Path(base); rot = {f["id"]: f for f in json.loads((base/"roteiro.json").read_text(encoding="utf-8"))["falas"]}
    pal = json.loads((base/"audio/palavras.json").read_text(encoding="utf-8"))
    cv = base/"seedance/canvas.txt"; seqs, filme, usadas = [], [], set()
    for t in TAKES:
        tl, linhas, shots, pf = 0.0, [], [], []
        planos = expandir(t["planos"], pal)
        for i, p in enumerate(planos, 1):
            ini, ac, fi = tl, p["acao"], []
            if p["fala"]:
                todas = pal[p["fala"]]; k = p.get("corte"); ws = todas if not k else (todas[:k] if p["parte"] == "A" else todas[k:])
                meio = (todas[k]["ini"] - todas[k-1]["fim"]) / 2 if k else 0
                a = ini + (meio if k and p["parte"] == "B" else max(p["antes"], 0.1)); b = a + ws[-1]["fim"] - ws[0]["ini"]
                tl = b + (meio if k and p["parte"] == "A" else p["depois"])
                if not k or p["parte"] == "A": fi = [round(a - ws[0]["ini"], 2)]
                usadas.add(p["fala"]); tx = rot[p["fala"]]["texto"]
                emo = re.match(r"\[([^\]]*)\]", tx).group(1); txt = " ".join(w["t"] for w in ws) if k else re.sub(r"\[[^\]]*\]\s*", "", tx)
                linhas.append(f'From {a:.2f} to {b:.2f} s {p["quem"]} ({emo}) says: "{txt}".')
                ac += (f". {p['quem']} {"speaks the WHOLE line" if not p.get("corte") else "speaks the first part of the line" if p["parte"] == "A" else "goes on with the same line"} from {a:.2f} s to {b:.2f} s at the natural pace of {{AUD}}, face in frame, every word complete; "
                       f"{p['quem']}'s lips close at {b:.2f} s; everyone else listens with lips closed")
            else: tl = ini + p["dur"]
            if i == len(planos): tl = float(math.ceil(tl))
            shots.append(f"[{ini:.1f}-{tl:.1f}s] Shot {i}: {p['tipo']}. CAMERA: {p['cam']}. IN FRAME: {p['quadro']}. ACTION: {ac}.")
            pf.append(dict(n=i, ini=round(ini, 2), fim=round(tl, 2), fala=[p["fala"]] if fi else [], fala_ini=fi, som=p["som"]))
        dur = int(tl)
        if dur > 30 or dur < 4: raise SystemExit(f"{nome} {t['id']}: {dur} s fora de 4-30")
        aud = "Production Audio: {AUD} is the exact dry recording of this scene. " + (" ".join(linhas) + " Lip-sync each line strictly on its assigned speaker." if linhas
              else "Nobody speaks in this scene: every mouth stays closed.") + " " + SOM
        prompt = ["REFERENCE KEY: " + " ".join(f"{{EL:{e}}} = {EL[e][0]} ({EL[e][2]})." for e in t["els"]) + " " + " ".join(f"{{IMG:{i}}} = {IMG[i][1]}." for i in t["imgs"]),
                  aud, "SET MAP, fixed in every shot: " + t["mapa"], "LIGHT AND PLACE: " + LUGAR[t["lugar"]], VIVO,
                  f"{genero} scene in {len(shots)} shots with clean hard cuts:"] + shots + ([t["extra"]] if t["extra"] else []) + [FIM]
        seqs.append(dict(id=t["id"], cena=t["cena"], titulo=t["titulo"], duracao=dur, elementos=t["els"], imagens=t["imgs"], audio=f"../audio/guia/{t['id']}.wav", prompt=prompt))
        filme.append(dict(id=t["id"], no=t["id"], luz=t["lugar"], duracao=dur, extras=[], vo=[dict(fala=f, t=round(pf[n-1]["ini"]+d, 2)) for f, n, d in t["vo"]], planos=pf))
        usadas |= {f for f, _, _ in t["vo"]}
    falta = set(rot) - usadas
    if falta: print(f"  {nome}: FALAS SEM TAKE {sorted(falta)}")
    pl = dict(projeto=cv.read_text().strip() if cv.exists() else "", perfil=os.environ.get("DREAMINA_PROFILE", "principal"), proporcao="9:16", resolucoes={"seedance_2.5_draft": "480p"}, nome=nome,
              modelo_padrao="seedance_2.5_draft", falas_dir="../audio/falas", estilo_global=estilo,
              elementos={e: dict(nome=f"{v[0]} ({e})", imagem=f"imagens/{v[1]}.jpg", auxiliares=[], descricao=v[2][:200]) for e, v in EL.items()},
              imagens={i: f"imagens/{v[0]}.jpg" for i, v in IMG.items()}, videos={}, sequencias=seqs)
    (base/"seedance/takes.json").write_text(json.dumps(pl, ensure_ascii=False, indent=1), encoding="utf-8")
    (base/"ferramentas/filme_gerado.json").write_text(json.dumps(filme, ensure_ascii=False, indent=1), encoding="utf-8")
    print(nome, len(seqs), "takes", sum(s["duracao"] for s in seqs), "s ->", " ".join(f"{s['id']}:{s['duracao']}" for s in seqs))
