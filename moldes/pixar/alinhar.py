"""Áudio final + letra -> tempo de cada palavra (audio/linhas.json) e a voz-guia de cada fala (audio/guia/sNN.wav).
  python alinhar.py            separa a voz (Demucs, se CANTADO), alinha com audio/letra.txt e mostra em que segundo cai cada linha
  python alinhar.py guias      recorta as janelas FALAS do filme.py em audio/guia/
audio/letra.txt: uma linha por verso ou fala, na ordem do áudio, escrita como foi dita; as falas ditas em cena vão entre "aspas"."""
import subprocess, sys
from comum import B, chave, ff, gravar, ler, re
import filme as F


def letra():
    f = B / "audio/letra.txt"
    if not f.exists(): raise SystemExit(f"falta {f}: escreva a letra (ou as falas), uma linha por verso")
    return [l.strip() for l in f.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.strip().startswith("[")]


def voz():
    v = B / "audio/voz.wav"
    if v.exists(): return v
    if not F.CANTADO: ff("-i", B / F.AUDIO, "-ar", "44100", "-ac", "2", v); return v
    w = B / "audio/_mix.wav"; ff("-i", B / F.AUDIO, "-ar", "44100", "-ac", "2", w)
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(B / "audio/demucs"), str(w)], check=True)
    (B / "audio/demucs/htdemucs/_mix/vocals.wav").replace(v); w.unlink(); return v


def alinhar():
    import requests
    m = B / "audio/_voz.mp3"; ff("-i", voz(), "-ac", "1", "-b:a", "128k", m)
    r = requests.post("https://api.elevenlabs.io/v1/forced-alignment", headers={"xi-api-key": chave()}, data={"text": "\n".join(letra())},
                      files={"file": ("voz.mp3", m.read_bytes(), "audio/mpeg")}, timeout=300)
    r.raise_for_status(); m.unlink(); ws = [w for w in r.json()["words"] if re.search(r"\w", w["text"])]; L, k = [], 0
    for l in letra():
        n = len([x for x in l.split() if re.search(r"\w", x)]); p = ws[k:k + n]; k += n
        L.append(dict(txt=l, a=p[0]["start"], b=p[-1]["end"], ws=[dict(t=x["text"].strip(), a=x["start"], b=x["end"], perda=round(x.get("loss", 0), 2)) for x in p]))
    assert k == len(ws), f"{k} palavras na letra, {len(ws)} no alinhamento"
    gravar("audio/linhas.json", L)
    for i, l in enumerate(L, 1):
        d = l["b"] - l["a"]; ruim = d < .35 or d > 6 or sum(w["perda"] for w in l["ws"]) / len(l["ws"]) > 2.5
        print(f"{i:3d}  {l['a']:7.2f}-{l['b']:7.2f}  {l['txt']}" + ("   <<< CONFERIR no ouvido" if ruim else ""))


def guias():
    (B / "audio/guia").mkdir(parents=True, exist_ok=True)
    for s, (a, b) in F.FALAS.items():
        d = b - a; ff("-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", voz(), "-af", f"loudnorm=I=-18:TP=-2,aresample=44100,afade=t=out:st={max(0, d - .05):.3f}:d=0.05", B / f"audio/guia/{s}.wav")
        f = fala(s); print(s, f"{f['a']:.2f}-{f['b']:.2f}", f["txt"])


def fala(s):
    """texto e tempo real da fala s: as palavras entre aspas dentro da janela (sem aspas na janela, todas as palavras dela)"""
    a, b = F.FALAS[s]; W, tudo, dentro = [], [], False
    for l in ler("audio/linhas.json"):
        ps = [p for p in l["txt"].split() if re.search(r"\w", p)]
        for w, p in zip(l["ws"], ps):
            if p[0] in '"“': dentro = True
            if a - .12 <= w["a"] < b: tudo.append((w, p)); dentro and W.append((w, p))
            if p.rstrip(".,!?")[-1] in '"”' or p[-1] in '"”': dentro = False
    W = W or tudo
    if not W: raise SystemExit(f"fala {s}: nenhuma palavra entre {a} e {b} s; confira FALAS no filme.py")
    return dict(s=s, a=W[0][0]["a"], b=W[-1][0]["b"], txt=re.sub('["“”]', "", " ".join(p for _, p in W)), t0=a)


if __name__ == "__main__": guias() if sys.argv[1:] == ["guias"] else alinhar()
