"""Confere a fala de um take do Seedance contra a trilha-guia: transcreve os dois (ElevenLabs Scribe, tempo por palavra) e
aponta palavras repetidas/inventadas, palavras faltando e atraso de cada trecho. Não olha imagem.
    python seedance/conferir_take.py <plano.json> <id> [<modelo>]
Saída: uma linha OK/ATENÇÃO e o detalhe; grava <pasta do plano>/conferencia/<id>_<modelo>.json.
Lembrete: o Seedance REFAZ a voz a partir da trilha-guia (não copia); a montagem usa a voz original quando a boca bate.
"""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path
import requests

RAIZ = Path(__file__).resolve().parent.parent
plano_p = Path(sys.argv[1]).resolve()
sid = sys.argv[2]
mod = sys.argv[3] if len(sys.argv) > 3 else "seedance_2.5_draft"
plano = json.loads(plano_p.read_text(encoding="utf-8"))
seq = next(s for s in plano["sequencias"] if s["id"] == sid)
take = plano_p.parent / "takes" / f"{sid}_{mod}.mp4"
guia = (plano_p.parent / (seq.get("audio") or plano["videos"][seq["videos"][0]])).resolve()  # variante "vídeo preto": o som está no vídeo
CHAVE = next(l.split("=", 1)[1].strip().strip('"') for l in
             open(RAIZ / ".env", encoding="utf-8") if l.startswith("ELEVEN"))


def palavras(arq):
    tmp = Path(tempfile.mkdtemp()) / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-vn", "-ac", "1", "-ar", "16000", str(tmp)], check=True)
    r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": CHAVE},
                      data={"model_id": "scribe_v1", "language_code": "por", "timestamps_granularity": "word"},
                      files={"file": ("a.wav", tmp.open("rb"), "audio/wav")}, timeout=180)
    ws = [w for w in r.json().get("words", []) if w.get("type") == "word"]
    return [(re.sub(r"[^\wà-ú]", "", w["text"].lower()), w["start"]) for w in ws if re.sub(r"[^\wà-ú]", "", w["text"])]


g, t = palavras(guia), palavras(take)
sm = difflib.SequenceMatcher(a=[w for w, _ in g], b=[w for w, _ in t], autojunk=False)
extras, faltam, atrasos = [], [], []
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == "equal":
        atrasos += [(g[a0 + k][0], round(t[b0 + k][1] - g[a0 + k][1], 2)) for k in range(a1 - a0)]
    if op in ("insert", "replace"):
        extras.append(" ".join(w for w, _ in t[b0:b1]) + f" @{t[b0][1]:.1f}s")
    if op in ("delete", "replace"):
        faltam.append(" ".join(w for w, _ in g[a0:a1]) + f" @{g[a0][1]:.1f}s")
pior = max((abs(d) for _, d in atrasos), default=0)
ok = not extras and not faltam and pior <= 0.5
print(f"{sid} [{mod}]: {'OK' if ok else 'ATENÇÃO'} | palavras guia {len(g)}, take {len(t)} | maior desvio {pior:.2f} s")
if extras:
    print("  a mais (repetida/inventada):", "; ".join(extras))
if faltam:
    print("  faltando:", "; ".join(faltam))
grandes = [f"{w} {d:+.2f}s" for w, d in atrasos if abs(d) > 0.5]
if grandes:
    print("  desvio > 0,5 s:", ", ".join(grandes[:12]))
out = plano_p.parent / "conferencia"
out.mkdir(exist_ok=True)
(out / f"{sid}_{mod}.json").write_text(json.dumps({"ok": ok, "extras": extras, "faltam": faltam, "atrasos": atrasos,
                                                    "guia": g, "take": t}, ensure_ascii=False, indent=1), encoding="utf-8")
