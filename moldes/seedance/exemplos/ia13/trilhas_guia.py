"""ia13: trilha-guia de cada take ({AUD}): falas gravadas nos tempos do takes_ia13.py (filme_gerado.json) + efeitos do plano,
na duração do take. Sem cama de ambiente (lição do ia12: o chiado do ambiente vira chiado no take inteiro).
    python ia13/ferramentas/trilhas_guia.py [h01,h02 ...] [--refazer-sfx]
Efeitos: ElevenLabs Sound Effects -> ia13/audio/sfx/<nome>.mp3 (só os que faltam). Saída: ia13/audio/guia/<take>.wav
Níveis (receitas/acabamento-cinema.md): fala -22 LUFS, efeito -30.
"""
import json, subprocess, sys, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
SFX = BASE / "audio" / "sfx"
GUIA = BASE / "audio" / "guia"
CACHE = GUIA / "_norm"
NIVEL = {"fala": -22, "sfx": -30}
SECO = "close-up dry studio recording, clean, no music, no background noise"
EFEITOS = {  # nome: (texto, duração)
    "faisca_vela": (f"a sparkler candle crackling and fizzing in a cocktail glass, {SECO}", 2.0),
    "vidro_quebra": (f"a tall cocktail glass dropped on a wooden deck shattering, liquid splash, {SECO}", 1.6),
    "risadas_amigas": (f"three young women bursting into mocking laughter together, close, {SECO}", 2.4),
    "passos_molhado": (f"quick light footsteps of flat sandals walking away on a wet wooden deck, {SECO}", 2.4),
    "colher_panela": (f"a metal spoon scraping chocolate in a small steel saucepan, {SECO}", 1.0),
    "toque_tela": (f"a single soft tap of a finger on a smartphone glass screen, {SECO}", 0.5),
    "porta_abre": (f"a modern office door handle clicks and the door swings open, {SECO}", 1.0),
    "passos_piso": (f"light footsteps of sneakers on a glossy clinic floor, {SECO}", 2.2),
    "cadeira_cafe": (f"a light rattan cafe chair pulled back on a tiled floor, {SECO}", 0.8),
    "xicara_mesa": (f"a porcelain cup and saucer set down on a marble table, {SECO}", 0.6),
    "xicaras_brinde": (f"two porcelain coffee cups clinking together in a toast, {SECO}", 0.6),
    "obturador": (f"a soft smartphone camera shutter click, {SECO}", 0.4),
    "envio_whoosh": (f"a short soft smartphone message sent whoosh, {SECO}", 0.6),
    "secador_desliga": (f"a hair dryer blowing then switched off, motor winding down, {SECO}", 1.0),
    "capa_tira": (f"a nylon salon cape unsnapped at the neck and pulled off with a swish, {SECO}", 1.0),
    "mensagem_chega": (f"a single short smartphone text message notification chime and one buzz on a marble counter, {SECO}", 0.8),
    "celular_vira": (f"a smartphone turned face down on a marble counter, soft tap, {SECO}", 0.4),
    "livro_desliza": (f"a hardcover book slid out from a tight wooden bookshelf, {SECO}", 0.8),
    "elevador_ding": (f"a soft elegant elevator arrival ding and doors sliding open, {SECO}", 1.4),
    "saltos_deck": (f"two people walking in heels and dress shoes on a wooden deck, steady pace, {SECO}", 2.6),
    "flash_foto": (f"a DSLR camera shutter with a flash recharge whine, {SECO}", 0.7),
    "tacas_brinde": (f"two champagne coupes clinking in a toast, {SECO}", 0.6),
    "passos_rua": (f"a couple's relaxed footsteps on a stone sidewalk, {SECO}", 3.5),
}


def chave():
    return [l.split("=", 1)[1].strip() for l in open(RAIZ / ".env", encoding="utf-8")
            if l.startswith("ELEVENLABS_API_KEY=")][0]


def gerar_sfx(refazer):
    SFX.mkdir(parents=True, exist_ok=True)
    k = None
    for n, (txt, d) in EFEITOS.items():
        dst = SFX / f"{n}.mp3"
        if dst.exists() and not refazer:
            continue
        k = k or chave()
        req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                     data=json.dumps({"text": txt, "duration_seconds": max(d, 0.5),
                                                      "prompt_influence": 0.6}).encode(),
                                     headers={"xi-api-key": k, "Content-Type": "application/json"})
        dst.write_bytes(urllib.request.urlopen(req, timeout=120).read())
        print("sfx ok", n, flush=True)


def norm(arq, alvo):
    CACHE.mkdir(parents=True, exist_ok=True)
    dst = CACHE / f"{arq.stem}_{abs(alvo)}.wav"
    if not dst.exists() or dst.stat().st_mtime < arq.stat().st_mtime:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-af",
                        f"loudnorm=I={alvo}:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=stereo", str(dst)], check=True)
    return dst


def mixar(eventos, dur, saida):
    ins = ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fil, rot = [], ["[0]"]
    for i, (arq, ini) in enumerate(eventos, 1):
        ins += ["-i", str(arq)]
        ms = int(round(max(ini, 0) * 1000))
        corte = f"atrim=start={-ini:.3f}," if ini < 0 else ""
        fil.append(f"[{i}]{corte}adelay={ms}|{ms}[e{i}]")
        rot.append(f"[e{i}]")
    fil.append(f"{''.join(rot)}amix=inputs={len(rot)}:duration=first:normalize=0,alimiter=limit=0.9[o]")
    saida.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "[o]",
                    "-t", f"{dur:.2f}", str(saida)], check=True)


def main():
    so = next((a.split(",") for a in sys.argv[1:] if not a.startswith("--")), None)
    gerar_sfx("--refazer-sfx" in sys.argv)
    filme = json.loads((BASE / "ferramentas" / "filme_gerado.json").read_text(encoding="utf-8"))
    for t in filme:
        if so and t["id"] not in so:
            continue
        ev = []
        for p in t["planos"]:
            for fid, a in zip(p["fala"], p["fala_ini"]):
                ev.append((norm(BASE / "audio" / "falas" / f"{fid}.wav", NIVEL["fala"]), a))
            for nome, dt in p["som"]:
                ev.append((norm(SFX / f"{nome}.mp3", NIVEL["sfx"]), p["ini"] + dt))
        mixar(ev, float(t["duracao"]), GUIA / f"{t['id']}.wav")
        print(f"{t['id']}.wav {t['duracao']} s, {len(ev)} eventos", flush=True)


if __name__ == "__main__":
    main()
