"""Junta o vídeo 3D renderizado com o som e a legenda: o MP4 de entrega.

  python animacao-3d/ferramentas/montar.py NOME [--sem-legenda] [--rascunho]

Entra (tudo em projetos/NOME/; só o vídeo é obrigatório):
  entregas/video_mudo.mp4          o render (python animacao-3d/ferramentas/render.py NOME); --rascunho usa video_rascunho.mp4
  audio/voz.wav + tempos.json      a narração ou as falas (python elevenlabs/eleven.py falas NOME  e  colar NOME)
  audio/sons.json                  efeitos no tempo: [{"arquivo": "sfx/porta.mp3", "t": 3.6, "db": -4}]
                                   (os tempos vêm dos T_* do story.ts; efeitos com: python elevenlabs/eleven.py efeito ...)
  audio/trilha/*.mp3               a primeira trilha da pasta: fica baixa e abaixa mais quando alguém fala
Sai: entregas/NOME_vN.mp4 (-14 LUFS; legenda palavra a palavra quando há tempos.json)
"""
import json, subprocess, sys
from pathlib import Path
from comum import PROJETOS, RAIZ

FONTE = "Montserrat Black"


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def ass_tempo(s):
    h, s = divmod(max(0.0, s), 3600); m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def legenda(tempos, saida):
    """Blocos de até 3 palavras; a palavra falada acende em amarelo. Fica no terço de baixo (longe dos rostos)."""
    ev = []
    for f in tempos["falas"]:
        ws = f["palavras"]
        for i in range(0, len(ws), 3):
            bloco = ws[i:i + 3]
            for j, w in enumerate(bloco):
                fim = bloco[j + 1]["ini"] if j + 1 < len(bloco) else w["fim"] + 0.12
                txt = " ".join(("{\\c&H00E1FF&}" + x["t"].upper() + "{\\c&HFFFFFF&}") if k == j else x["t"].upper()
                               for k, x in enumerate(bloco))
                ev.append(f"Dialogue: 0,{ass_tempo(w['ini'])},{ass_tempo(fim)},L,,0,0,0,,{txt}")
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
           "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: L,{FONTE},74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,80,80,520,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    saida.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    nome = [x for x in a if not x.startswith("--")][0]
    P = PROJETOS / nome
    video = P / "entregas" / ("video_rascunho.mp4" if "--rascunho" in a else "video_mudo.mp4")
    if not video.exists():
        raise SystemExit(f"falta {video}: rode  python animacao-3d/ferramentas/render.py {nome}")
    D = dur(video)
    ent, filtros, mix = ["-i", str(video)], [], []
    voz = P / "audio" / "voz.wav"
    if voz.exists():
        ent += ["-i", str(voz)]
        filtros.append(f"[{len(ent) // 2 - 1}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{D:.3f},asplit=2[voz][chave]")
        mix.append("[voz]")
    sons = P / "audio" / "sons.json"
    for k, s in enumerate(json.loads(sons.read_text(encoding="utf-8")) if sons.exists() else []):
        arq = P / "audio" / s["arquivo"]
        if not arq.exists():
            raise SystemExit(f"audio/sons.json cita {s['arquivo']}, que não existe em audio/")
        ent += ["-i", str(arq)]
        ms = int(round(float(s["t"]) * 1000))
        filtros.append(f"[{len(ent) // 2 - 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={float(s.get('db', 0))}dB,"
                       f"adelay={ms}|{ms}[s{k}]")
        mix.append(f"[s{k}]")
    trilhas = sorted((P / "audio" / "trilha").glob("*.mp3")) if (P / "audio" / "trilha").exists() else []
    if trilhas:
        ent += ["-stream_loop", "-1", "-i", str(trilhas[0])]
        n = sum(1 for x in ent if x == "-i") - 1
        filtros.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D:.3f},volume=-16dB,"
                       f"afade=t=out:st={max(0, D - 1.5):.3f}:d=1.5[tr0]")
        if voz.exists():
            filtros.append("[tr0][chave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[tr]")
            mix.append("[tr]")
        else:
            mix.append("[tr0]")
    elif voz.exists():
        filtros.append("[chave]anullsink")
    args = ["ffmpeg", "-v", "error", "-y", *ent]
    if mix:
        filtros.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{D:.3f},"
                       "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    tempos = P / "tempos.json"
    vf = []
    if tempos.exists() and "--sem-legenda" not in a:
        legenda(json.loads(tempos.read_text(encoding="utf-8")), P / "entregas" / "legenda.ass")
        fontes = Path("..") / ".." / "fontes"   # o ffmpeg roda dentro de projetos/NOME/
        vf = ["-vf", f"subtitles=entregas/legenda.ass:fontsdir={fontes.as_posix()}"]
    v = 1
    while (P / "entregas" / f"{nome}_v{v}.mp4").exists():
        v += 1
    saida = P / "entregas" / f"{nome}_v{v}.mp4"
    args = [x if not x.startswith(str(P)) else str(Path(x).relative_to(P)) for x in args]
    if filtros:
        args += ["-filter_complex", ";".join(filtros), "-map", "0:v:0"] + (["-map", "[a]"] if mix else [])
    args += vf + ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                  "-movflags", "+faststart", f"entregas/{saida.name}"]
    subprocess.run(args, cwd=P, check=True)
    print(f"pronto: {saida.relative_to(RAIZ)}  ({D:.1f} s; voz {'sim' if voz.exists() else 'não'}, "
          f"efeitos {len(mix) - voz.exists() - bool(trilhas)}, trilha {'sim' if trilhas else 'não'}, "
          f"legenda {'sim' if vf else 'não'})")


if __name__ == "__main__":
    main()
