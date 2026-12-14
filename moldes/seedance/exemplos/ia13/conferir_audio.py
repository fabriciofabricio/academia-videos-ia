"""Confere a fala de um take: transcreve o áudio do vídeo (ElevenLabs Scribe) e compara com as falas do roteiro
(palavras faltando/trocadas e o atraso do começo de cada fala em relação à guia).
    python ia13/ferramentas/conferir_audio.py h01 [arquivo.mp4]
"""
import difflib, json, re, subprocess, sys, unicodedata
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
FILME = {t["id"]: t for t in json.loads((BASE / "ferramentas" / "filme_gerado.json").read_text(encoding="utf-8"))}
PAL = json.loads((BASE / "audio" / "palavras.json").read_text(encoding="utf-8"))
K = [l.split("=", 1)[1].strip() for l in open(RAIZ / ".env", encoding="utf-8")
     if l.startswith("ELEVENLABS_API_KEY=")][0]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def transcrever(arq):
    cache = BASE / "render" / "stt" / f"{arq.stem}.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    if cache.exists() and cache.stat().st_mtime > arq.stat().st_mtime:
        return json.loads(cache.read_text(encoding="utf-8"))
    mp3 = cache.with_suffix(".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-ac", "1", "-ar", "16000", "-b:a", "64k", str(mp3)], check=True)
    r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": K},
                      data={"model_id": "scribe_v1", "language_code": "por", "timestamps_granularity": "word",
                            "tag_audio_events": "true"},
                      files={"file": (mp3.name, mp3.open("rb"), "audio/mpeg")}, timeout=600)
    r.raise_for_status()
    cache.write_text(json.dumps(r.json(), ensure_ascii=False), encoding="utf-8")
    return r.json()


def main():
    tid = sys.argv[1]
    t = FILME[tid]
    arq = Path(sys.argv[2]) if len(sys.argv) > 2 else sorted((BASE / "seedance" / "takes").glob(f"{t['no']}_seedance_2.5*.mp4"),
                                                              key=lambda p: p.stat().st_mtime)[-1]
    ws = [w for w in transcrever(arq)["words"] if w.get("type") == "word"]
    ouv = [(norm(w["text"]), w["start"]) for w in ws if norm(w["text"])]
    eventos = [w for w in transcrever(arq)["words"] if w.get("type") == "audio_event"]
    esp = []
    for p in t["planos"]:
        for fid, pos in zip(p["fala"], p["fala_ini"]):
            for w in PAL[fid]:
                esp.append((norm(w["t"]), pos + w["ini"], fid))
    sm = difflib.SequenceMatcher(a=[e[0] for e in esp], b=[o[0] for o in ouv], autojunk=False)
    print(f"{arq.name}: {len(ouv)} palavras ouvidas, {len(esp)} esperadas, semelhança {sm.ratio():.2f}")
    atraso = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            fid = esp[a + k][2]
            atraso.setdefault(fid, []).append(ouv[b + k][1] - esp[a + k][1])
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op != "equal":
            print(f"  {op}: esperado '{' '.join(e[0] for e in esp[a0:a1])}' / ouvido '{' '.join(o[0] for o in ouv[b0:b1])}'"
                  f" ~{(ouv[b0][1] if b0 < len(ouv) else 0):.1f}s")
    for fid in dict.fromkeys(e[2] for e in esp):
        d = atraso.get(fid)
        print(f"  {fid}: " + (f"desvio médio {sum(d) / len(d):+.2f} s ({len(d)}/{len(PAL[fid])} palavras)" if d else "NÃO OUVIDA"))
    if eventos:
        print("  eventos:", ", ".join(f"{e['text']}@{e['start']:.1f}" for e in eventos))


if __name__ == "__main__":
    main()
