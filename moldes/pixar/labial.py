"""Boca na voz: transcreve a fala do take e casa cada palavra ouvida com a palavra da trilha final -> "mapa" de cada plano no escolha.json
  python labial.py P0010a P0030b ...      (usa o Scribe do ElevenLabs)"""
import difflib, sys
import requests
from comum import B, FPS, chave, ff, gravar, ler, simples, take


def ouvir(f):
    c = f"render/ouvido/{f.stem}.json"
    if (B / c).exists() and (B / c).stat().st_mtime > f.stat().st_mtime: return ler(c)
    m = (B / c).with_suffix(".mp3"); m.parent.mkdir(parents=True, exist_ok=True); ff("-i", f, "-ac", "1", "-b:a", "128k", m)
    r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": chave()}, data={"model_id": "scribe_v2", "language_code": "por"}, files={"file": m.open("rb")}, timeout=120); r.raise_for_status()
    w = [[x["text"], x["start"], x["end"]] for x in r.json().get("words", []) if x["type"] == "word"]; gravar(c, w); return w


def main():
    if len(sys.argv) < 2: print(__doc__); return
    FA = {r["id"]: r for r in ler("seedance/filme.json")}; LIN = ler("audio/linhas.json")
    for t in sys.argv[1:]:
        r = FA[t[:-1]]; O = ouvir(take(t)); ES = ler("escolha.json", {})
        for p in r["planos"]:
            d = p["quadros"] / FPS; fs = [f for f in r["falas"] if f["a"] < p["t"] + d - .1 and f["b"] > p["t"] + .1]
            if not fs: continue
            ouv = [x for x in O if p["ini"] - .25 <= x[1] <= p["fim"] + .1]      # só o que é dito dentro deste plano
            alvo = [(w["t"], w["a"] - p["t"], w["b"] - p["t"]) for l in LIN for w in l["ws"] if any(f["a"] - .02 <= w["a"] <= f["b"] for f in fs) and p["t"] - .05 <= w["a"] < p["t"] + d - .05]
            sm = difflib.SequenceMatcher(None, [simples(x[0]) for x in alvo], [simples(x[0]) for x in ouv], autojunk=False); mp, fim = [], None
            for i, j, n in sm.get_matching_blocks():
                for q in range(n):
                    tt, tc = ouv[j + q][1], alvo[i + q][1]
                    if not mp or (tt > mp[-1][0] + .12 and tc > mp[-1][1] + .12): mp.append([round(tt, 3), round(tc, 3)])      # só começos de palavra: menos trancos
                    fim = (ouv[j + q][2], alvo[i + q][2])
            if not mp: print(t, "plano", p["n"], "nada reconhecido:", [(x[0], x[1]) for x in O]); continue
            if fim[0] > mp[-1][0] + .05 and fim[1] > mp[-1][1] + .05: mp.append([round(fim[0], 3), round(fim[1], 3)])
            while len(mp) > 2:      # tira a âncora que causa tranco (velocidades vizinhas muito diferentes)
                V = [(b[0] - c[0]) / (b[1] - c[1]) for c, b in zip(mp, mp[1:])]; R = [max(V[i], V[i + 1]) / max(.05, min(V[i], V[i + 1])) for i in range(len(V) - 1)]
                if max(R) <= 1.7: break
                mp.pop(R.index(max(R)) + 1)
            ES.setdefault(f"p{p['n']}", {}).update(src=t, mapa=mp); ok = sum(m.size for m in sm.get_matching_blocks())
            print(t, "plano", p["n"], f"palavras {ok}/{len(alvo)}" + ("" if ok == len(alvo) else "   <<< CONFERIR"), "velocidades", [round((b[0] - a[0]) / (b[1] - a[1]), 2) for a, b in zip(mp, mp[1:])])
        gravar("escolha.json", ES)


if __name__ == "__main__": main()
