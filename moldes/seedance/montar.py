"""MOLDE (exemplo preenchido = ia11 Frescor da Mata): monta o filme final a partir dos takes do Seedance
(projetos/<nome>/seedance/takes/*_seedance_2.5_draft.mp4). Troque TAKE, CORTES, EXTRAS, HOLD, FIM, ATO, ECO e a cartela.
    python projetos/<nome>/ferramentas/montar.py [--parcial]   -> projetos/<nome>/entregas/<nome>_v1.mp4
Receita (receitas/seedance-cli-e-contas.md §4.9):
- imagem: corta o take (FIM), tira ruído leve e amplia para 1080x1920 a 30 fps;
- voz: o Seedance REFAZ a voz da trilha-guia. Por fala, se as palavras do take têm o mesmo atraso (variação <= 0,35 s), entra
  o ARQUIVO DO ELEVENLABS deslocado por esse atraso (qualidade total, boca batendo); senão fica a voz do próprio take
  (isolada pelo Demucs) só naquela janela;
- fundo: o take sem voz (Demucs) + ambiente do lugar; acústica do lugar na voz (banheiro e elevador com eco curto);
- música: 3 temas (trilha.py), baixos, abaixando sob a fala (sidechain);
- cartela final sobre o produto; legenda TikTok (até 3 palavras, a falada em amarelo); -14 LUFS.
"""
import difflib, json, re, subprocess, sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import filme as F  # noqa: E402  (falas e tempos da trilha-guia)

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
SEED = BASE / "seedance"
R = BASE / "render_up"
SEG = R / "seg"
W, H, FPS = 1080, 1920, 30
SAIDA = BASE / "entregas" / f"{BASE.name}_v1.mp4"
K = next(l.split("=", 1)[1].strip().strip('"') for l in open(RAIZ / ".env",
                                                              encoding="utf-8") if l.startswith("ELEVENLABS_API_KEY="))
# take do roteiro -> take gerado aprovado
TAKE = {"t01": "u01f", "t02": "u02d", "t03": "u03c", "t04": "u04b", "t05": "u05d", "t06": "u06c", "t07": "u07c",
        "t08": "u08c", "t09": "u09b", "t10": "u10c", "t11": "u11c", "t12": "u12c", "t13": "u13c", "t14": "u14b"}
CORTES = {"t03": [(8.133, 11.25)]}   # trechos tirados do meio do take (t03: close da Bia sentindo o cheiro -> ela nunca percebe)
# falas/efeitos extras fora de quadro: take -> [(arquivo, segundos ANTES do fim do take, volume, é voz?)]
EXTRAS = {"t06": [("sfx/batida_porta.mp3", 0.6, 0.35, False), ("falas/x06_caio.wav", 0.2, 0.85, True)]}
HOLD = {"t06": 0.95}   # segura o último quadro (s) para caber o som fora de quadro
FIM = {"t06": 10.85}   # take -> segundo em que o take acaba no filme (padrão: duração - 0,15)
INICIO = {}       # take -> segundo em que começa (padrão 0)
ATO = [("a1_fedor", ["t01", "t02", "t03", "t04", "t05"]), ("a2_casa", ["t06", "t07", "t08", "t09"]),
       ("a3_romance", ["t10", "t11", "t12", "t13", "t14"])]
ALT = "--alt" in sys.argv   # final alternativo: carro na direção do casal, clarão, preto com a batida (sem cartela)
AUDIO_ORIG = "--audio-orig" in sys.argv   # mantém o áudio original de cada take (sem Demucs, sem ElevenLabs, sem trilha externa)
COM_MUSICA = ("--sem-musica" not in sys.argv) and not AUDIO_ORIG
if ALT:
    TAKE["t15"] = "u15a"
    ATO = ATO[:2] + [("a3_romance", ["t10", "t11", "t12", "t13", "t15"])]
    SAIDA = BASE / "entregas" / f"{BASE.name}_v1_final-alternativo.mp4"
CAUDA_PRETO = 3.2   # s de tela preta no fim do ALT (batida + calota rodando)
ECO = {"BANH": "aecho=0.8:0.6:28|47:0.22|0.12", "APBH": "aecho=0.8:0.6:22|38:0.2|0.1", "ELEV": "aecho=0.8:0.5:15:0.18"}
CARTELA_SEG = 2.2                       # a cartela entra 2,2 s depois do começo do t14
CARTELA_EXTRA = 1.5                     # o último quadro segura mais 1,5 s com a cartela


def run(*a, **kw):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, **kw)


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


def takes_arq(t):
    return SEED / "takes" / f"{TAKE[t]}_seedance_2.5_draft.mp4"


def separar(t):
    """Demucs (2 trilhas): voz do take e take sem voz."""
    pasta = SEG / "sep" / TAKE[t]
    voz, fundo = pasta / "vocals.wav", pasta / "no_vocals.wav"
    if voz.exists():
        return voz, fundo
    wav = SEG / f"{TAKE[t]}_bruto.wav"
    run("-i", str(takes_arq(t)), "-vn", "-ac", "2", "-ar", "44100", str(wav))
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", str(SEG / "sep_tmp"),
                    str(wav)], check=True, capture_output=True)
    gerado = SEG / "sep_tmp" / "htdemucs" / wav.stem
    pasta.mkdir(parents=True, exist_ok=True)
    (gerado / "vocals.wav").replace(voz)
    (gerado / "no_vocals.wav").replace(fundo)
    return voz, fundo


def pares(t):
    """(tempo na guia, tempo no take) das palavras iguais (conferir_take.py)."""
    c = json.loads((SEED / "conferencia" / f"{TAKE[t]}_seedance_2.5_draft.json").read_text(encoding="utf-8"))
    g, k = c["guia"], c["take"]
    sm = difflib.SequenceMatcher(a=[w for w, _ in g], b=[w for w, _ in k], autojunk=False)
    return [(g[a0 + i][1], k[b0 + i][1]) for op, a0, a1, b0, b1 in sm.get_opcodes() if op == "equal" for i in range(a1 - a0)]


def fim_auto(t, d):
    """Corta a sobra parada do fim (o take vem com ~1 s de 'segura'), sem cortar a última palavra nem o último plano."""
    if t == "t13" and ALT:   # corta logo depois do "que cheiro bom" e entra o carro
        return 9.2
    if t == "t15":
        return d - 0.05
    if t in ("t12", "t13", "t14"):   # portas fechando / abraço / produto: deixa respirar
        return d - 0.15
    arq = SEED / "conferencia" / f"{TAKE[t]}_seedance_2.5_draft.json"
    ult = 0.0
    if arq.exists():
        k = json.loads(arq.read_text(encoding="utf-8"))["take"]
        ult = k[-1][1] + 0.9 if k else 0.0
    return max(d - 0.7, ult, 0.0) if ult < d - 0.15 else d - 0.15


def falas(t):
    tk = next((x for x in F.TAKES if x["id"] == t), {"id": t, "cen": "RUA", "amb": "amb_rua", "planos": []})
    out = []
    for p in tk["planos"]:
        for fid, a in zip(p.get("fala") or [], p.get("fala_ini") or []):
            arq = BASE / "audio" / "falas" / f"{fid}.wav"
            out.append((fid, arq, a, dur(arq)))
    return out, tk


def audio_take(t, ini, fim, suf="", ultimo=True, extra=0.0):
    """voz (ElevenLabs deslocado ou voz do take) + fundo do take + ambiente -> wav do trecho [ini, fim] e a voz sozinha."""
    sai, sai_voz = SEG / f"{t}{suf}_audio.wav", SEG / f"{t}{suf}_voz.wav"
    if AUDIO_ORIG:
        total = fim - ini + extra
        fo = max(total - 0.012, 0.0)
        run("-ss", f"{ini:.3f}", "-to", f"{fim:.3f}", "-i", str(takes_arq(t)), "-vn",
            "-af", f"aformat=sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{total:.3f},afade=t=in:d=0.012,afade=t=out:st={fo:.3f}:d=0.012",
            "-ar", "44100", "-ac", "2", str(sai))
        sai_voz.write_bytes(sai.read_bytes())
        return sai, sai_voz, ["áudio original do take"]
    voz_take, fundo = separar(t)
    lista, tk = falas(t)
    pp = pares(t)
    entradas, filtros, rot, janelas, log = [], [], [], [], []
    for fid, arq, a, d in lista:
        ds = [kt - gt for gt, kt in pp if a - 0.15 <= gt <= a + d + 0.15]
        cen = a + (sorted(ds)[len(ds) // 2] if ds else 0)
        if cen < ini - 0.3 or cen > fim:   # fala fora deste pedaço do take
            continue
        if ds and (max(ds) - min(ds) <= 0.35):
            ds.sort()
            desl = ds[len(ds) // 2]
            ms = max(0, int(round((a + desl - ini) * 1000)))
            entradas += ["-i", str(arq)]
            n = len(entradas) // 2 - 1
            filtros.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[f{n}]")
            rot.append(f"[f{n}]")
            log.append(f"{fid}: ElevenLabs {desl:+.2f}s")
        else:
            lo = a + (min(ds) if ds else -0.3) - 0.25
            hi = a + d + (max(ds) if ds else 0.6) + 0.4
            janelas.append((lo, hi))
            log.append(f"{fid}: voz do take (variação {max(ds) - min(ds) if ds else 0:.2f}s)")
    efx = []
    for arq, antes, vol, e_voz in (EXTRAS.get(t, []) if ultimo else []):
        ms = max(0, int(round((fim - ini - antes) * 1000)))
        entradas += ["-i", str(BASE / "audio" / arq)]
        n = len(entradas) // 2 - 1
        filtros.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[f{n}]")
        (rot if e_voz else efx).append(f"[f{n}]")
        log.append(f"extra {arq}")
    n0 = len(entradas) // 2
    entradas += ["-i", str(voz_take), "-i", str(fundo), "-stream_loop", "-1", "-i", str(BASE / "audio" / "sfx" / f"{tk['amb']}.mp3")]
    corte = f"atrim={ini:.3f}:{fim:.3f},asetpts=PTS-STARTPTS"
    if janelas:
        cond = "+".join(f"between(t,{lo - ini:.3f},{hi - ini:.3f})" for lo, hi in janelas)
        filtros.append(f"[{n0}:a]{corte},volume=0:enable='not({cond})'[vt]")
        rot.append("[vt]")
    eco = ECO.get(tk["cen"], "")
    total = fim - ini + extra
    if rot:
        filtros.append(f"{''.join(rot)}amix=inputs={len(rot)}:duration=longest:normalize=0,apad,atrim=0:{total:.3f},"
                       f"highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120{(',' + eco) if eco else ''},"
                       f"volume=1.0[voz]")
    else:
        filtros.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{total:.3f}[voz]")
    filtros.append(f"[{n0 + 1}:a]{corte},apad,atrim=0:{total:.3f},volume=0.75[bg]")
    filtros.append(f"[{n0 + 2}:a]atrim=0:{total:.3f},volume=0.10[amb]")
    filtros.append("[voz]asplit[voz1][voz2]")
    filtros.append(f"[voz1][bg][amb]{''.join(efx)}amix=inputs={3 + len(efx)}:duration=first:normalize=0[mix]")
    sai, sai_voz = SEG / f"{t}{suf}_audio.wav", SEG / f"{t}{suf}_voz.wav"
    run(*entradas, "-filter_complex", ";".join(filtros), "-map", "[mix]", "-ar", "44100", "-ac", "2", str(sai),
        "-map", "[voz2]", "-ar", "44100", "-ac", "2", str(sai_voz))
    return sai, sai_voz, log


def video_take(t, ini, fim, extra=0.0, suf=""):
    sai = SEG / f"{t}{suf}_video.mp4"
    vf = (f"hqdn3d=3:2:4:3,scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,format=yuv420p"
          + (f",tpad=stop_mode=clone:stop_duration={extra:.2f}" if extra else ""))
    run("-ss", f"{ini:.3f}", "-to", f"{fim:.3f}", "-i", str(takes_arq(t)), "-vf", vf, "-an", "-c:v", "libx264",
        "-preset", "medium", "-crf", "17", str(sai))
    return sai


def cartela():
    from PIL import Image, ImageDraw, ImageFont
    png = SEG / "cartela.png"
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 1180, W - 70, 1760), 40, fill=(20, 45, 28, 215))
    f1 = ImageFont.truetype(str(RAIZ / "fontes" / "Montserrat-Black.ttf"), 66)
    f2 = ImageFont.truetype(str(RAIZ / "fontes" / "Montserrat-Black.ttf"), 44)
    linhas = [("Desodorante Natural", f1, (255, 255, 255)), ("Frescor da Mata", f1, (190, 230, 160)),
              ("24 h sem mau cheiro · sem alumínio", f2, (255, 255, 255)), ("não mancha a camisa", f2, (255, 255, 255)),
              ("30 dias de garantia", f2, (255, 225, 120)), ("oaristocrata.com", f2, (255, 255, 255))]
    y = 1225
    for txt, f, cor in linhas:
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=cor)
        y += 86 if f is f1 else 70
    im.save(png)
    return png


def transcrever(fala):
    cache = R / "scribe_fala.json"
    if cache.exists() and cache.stat().st_mtime > fala.stat().st_mtime:
        return json.loads(cache.read_text(encoding="utf-8"))
    mp3 = R / "fala_scribe.mp3"
    run("-i", str(fala), "-ac", "1", "-ar", "16000", "-b:a", "64k", str(mp3))
    r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": K},
                      data={"model_id": "scribe_v1", "language_code": "por", "timestamps_granularity": "word",
                            "tag_audio_events": "false"},
                      files={"file": ("fala.mp3", mp3.open("rb"), "audio/mpeg")}, timeout=900)
    r.raise_for_status()
    cache.write_text(json.dumps(r.json(), ensure_ascii=False), encoding="utf-8")
    return r.json()


def tempo(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def legenda(fala, pular):
    ws = [w for w in transcrever(fala)["words"] if w.get("type") == "word"]
    pal = [{"t": w["text"].strip(), "a": w["start"], "b": w["end"]} for w in ws
           if w["text"].strip() and not any(a <= (w["start"] + w["end"]) / 2 <= b for a, b in pular)]
    blocos, cur = [], []
    for p in pal:
        if cur and (len(cur) == 3 or p["a"] - cur[-1]["b"] > 0.35 or p["b"] - cur[0]["a"] > 1.3
                    or re.search(r"[.?!…,]$", cur[-1]["t"])):
            blocos.append(cur)
            cur = []
        cur.append(p)
    if cur:
        blocos.append(cur)
    ev = []
    for bl in blocos:
        for k, p in enumerate(bl):
            b = bl[k + 1]["a"] if k + 1 < len(bl) else p["b"] + 0.15
            partes = [(r"{\c&H00E6FF&}" + q["t"] + r"{\c&HFFFFFF&}") if j == k else q["t"] for j, q in enumerate(bl)]
            ev.append([p["a"], b, " ".join(partes)])
    ev.sort()
    for i in range(len(ev) - 1):
        ev[i][1] = min(ev[i][1], ev[i + 1][0])
    ass = R / "legenda.ass"
    ass.write_text("\n".join([
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
        "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Leg,Arial,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,1,2,90,90,430,1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *[f"Dialogue: 0,{tempo(a)},{tempo(b)},Leg,,0,0,0,,{x}" for a, b, x in ev if b - a > 0.04]]) + "\n", encoding="utf-8")
    return ass, len(blocos)


def main():
    SEG.mkdir(parents=True, exist_ok=True)
    ordem = [t for _, ts in ATO for t in ts]
    if "--parcial" in sys.argv:  # teste: só os takes já gerados
        ordem = [t for t in ordem if takes_arq(t).exists()]
        global SAIDA
        SAIDA = R / "teste_parcial.mp4"
    vids, auds, vozes, linha, pos = [], [], [], [], 0.0
    for t in ordem:
        d = dur(takes_arq(t))
        ini, fim = INICIO.get(t, 0.0), min(FIM.get(t, fim_auto(t, d)), d)
        extra = CARTELA_EXTRA if t == "t14" else HOLD.get(t, 0.0)
        # pedaços do take (sem os CORTES do meio)
        pedacos, a0 = [], ini
        for c0, c1 in CORTES.get(t, []):
            pedacos.append((a0, c0))
            a0 = c1
        pedacos.append((a0, fim))
        p_ini, logs = pos, []
        for k, (q0, q1) in enumerate(pedacos):
            ult = k == len(pedacos) - 1
            ex = extra if ult else 0.0
            suf = f"_{k}" if len(pedacos) > 1 else ""
            v = video_take(t, q0, q1, ex, suf)
            a, vz, log = audio_take(t, q0, q1, suf, ult, ex)
            vids.append(v), auds.append(a), vozes.append(vz)
            logs += log
            pos += q1 - q0 + ex
        linha.append({"take": t, "gerado": TAKE[t], "ini": round(p_ini, 3), "fim": round(pos, 3)})
        print(f"{t} ({TAKE[t]}): {pos - p_ini:.2f} s | " + "; ".join(logs), flush=True)
    (R / "linha_do_tempo.json").write_text(json.dumps(linha, indent=1), encoding="utf-8")
    # vídeo concatenado
    lst = SEG / "videos.txt"
    if ALT:  # cauda: tela preta + batida + calota (sem voz)
        pv, pa, pz = SEG / "preto.mp4", SEG / "preto_audio.wav", SEG / "preto_voz.wav"
        run("-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}:d={CAUDA_PRETO}", "-c:v", "libx264", "-preset", "medium",
            "-crf", "17", "-pix_fmt", "yuv420p", str(pv))
        run("-i", str(BASE / "audio" / "sfx" / "batida_carro.mp3"), "-i", str(BASE / "audio" / "sfx" / "calota.mp3"),
            "-filter_complex", f"[0:a]volume=1.6[a];[1:a]adelay=1300|1300,volume=0.9[b];[a][b]amix=inputs=2:normalize=0,"
            f"aformat=sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{CAUDA_PRETO}[o]", "-map", "[o]", str(pa))
        run("-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-t", f"{CAUDA_PRETO}", str(pz))
        vids.append(pv), auds.append(pa), vozes.append(pz)
        pos += CAUDA_PRETO
    lst.write_text("".join(f"file '{v.as_posix()}'\n" for v in vids), encoding="utf-8")
    seco = R / "video_seco.mp4"
    run("-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(seco))
    # áudio concatenado (cena e voz sozinha)
    def concat_wav(arqs, sai):
        ent = sum((["-i", str(x)] for x in arqs), [])
        run(*ent, "-filter_complex", "".join(f"[{i}:a]" for i in range(len(arqs))) + f"concat=n={len(arqs)}:v=0:a=1[o]",
            "-map", "[o]", str(sai))
    cena, fala = R / "cena.wav", R / "fala.wav"
    concat_wav(auds, cena)
    concat_wav(vozes, fala)
    bruto_wav, final_wav = R / "mix_bruto.wav", R / "mix.wav"
    if COM_MUSICA:
        # música por ato, abaixando sob a fala
        ent, fil, rot = [], [], []
        atos = [(tema, [t for t in ts if t in ordem]) for tema, ts in ATO]
        atos = [(tema, ts) for tema, ts in atos if ts]
        for i, (tema, ts) in enumerate(atos):
            a0 = next(x["ini"] for x in linha if x["take"] == ts[0])
            a1 = next(x["fim"] for x in linha if x["take"] == ts[-1])
            ent += ["-stream_loop", "-1", "-i", str(BASE / "audio" / "trilha" / f"{tema}.mp3")]
            dd = a1 - a0
            fo = 0.08 if (ALT and tema == "a3_romance") else 1.2   # no ALT a música morre seca no clarão
            fil.append(f"[{i}:a]atrim=0:{dd:.3f},afade=t=in:d=0.8,afade=t=out:st={max(dd - fo, 0):.3f}:d={fo},"
                       f"adelay={int(a0 * 1000)}|{int(a0 * 1000)}[m{i}]")
            rot.append(f"[m{i}]")
        n = len(atos)
        ent += ["-i", str(fala), "-i", str(cena)]
        fil.append(f"{''.join(rot)}amix=inputs={n}:duration=longest:normalize=0,volume=0.30[mus]")
        fil.append(f"[mus][{n}:a]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[mduck]")
        fil.append(f"[{n + 1}:a][mduck]amix=inputs=2:duration=first:normalize=0[o]")
        run(*ent, "-filter_complex", ";".join(fil), "-map", "[o]", "-ar", "48000", str(bruto_wav))
    else:
        run("-i", str(cena), "-ar", "48000", "-ac", "2", str(bruto_wav))
    # loudnorm em 2 passadas (linear): bate -14 LUFS de verdade
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(bruto_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    run("-i", str(bruto_wav), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
        "-ar", "48000", str(final_wav))
    # cartela + legenda
    png = cartela()
    t14 = next((x for x in linha if x["take"] == "t14"), {"ini": pos + 99, "fim": pos + 99})
    ass, nleg = legenda(fala, [(t14["ini"], t14["fim"] + 1)])
    fontes = (RAIZ / "fontes").as_posix().replace(":", r"\:")
    c0 = t14["ini"] + CARTELA_SEG
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    run("-i", str(seco), "-i", str(final_wav), "-loop", "1", "-i", str(png), "-filter_complex",
        f"[2:v]format=rgba,fade=t=in:st={c0:.2f}:d=0.5:alpha=1[c];[0:v][c]overlay=0:0:enable='gte(t,{c0:.2f})':shortest=1,"
        f"ass=legenda.ass:fontsdir='{fontes}'[v]",
        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SAIDA), cwd=R)
    print(f"pronto: {SAIDA} ({pos:.1f} s, {nleg} legendas)")


if __name__ == "__main__":
    main()
