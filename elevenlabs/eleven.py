"""Todo o som do vídeo pelo ElevenLabs (Trilha 3 do curso): vozes, falas, conferência, efeitos e música.

Rode da raiz do repositório. A chave fica no .env (ELEVENLABS_API_KEY=...), nunca no chat.

  python elevenlabs/eleven.py testar
      confere a chave e mostra os créditos do mês.
  python elevenlabs/eleven.py desenhar PROJETO PAPEL "descrição da voz em inglês" ["texto de teste com marcações"]
      Voice Design (eleven_ttv_v3): 3 prévias em PROJETO/audio/vozes/PAPEL_N.mp3, com o ruído e a banda medidos.
      Aprovada só com ruído <= -70 dB e banda >= 12,5 kHz.
  python elevenlabs/eleven.py salvar PROJETO PAPEL N
      salva a prévia N como voz da sua conta e grava o voice_id em projeto.json > vozes > PAPEL (a voz fica fixa no filme).
  python elevenlabs/eleven.py falas PROJETO [--so f01,f02] [--refazer]
      gera cada fala de PROJETO/roteiro.json no eleven_v4, uma chamada por fala: PROJETO/audio/falas/ID.wav
      (48 kHz mono, -16 LUFS, sem silêncio nas pontas) + PROJETO/audio/palavras.json (tempo de cada palavra).
      A grafia de pronúncia (projeto.json > pronuncia) é aplicada só no que vai para a API.
      Fala com banda abaixo de 12,5 kHz (voz abafada) é gerada de novo, até 4 vezes.
  python elevenlabs/eleven.py colar PROJETO [--pausa 0.2] [--ritmo 1.1]
      (formatos com lip-sync no Colab: realista e ps2) cola as falas na ordem do roteiro em PROJETO/audio/voz.wav e grava
      PROJETO/tempos.json (início e fim de cada fala e de cada palavra). --ritmo acelera sem mudar o tom.
      No roteiro, "pausa_depois" numa fala dá um respiro maior; "pose" vai junto para o tempos.json.
  python elevenlabs/eleven.py conferir PROJETO [--so ...]
      transcreve cada fala no Scribe e compara com o texto: palavra trocada, comida ou repetida aparece aqui.
  python elevenlabs/eleven.py efeito PROJETO NOME SEGUNDOS "prompt em inglês"
      Sound Effects -> PROJETO/audio/sfx/NOME.mp3
  python elevenlabs/eleven.py musica PROJETO NOME SEGUNDOS "estilo 1; estilo 2; ..." [--local "baixa; sob a fala"]
      Music (sem voz) -> PROJETO/audio/trilha/NOME.mp3. Uma por ato do filme.

roteiro.json: {"falas": [{"id": "f01", "papel": "lucas", "texto": "[nervous] Tá! Tá ótimo!", "take": "T01"}, ...]}
"""
import base64, json, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import requests

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from kit.config import exigir, projeto, salvar_projeto, pronunciar  # noqa: E402

API = "https://api.elevenlabs.io/v1"
MODELO_FALA = "eleven_v4"
MODELO_DESIGN = "eleven_ttv_v3"
BANDA_MIN = 12.5      # kHz: abaixo disso a voz soa abafada
RUIDO_MAX = -70.0     # dB de piso de ruído
ESTUDIO = (" Native Brazilian Portuguese speaker. Professional studio recording: close condenser microphone, perfectly clean, "
           "no reverb, no room echo, no background noise, full rich frequency range, natural acting, not a radio announcer.")


def chave():
    return exigir("ELEVENLABS_API_KEY", "Crie em elevenlabs.io > Developers > API Keys.")


def post(caminho, **kw):
    r = requests.post(API + caminho, headers={"xi-api-key": chave()}, timeout=600, **kw)
    if r.status_code != 200:
        raise SystemExit(f"ElevenLabs {caminho}: erro {r.status_code}: {r.text[:300]}")
    return r


def medir(arq):
    """(piso de ruído em dB, banda em kHz) de um áudio. Banda = maior frequência a até 60 dB do pico do espectro médio."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "astats=metadata=0:reset=0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    pisos = re.findall(r"Noise floor dB: (-?[\d.]+|-inf)", out)
    piso = float(pisos[-1]) if pisos and pisos[-1] != "-inf" else -120.0
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "1", "-ar", "44100", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if len(x) < 4096:
        return piso, 0.0
    n = 4096
    quadros = x[: len(x) // n * n].reshape(-1, n) * np.hanning(n)
    spec = 20 * np.log10(np.abs(np.fft.rfft(quadros, axis=1)).mean(0) + 1e-12)
    freqs = np.fft.rfftfreq(n, 1 / 44100)
    acima = np.where(spec > spec.max() - 60)[0]
    return piso, (freqs[acima[-1]] / 1000 if len(acima) else 0.0)


def falas_do_roteiro(pasta, so=None):
    f = pasta / "roteiro.json"
    if not f.exists():
        raise SystemExit(f"falta {f}: escreva as falas primeiro (skill /roteiro)")
    falas = json.loads(f.read_text(encoding="utf-8"))["falas"]
    return [x for x in falas if not so or x["id"] in so]


def sem_marcacao(t):
    return re.sub(r"\[[^]]*\]", "", t).strip()


def cmd_testar():
    r = requests.get(API + "/user/subscription", headers={"xi-api-key": chave()}, timeout=60)
    if r.status_code != 200:
        raise SystemExit(f"chave recusada ({r.status_code}). Confira a permissão 'User: read' da chave.")
    d = r.json()
    print(f"ok: plano {d.get('tier')}, {d.get('character_count')}/{d.get('character_limit')} créditos usados no mês")


def cmd_desenhar(proj, papel, desc, texto=None):
    pasta, _ = projeto(proj)
    texto = texto or ("[warm] Oi! Tudo bem? [laughs] Nossa, que dia... [whispering] Vem cá, deixa eu te contar uma coisa. "
                      "[excited] Você não vai acreditar no que aconteceu hoje de manhã!")
    destino = pasta / "audio" / "vozes"
    destino.mkdir(parents=True, exist_ok=True)
    reg_f = destino / "design.json"
    reg = json.loads(reg_f.read_text(encoding="utf-8")) if reg_f.exists() else {}
    r = post("/text-to-voice/design", json={"voice_description": desc + ESTUDIO, "text": texto, "model_id": MODELO_DESIGN})
    ini = max([int(k.rsplit("_", 1)[1]) for k in reg if k.rsplit("_", 1)[0] == papel] + [0])
    for n, pv in enumerate(r.json().get("previews", []), ini + 1):
        arq = destino / f"{papel}_{n}.mp3"
        arq.write_bytes(base64.b64decode(pv["audio_base_64"]))
        piso, banda = medir(arq)
        ok = piso <= RUIDO_MAX and banda >= BANDA_MIN
        reg[f"{papel}_{n}"] = {"generated_voice_id": pv["generated_voice_id"], "descricao": desc, "ruido_db": round(piso, 1),
                               "banda_khz": round(banda, 1)}
        print(f"{arq.relative_to(RAIZ)}  ruído {piso:6.1f} dB  banda {banda:4.1f} kHz  {'LIMPA' if ok else 'REPROVADA (medida)'}")
    reg_f.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Ouça as limpas e escolha. Depois: python elevenlabs/eleven.py salvar", proj, papel, "N")


def cmd_salvar(proj, papel, n):
    pasta, dados = projeto(proj)
    reg = json.loads((pasta / "audio" / "vozes" / "design.json").read_text(encoding="utf-8"))
    pv = reg.get(f"{papel}_{n}")
    if not pv:
        raise SystemExit(f"prévia {papel}_{n} não existe")
    r = post("/text-to-voice", json={"voice_name": f"{dados.get('nome', pasta.name)} {papel}",
                                     "voice_description": pv["descricao"][:500], "generated_voice_id": pv["generated_voice_id"]})
    vid = r.json()["voice_id"]
    dados.setdefault("vozes", {})[papel] = vid
    salvar_projeto(pasta, dados)
    print(f"voz salva: {papel} = {vid} (projeto.json > vozes). Ela é a voz deste personagem no filme inteiro.")


ALVO_LUFS = -16.0


def nivelar(src, dst):
    """Fala pronta para a trilha-guia: -16 LUFS, limitador, sem silêncio no fim, 48 kHz mono (receita do ia11)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    ganho = ALVO_LUFS - float(m[-1]) if m and float(m[-1]) > -70 else 0.0
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-af",
                    f"volume={ganho:.2f}dB,alimiter=limit=0.89:attack=2:release=50:level=false,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-38dB:start_silence=0.04:detection=rms,areverse",
                    "-ar", "48000", "-ac", "1", str(dst)], check=True)


def inicio_som(arq):
    """Segundos de silêncio no começo do áudio (cortados antes de nivelar)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "silencedetect=noise=-38dB:d=0.04", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"silence_start: (-?[\d.]+)\s.*?silence_end: ([\d.]+)", out, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0


def tempos_palavras(al, texto_legenda):
    """Tempo de cada palavra (o alinhamento do ElevenLabs vem por letra); marcações [..] ficam de fora."""
    ws, cur, dentro = [], None, False
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch == "[":
            dentro = True
        if dentro:
            dentro = ch != "]"
            continue
        if ch.isspace():
            if cur:
                ws.append(cur); cur = None
            continue
        if cur is None:
            cur = {"t": "", "ini": a, "fim": b}
        cur["t"] += ch; cur["fim"] = b
    if cur:
        ws.append(cur)
    ws = [w for w in ws if re.search(r"\w", w["t"])]
    leg = sem_marcacao(texto_legenda).split()
    if len(leg) == len(ws):        # a legenda usa a grafia do roteiro, não a grafia de pronúncia
        for w, t in zip(ws, leg):
            w["t"] = t
    return ws


def arquivo_fala(pasta, fid):
    """A fala pronta: ID.wav (nivelada); aceita ID.mp3 de versões antigas."""
    for ext in (".wav", ".mp3"):
        a = pasta / "audio" / "falas" / f"{fid}{ext}"
        if a.exists():
            return a
    return pasta / "audio" / "falas" / f"{fid}.wav"


def cmd_falas(proj, so=None, refazer=False):
    pasta, dados = projeto(proj)
    vozes = dados.get("vozes") or {}
    destino = pasta / "audio" / "falas"
    destino.mkdir(parents=True, exist_ok=True)
    pf = pasta / "audio" / "palavras.json"
    pal = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
    for f in falas_do_roteiro(pasta, so):
        arq = destino / f"{f['id']}.wav"
        if arq.exists() and not refazer and not so:
            continue
        vid = vozes.get(f["papel"])
        if not vid:
            raise SystemExit(f"sem voz para o papel '{f['papel']}' (rode desenhar e salvar antes)")
        ajustes = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}
        ajustes.update((dados.get("ajustes_voz") or {}).get(f["papel"], {}))
        bruto, banda = destino / f"{f['id']}_bruto.mp3", 0.0
        for tentativa in range(1, 5):
            r = post(f"/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_192",
                     json={"text": pronunciar(f["texto"], pasta), "model_id": MODELO_FALA, "voice_settings": ajustes,
                           "seed": 1000 + tentativa}).json()
            bruto.write_bytes(base64.b64decode(r["audio_base64"]))
            _, banda = medir(bruto)
            if banda >= BANDA_MIN:
                break
            print(f"  {f['id']}: banda {banda:.1f} kHz (abafada), gerando de novo")
        corte = inicio_som(bruto)
        tmp = destino / f"{f['id']}_tmp.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{corte:.3f}", "-i", str(bruto), str(tmp)], check=True)
        nivelar(tmp, arq)
        tmp.unlink()
        ws = tempos_palavras(r.get("alignment") or r.get("normalized_alignment"), f["texto"])
        for w in ws:
            w["ini"] = round(max(0, w["ini"] - corte), 3); w["fim"] = round(max(0, w["fim"] - corte), 3)
        pal[f["id"]] = ws
        pf.write_text(json.dumps(pal, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"{f['id']:6s} {f['papel']:10s} banda {banda:4.1f} kHz  {sem_marcacao(f['texto'])[:70]}")


def duracao(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


def cmd_colar(proj, pausa=0.2, ritmo=None):
    """Junta as falas prontas numa voz.wav só, com os tempos (o que o lip-sync do Colab e a legenda usam)."""
    pasta, _ = projeto(proj)
    rot = json.loads((pasta / "roteiro.json").read_text(encoding="utf-8"))
    ritmo = float(ritmo or rot.get("ritmo", 1.0))
    pal = json.loads((pasta / "audio" / "palavras.json").read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp())
    falas, lista, t = [], [], 0.0
    for n, f in enumerate(rot["falas"], 1):
        src = arquivo_fala(pasta, f["id"])
        if not src.exists():
            raise SystemExit(f"falta a fala {f['id']}: rode  python elevenlabs/eleven.py falas {proj}")
        wav = tmp / f"{n:03d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"atempo={ritmo}", "-ar", "48000", "-ac", "1",
                        str(wav)], check=True)
        d = duracao(wav)
        ws = [{"t": w["t"], "ini": round(t + w["ini"] / ritmo, 3), "fim": round(min(t + d, t + w["fim"] / ritmo), 3)}
              for w in pal.get(f["id"], [])]
        falas.append({"i": n, "id": f["id"], "papel": f["papel"], "pose": f.get("pose", "neutro"),
                      "ini": round(t, 3), "fim": round(t + d, 3), "palavras": ws})
        p = float(f.get("pausa_depois", pausa))
        lista.append((wav, p if n < len(rot["falas"]) else 0))
        t += d + p
    with open(tmp / "lista.txt", "w", encoding="utf-8") as fh:
        for n, (wav, p) in enumerate(lista):
            fh.write(f"file '{wav.as_posix()}'\n")
            if p:
                sil = tmp / f"sil_{n:03d}.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(p),
                                str(sil)], check=True)
                fh.write(f"file '{sil.as_posix()}'\n")
    saida = pasta / "audio" / "voz.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"), "-c", "pcm_s16le",
                    str(saida)], check=True)
    total = round(duracao(saida), 3)
    (pasta / "tempos.json").write_text(json.dumps({"total": total, "falas": falas}, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(f["palavras"]) for f in falas)
    print(f"ok: {len(falas)} falas, {n} palavras, {total:.1f} s ({n / total * 60:.0f} palavras/min) -> audio/voz.wav + tempos.json")


def palavras(t):
    return re.findall(r"[a-zà-ú0-9]+", re.sub(r"\[[^]]*\]", " ", t.lower()))


def cmd_conferir(proj, so=None):
    pasta, _ = projeto(proj)
    problemas = 0
    for f in falas_do_roteiro(pasta, so):
        arq = arquivo_fala(pasta, f["id"])
        if not arq.exists():
            print(f"{f['id']}: sem áudio")
            problemas += 1
            continue
        with open(arq, "rb") as fh:
            r = post("/speech-to-text", data={"model_id": "scribe_v1", "language_code": "por"}, files={"file": fh})
        ouvido, escrito = palavras(r.json().get("text", "")), palavras(f["texto"])
        ok = ouvido == escrito
        problemas += not ok
        print(f"{f['id']:6s} {'ok' if ok else 'CONFERIR'}  ouvido:  {' '.join(ouvido)[:90]}")
        if not ok:
            print(f"{'':16s}escrito: {' '.join(escrito)[:90]}")
    print(f"{problemas} fala(s) para ouvir de novo." if problemas else "Todas as falas batem com o texto.")


def cmd_efeito(proj, nome, seg, prompt):
    pasta, _ = projeto(proj)
    arq = pasta / "audio" / "sfx" / f"{nome}.mp3"
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_bytes(post("/sound-generation?output_format=mp3_44100_192",
                         json={"text": prompt, "duration_seconds": float(seg), "prompt_influence": 0.5}).content)
    print("ok", arq.relative_to(RAIZ))


def cmd_musica(proj, nome, seg, estilos, local=""):
    pasta, _ = projeto(proj)
    arq = pasta / "audio" / "trilha" / f"{nome}.mp3"
    arq.parent.mkdir(parents=True, exist_ok=True)
    lista = lambda s: [x.strip() for x in s.split(";") if x.strip()]
    corpo = {"model_id": "music_v1", "composition_plan": {
        "positive_global_styles": lista(estilos),
        "negative_global_styles": ["vocals", "singing", "lyrics", "choir", "EDM drops", "horror", "epic trailer"],
        "sections": [{"section_name": "Tema", "duration_ms": int(float(seg) * 1000), "lines": [],
                      "positive_local_styles": lista(local) or ["steady under dialogue"],
                      "negative_local_styles": ["silence", "abrupt ending"]}]}}
    arq.write_bytes(post("/music?output_format=mp3_44100_192", json=corpo).content)
    print("ok", arq.relative_to(RAIZ), "(a música não vai na trilha-guia, só na montagem)")


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "ajuda"):
        print(__doc__)
        return
    so, local, pausa, ritmo = None, "", 0.2, None
    if "--so" in a:
        i = a.index("--so"); so = set(a[i + 1].split(",")); del a[i:i + 2]
    if "--local" in a:
        i = a.index("--local"); local = a[i + 1]; del a[i:i + 2]
    if "--pausa" in a:
        i = a.index("--pausa"); pausa = float(a[i + 1]); del a[i:i + 2]
    if "--ritmo" in a:
        i = a.index("--ritmo"); ritmo = float(a[i + 1]); del a[i:i + 2]
    refazer = "--refazer" in a
    a = [x for x in a if x != "--refazer"]
    c = a[0]
    if c == "testar":
        cmd_testar()
    elif c == "desenhar":
        cmd_desenhar(*a[1:5])
    elif c == "salvar":
        cmd_salvar(a[1], a[2], a[3])
    elif c == "falas":
        cmd_falas(a[1], so, refazer)
    elif c == "colar":
        cmd_colar(a[1], pausa, ritmo)
    elif c == "conferir":
        cmd_conferir(a[1], so)
    elif c == "efeito":
        cmd_efeito(a[1], a[2], a[3], a[4])
    elif c == "musica":
        cmd_musica(a[1], a[2], a[3], a[4], local)
    else:
        print(__doc__)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
