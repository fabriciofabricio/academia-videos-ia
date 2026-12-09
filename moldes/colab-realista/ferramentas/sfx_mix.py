"""Mixa efeitos sonoros em CAMADAS por baixo da voz de um clipe, com volume por loudness (LUFS), distância e abaixamento
sob a fala. Receita aprovada em 30/11/2026 (novela cr01, S2: porta abrindo + convidados), depois de o usuário reclamar de
efeitos "muito altos" e da falta do murmúrio das pessoas. Ver receitas/acabamento-cinema.md §5.

    python ferramentas/sfx_mix.py camadas.json

camadas.json:
{
 "video": "final/S2_sem_sfx.mp4",            # clipe com a voz (o áudio dele fica como está)
 "saida": "final/S2.mp4",
 "camadas": [
  {"arq": "audio/sfx/ambiente.mp3", "ini": 0,   "lufs": -36, "fade_in": 0.4},           # cama do lugar, o clipe todo
  {"arq": "audio/sfx/porta.mp3",    "ini": 0.3, "lufs": -31, "longe": true},            # longe = abafado + eco de lugar aberto
  {"arq": "audio/sfx/murmurio.mp3", "ini": 0.7, "lufs": -29, "fade_in": 1.0,
   "abaixar": [2.3, 0.3]},                                                               # a partir de 2,3 s desce até 30% (fala entra)
  {"arq": "audio/sfx/passos.mp3",   "ini": 1.6, "lufs": -42, "longe": true, "fade_out": [1.2, 0.4]}
 ]
}
Caminhos relativos à pasta do camadas.json. "fade_out": [início dentro do efeito, duração]. "dur": corta o efeito.
Níveis de referência (aprovados): ambiente -36, porta longe -31, murmúrio de plateia -29, suspiro perto -33, passos longe -42;
a voz do diálogo fica em ~-22 LUFS. O trecho só de efeitos deve medir ~-29 LUFS (o script mostra no fim).
"""
import json, subprocess, sys
from pathlib import Path


def dur(a):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(a)],
                                capture_output=True, text=True).stdout)


def main():
    cfg_p = Path(sys.argv[1]).resolve()
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
    B = cfg_p.parent
    video, saida = B / cfg["video"], B / cfg["saida"]
    D = dur(video)
    N = "aresample=48000,aformat=channel_layouts=stereo"
    ins, fil, nomes = ["-i", str(video)], [f"[0:a]{N}[voz]"], ["[voz]"]
    for n, c in enumerate(cfg["camadas"], 1):
        ins += ["-i", str(B / c["arq"])]
        f = [N, f"loudnorm=I={c.get('lufs', -32)}:TP=-9", "aresample=48000"]
        if c.get("dur"):
            f.append(f"atrim=0:{c['dur']}")
        if c.get("longe"):
            f += ["lowpass=f=4000", "aecho=0.8:0.5:60:0.25"]
        if c.get("fade_in"):
            f.append(f"afade=t=in:d={c['fade_in']}")
        if c.get("fade_out"):
            f.append(f"afade=t=out:st={c['fade_out'][0]}:d={c['fade_out'][1]}")
        f.append(f"adelay={int(c.get('ini', 0) * 1000)}:all=1")
        if c.get("abaixar"):
            t0, mn = c["abaixar"]
            f.append(f"volume='if(lt(t,{t0}),1,max({mn},1-(t-{t0})*1.4))':eval=frame")
        fil.append(f"[{n}:a]" + ",".join(f) + f"[c{n}]")
        nomes.append(f"[c{n}]")
    fil.append("".join(nomes) + f"amix=inputs={len(nomes)}:normalize=0:duration=first,alimiter=limit=0.9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fil), "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(saida)], check=True)
    fala = cfg.get("fala_a_partir_de")
    trechos = [(0, fala), (fala, D)] if fala else [(0, D)]
    for x, y in trechos:
        r = subprocess.run(["ffmpeg", "-i", str(saida), "-af", f"atrim={x}:{y},ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        lin = [l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:"))]
        print(f"  {x:.1f}-{y:.1f} s: {' '.join(lin[-2:])}")
    print(saida)


if __name__ == "__main__":
    main()
