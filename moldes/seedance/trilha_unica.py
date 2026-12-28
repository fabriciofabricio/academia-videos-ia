"""Trilha ÚNICA e contínua do filme (ElevenLabs Music): uma composição só, com uma seção por ato, cada seção do tamanho exato do ato.
Por quê: cada take do Seedance pode trazer música inventada, e ela recomeça a cada corte. Aqui a música muda de clima no corte certo sem recomeçar.
    python projetos/<nome>/ferramentas/trilha_unica.py NOME HOOK=18.4 VIRADA=62 CTA=31.5       (ato=segundos, na ordem do filme; GASTA crédito)
Sai audio/trilha/trilha_NOME_<código>.mp3 (só gera de novo se as durações ou os estilos mudarem). Antes, tire a música dos takes (Demucs, voz + fundo a -10 dB);
depois junte com o mixar.py. TROQUE os blocos GLOBAL e SECOES pelo clima do seu filme.
"""
import hashlib, json, sys, urllib.error, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from kit.config import exigir  # noqa: E402
MUS = BASE / "audio" / "trilha"

GLOBAL = ["warm cinematic score of a grown-up Brazilian romantic comedy-drama film about a woman of sixty",
          "nylon-string acoustic guitar with a gentle bossa nova touch, felt piano, warm strings, soft brushed drums, round upright bass",
          "one recurring melodic theme in the same key from beginning to end, seamless transitions between sections",
          "continuous music that never stops: no pauses, gaps or silent breaks between sections",
          "instrumental, mixed to sit under dialogue"]
EVITAR = ["vocals", "singing", "lyrics", "choir", "humming", "EDM", "heavy drums", "drops", "horror", "epic trailer", "rock", "rap"]
SECOES = {   # chave: estilos locais
    "HOOK": ["intimate and wistful", "solo felt piano and soft guitar", "a quiet loneliness inside a long marriage", "very quiet"],
    "DOMINGO": ["ironic and a little hurt", "light pizzicato strings, guitar and soft piano", "playful on the surface, sad underneath",
                "quiet"],
    "SALAO": ["warm, funny and hopeful", "bossa nova guitar and brushed drums", "a friendship that sparks curiosity", "quiet"],
    "VIRADA": ["moving and tender", "piano and warm strings", "a woman discovering herself again", "slowly building hope"],
    "SEMANAS": ["upbeat transformation montage", "bossa nova groove, plucked guitar, light percussion and strings",
                "growing confidence", "ends warm and romantic"],
    "BODAS": ["romantic, elegant and triumphant", "full warm strings, piano and guitar", "a husband falling in love again",
              "quiet under dialogue"],
    "CTA": ["intimate and sincere", "soft piano and guitar with warm pads", "hopeful resolution under narration", "ends fully resolved"],
}


def plano(secoes):
    """O Music aceita no máximo 120 s por seção: ato mais longo vira partes iguais com o mesmo estilo."""
    import math
    partes = []
    for k, seg in secoes:
        n = max(1, math.ceil(seg / 115))
        partes += [(k, seg / n)] * n
    return {"positive_global_styles": GLOBAL, "negative_global_styles": EVITAR,
            "sections": [{"section_name": f"{i + 1:02d} {k}", "duration_ms": int(round(s * 1000)), "lines": [],
                          "positive_local_styles": SECOES[k], "negative_local_styles": ["silence", "abrupt ending", "vocals"]}
                         for i, (k, s) in enumerate(partes)]}


def gerar(secoes, nome):
    MUS.mkdir(parents=True, exist_ok=True)
    p = plano(secoes)
    h = hashlib.sha1(json.dumps(p, sort_keys=True).encode()).hexdigest()[:10]
    dst = MUS / f"trilha_{nome}_{h}.mp3"
    if dst.exists():
        return dst
    r = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", method="POST",
                               data=json.dumps({"model_id": "music_v1", "composition_plan": p}).encode(),
                               headers={"xi-api-key": exigir("ELEVENLABS_API_KEY"), "Content-Type": "application/json"})
    try:
        dst.write_bytes(urllib.request.urlopen(r, timeout=900).read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs Music {e.code}: {e.read()[:400]!r}")
    print(f"trilha {dst.name}: {sum(s for _, s in secoes):.1f} s, {len(secoes)} seções", flush=True)
    tapar_buracos(dst)
    return dst


def tapar_buracos(arq, cruz=2.0):
    """O Music às vezes deixa ~3 s de silêncio numa troca de seção que soa como a música
    parar e recomeçar: corta o buraco e cruza as pontas em `cruz` s (o que vem depois adianta uns segundos)."""
    import re, subprocess
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "silencedetect=n=-45dB:d=1.2", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    fim = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                           str(arq)], text=True))
    buracos = [(a, b) for a, b in zip(ini, fim) if a > 5 and b < total - 5]
    if not buracos:
        return
    cortes, t = [], 0.0
    for a, b in buracos:
        cortes.append((t, a)); t = b
    cortes.append((t, total))
    fil = "".join(f"[0]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(cortes))
    ult = "[p0]"
    for i in range(1, len(cortes)):
        fil += f"{ult}[p{i}]acrossfade=d={cruz}:c1=tri:c2=tri[x{i}];"
        ult = f"[x{i}]"
    tmp = arq.with_name(arq.stem + "_tmp.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-filter_complex", fil.rstrip(";"), "-map", ult,
                    "-b:a", "192k", str(tmp)], check=True)
    arq.with_name(arq.stem + "_bruto.mp3").write_bytes(arq.read_bytes())
    tmp.replace(arq)
    print(f"  {arq.name}: buraco(s) de silêncio cruzados {[(round(a, 1), round(b, 1)) for a, b in buracos]}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or any("=" not in a for a in sys.argv[2:]): raise SystemExit(__doc__)
    atos = [(a.split("=")[0], float(a.split("=")[1])) for a in sys.argv[2:]]
    fora = [k for k, _ in atos if k not in SECOES]
    if fora: raise SystemExit(f"sem estilo em SECOES: {fora} (existem: {', '.join(SECOES)})")
    print(gerar(atos, sys.argv[1]))
