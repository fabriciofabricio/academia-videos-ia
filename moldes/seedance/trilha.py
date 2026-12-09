"""ia11: trilha em 3 temas (um por ato) no ElevenLabs Music, no clima de animação da Pixar (Up): leve, cômica, carinhosa.
    python projetos/<nome>/ferramentas/trilha.py [--refazer] [nome ...]
Saída: projetos/<nome>/audio/trilha/<tema>.mp3. A montagem (montar.py) põe cada tema baixo, sob a fala (sidechain).
"""
import json, sys, urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
K = [l.split("=", 1)[1].strip().strip('"') for l in open(Path(__file__).resolve().parents[3] / ".env", encoding="utf-8")
     if l.startswith("ELEVENLABS_API_KEY=")][0]
EVITAR = ["vocals", "singing", "lyrics", "choir", "EDM", "drops", "horror", "epic trailer", "heavy drums", "rock"]
UP = "whimsical orchestral animated feature film score in the spirit of a Pixar movie"
TEMAS = {   # nome: (estilos globais, segundos, estilos locais)
    "a1_fedor": ([UP, "playful pizzicato strings, bassoon and clarinet, light tuba, a bouncy waltz-like comic rhythm",
                  "awkward, embarrassed, sneaky comedy", "110 bpm"], 75,
                 ["light and quiet", "comic", "steady under dialogue", "a little sadder near the end"]),
    "a2_casa": ([UP, "gentle felt piano and soft warm strings with a light celesta", "lonely evening that turns into hope "
                 "when a brother helps", "80 bpm"], 60, ["quiet", "tender", "slowly warmer and more hopeful", "no big build"]),
    "a3_romance": ([UP, "sweet romantic waltz with piano, warm strings and a light accordion", "fresh confidence, a happy "
                    "romantic ending", "96 bpm"], 70, ["warm", "joyful but gentle", "steady under dialogue", "ends resolved"]),
}


def post(corpo, dst):
    if dst.exists() and "--refazer" not in sys.argv:
        return
    r = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", method="POST",
                               data=json.dumps(corpo).encode(), headers={"xi-api-key": K, "Content-Type": "application/json"})
    dst.write_bytes(urllib.request.urlopen(r, timeout=600).read())
    print("ok", dst.name, f"{dst.stat().st_size / 1e3:.0f} kB", flush=True)


so = [a for a in sys.argv[1:] if not a.startswith("--")]
(BASE / "audio" / "trilha").mkdir(parents=True, exist_ok=True)
for n, (est, s, loc) in TEMAS.items():
    if not so or n in so:
        post({"model_id": "music_v1", "composition_plan": {
            "positive_global_styles": est, "negative_global_styles": EVITAR,
            "sections": [{"section_name": "Tema", "duration_ms": s * 1000, "lines": [], "positive_local_styles": loc,
                          "negative_local_styles": ["silence", "abrupt ending"]}]}}, BASE / "audio" / "trilha" / f"{n}.mp3")
