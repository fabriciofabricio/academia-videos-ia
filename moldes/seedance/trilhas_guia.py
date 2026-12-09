"""ia11: trilha-guia de cada take ({AUD} "is the exact soundtrack of this scene"): falas gravadas no tempo do filme.py +
efeitos do plano + ambiente do cenário, na duração do take (último plano + 1 s).
    python projetos/<nome>/ferramentas/trilhas_guia.py [t01,t02 ...] [--refazer-sfx]
Efeitos: ElevenLabs Sound Effects -> projetos/<nome>/audio/sfx/<nome>.mp3 (só gera os que faltam). Saída: projetos/<nome>/audio/guia/<take>.wav
Níveis (receitas/acabamento-cinema.md): fala -22 LUFS, efeito -30, ambiente -38.
"""
import json, math, subprocess, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import filme as F  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
SFX = BASE / "audio" / "sfx"
GUIA = BASE / "audio" / "guia"
CACHE = GUIA / "_norm"
NIVEL = {"fala": -22, "sfx": -30, "amb": -38}


def chave():
    return [l.split("=", 1)[1].strip() for l in open(RAIZ / ".env", encoding="utf-8")
            if l.startswith("ELEVENLABS_API_KEY=")][0]


def duracao(t):
    return math.ceil(t["planos"][-1]["fim"] + 1)


def gerar_sfx(refazer):
    SFX.mkdir(parents=True, exist_ok=True)
    k = None
    for n, (txt, d) in F.EFEITOS.items():
        dst = SFX / f"{n}.mp3"
        if dst.exists() and not refazer:
            continue
        k = k or chave()
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                     data=json.dumps({"text": txt, "duration_seconds": max(d, 0.5),
                                                      "prompt_influence": 0.5}).encode(),
                                     headers={"xi-api-key": k, "Content-Type": "application/json"})
        dst.write_bytes(urllib.request.urlopen(req, timeout=120).read())
        print("sfx ok", n, flush=True)


def norm(arq, alvo):
    CACHE.mkdir(parents=True, exist_ok=True)
    dst = CACHE / f"{arq.stem}_{abs(alvo)}.wav"
    if not dst.exists() or dst.stat().st_mtime < arq.stat().st_mtime:  # fala regravada: refaz a cópia (lição do ia10)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-af",
                        f"loudnorm=I={alvo}:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo", str(dst)], check=True)
    return dst


def mixar(eventos, dur, saida):
    ins = ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fil, rot = [], ["[0]"]
    for i, (arq, ini, fim, loop) in enumerate(eventos, 1):
        if loop:
            ins += ["-stream_loop", "-1"]
        ins += ["-i", str(arq)]
        corte = f"atrim=0:{fim - ini:.2f}," if fim else ""
        fade = f"afade=t=in:d=0.4,afade=t=out:st={max(fim - ini - 0.4, 0):.2f}:d=0.4," if loop else ""
        ms = int(round(max(ini, 0) * 1000))
        fil.append(f"[{i}]{corte}{fade}adelay={ms}|{ms}[e{i}]")
        rot.append(f"[e{i}]")
    fil.append(f"{''.join(rot)}amix=inputs={len(rot)}:duration=first:normalize=0,alimiter=limit=0.9[o]")
    saida.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[o]",
                    "-t", f"{dur:.2f}", str(saida)], check=True)


def eventos(t):
    dur = duracao(t)
    ev = [(norm(SFX / f"{t['amb']}.mp3", NIVEL["amb"]), 0.0, float(dur), True)]
    for p in t["planos"]:
        for fid, a in zip(p["fala"] or [], p.get("fala_ini") or []):
            ev.append((norm(BASE / "audio" / "falas" / f"{fid}.wav", NIVEL["fala"]), a, None, False))
        for nome, dt in p["som"]:
            ev.append((norm(SFX / f"{nome}.mp3", NIVEL["sfx"]), p["ini"] + dt, None, False))
    return ev, dur


def main():
    so = next((a.split(",") for a in sys.argv[1:] if not a.startswith("--")), None)
    gerar_sfx("--refazer-sfx" in sys.argv)
    for t in F.TAKES:
        if so and t["id"] not in so:
            continue
        ev, dur = eventos(t)
        mixar(ev, dur, GUIA / f"{t['id']}.wav")
        print(f"{t['id']}.wav {dur} s, {len(ev)} eventos", flush=True)


if __name__ == "__main__":
    main()
