"""ia13 (19/12): conserta uma fala que o Seedance embolou ("acorlado", "bichectoria") sem regerar o take.

Só o trecho da fala muda; o resto do áudio do take fica intacto.
  - voz = ElevenLabs direto (sem esticar): a gravação bruta da guia, ou uma regravação com marcação de ritmo ("speaking fast") quando o Seedance
    espremeu a frase e a guia não cabe na boca (h01_04: guia 4,4 s, boca 3,4 s);
  - posta onde a boca a diz: frases partidas só nas pausas em silêncio real (<= -50 dB, no ponto mais quieto), deslocamento = mediana das palavras casadas com a transcrição
    do take (render/stt); nível igual ao da voz do take;
  - fundo = o próprio take sem a voz (Demucs só na janela), para o ambiente não sumir;
  - bordas da janela no silêncio, com cruzamento de 40 ms.
Saída: seedance/takes/<take>_seedance_2.5_fala.mp4 (vídeo copiado), cópia do cache de transcrição e "arq" no escolha.json.
Prévias (antes | depois) em render/previa_fala_<take>.mp4.

uso: python projetos/<nome>/ferramentas/remendar_fala.py [h01c,t06b] [--so-previa]     (a regravação GASTA crédito do ElevenLabs)
Precisa do conferir_audio.py na mesma pasta. TROQUE a tabela REMENDOS.
"""
import base64, difflib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, requests, soundfile as sf

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit.config import exigir   # noqa: E402
import conferir_audio as CA   # noqa: E402

TAKES = BASE / "seedance" / "takes"
FALAS = BASE / "audio" / "falas"
STT = BASE / "render" / "stt"
SR = 48000
SILENCIO = -50   # dB: só se parte a fala num ponto tão quieto quanto isto
PAUSA_MIN = 0.05   # s abaixo de -45 dB em volta do ponto: menos que isso é o fechamento de uma consoante DENTRO da palavra


def quieto(br, a, b):
    """(tempo, dB) do trecho de 20 ms mais quieto da gravação entre a e b."""
    f, h = int(0.02 * SR), int(0.005 * SR)
    m = br.mean(1)
    best = (a, 0.0)
    for k in range(max(0, int(a * SR)), max(0, int(b * SR) - f), h):
        db = 20 * np.log10(np.sqrt((m[k:k + f] ** 2).mean()) + 1e-9)
        if db < best[1]:
            best = ((k + f / 2) / SR, db)
    return best


def pausa(br, t):
    """Quanto dura o silêncio (< -45 dB, janelas de 10 ms) em volta do instante t."""
    m, f = br.mean(1), int(0.01 * SR)
    db = lambda k: 20 * np.log10(np.sqrt((m[max(0, k):k + f] ** 2).mean()) + 1e-9)
    a = b = int(t * SR)
    while a > 0 and db(a - f) < -45:
        a -= f
    while b < len(m) - f and db(b) < -45:
        b += f
    return (b - a) / SR
# take -> falas a remendar: (id da fala, janela no take [a, b] com as bordas no silêncio, marcação de ritmo da regravação ou None = guia)
REMENDOS = {
    "h01c": {"filme": "h01", "falas": [("h01_04", (24.9, 29.6), "speaking fast, rushed")]},
    "t06b": {"filme": "t06", "falas": [("t06_01", (0.0, 8.4), None)]},
}


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def ler(p):
    a, sr = sf.read(str(p), dtype="float64", always_2d=True)
    if sr != SR:
        tmp = Path(tempfile.mkdtemp()) / "r.wav"
        ff("-i", p, "-ar", SR, "-ac", 2, tmp)
        a, sr = sf.read(str(tmp), dtype="float64", always_2d=True)
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def palavras_tts(al):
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
            cur = {"t": "", "s": a, "e": b}
        cur["t"] += ch; cur["e"] = b
    if cur:
        ws.append(cur)
    return [w for w in ws if CA.norm(w["t"])]


def voz(fid, speed, alvo):
    """(áudio 48 kHz estéreo, palavras com s/e no arquivo). speed: marcação de ritmo; regrava no ElevenLabs até a fala caber em `alvo` s."""
    rot = json.loads((BASE / "roteiro.json").read_text(encoding="utf-8"))
    fala = next(f for f in rot["falas"] if f["id"] == fid)
    if speed is None:
        br = FALAS / f"{fid}_bruto.mp3"
        pal = json.loads((BASE / "audio" / "palavras.json").read_text(encoding="utf-8"))[fid]
        out = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(br), "-af", "silencedetect=noise=-38dB:d=0.04", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        import re
        m = re.search(r"silence_start: (-?[\d.]+)\s.*?silence_end: ([\d.]+)", out, re.S)
        corte = float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0
        return ler(br), [{"t": w["t"], "s": w["ini"] + corte, "e": w["fim"] + corte} for w in pal]
    # o v4 ignora voice_settings.speed (19/12): o ritmo vem da marcação no texto, junto do tom original da fala
    import re
    tags = re.match(r"\[([^\]]*)\]\s*", fala["texto"])
    texto = f"[{tags.group(1) + ', ' if tags else ''}{speed}] " + fala["texto"][tags.end() if tags else 0:]
    k = exigir("ELEVENLABS_API_KEY")
    melhor = None
    for tent in range(4):   # o v4 varia o ritmo a cada gravação: fica a que mais se aproxima do tempo da boca
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{rot['vozes'][fala['papel']]}/with-timestamps",
                          params={"output_format": "mp3_44100_192"}, headers={"xi-api-key": k},
                          json={"text": texto, "model_id": "eleven_v4", "voice_settings": {"stability": 0.5}}, timeout=240)
        if r.status_code != 200:
            sys.exit(f"ElevenLabs {r.status_code}: {r.text[:300]}")
        j = r.json()
        ws = palavras_tts(j.get("alignment") or j.get("normalized_alignment"))
        d = ws[-1]["e"] - ws[0]["s"]
        arq = FALAS / f"{fid}_rapida{tent}.mp3"
        arq.write_bytes(base64.b64decode(j["audio_base64"]))
        print(f"    {fid} [{speed}]: fala {d:.2f} s (boca {alvo:.2f} s)")
        if melhor is None or abs(d - alvo) < abs(melhor[2] - alvo):
            melhor = (arq, ws, d)
        if abs(d - alvo) <= 0.15:
            break
    shutil.copy(melhor[0], FALAS / f"{fid}_rapida.mp3")
    return ler(melhor[0]), melhor[1]


def separar(trecho):
    """Demucs (htdemucs, 2 stems) num trecho curto: (voz, fundo)."""
    tmp = Path(tempfile.mkdtemp())
    sf.write(str(tmp / "j.wav"), trecho.astype(np.float32), SR)
    subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", str(tmp), str(tmp / "j.wav")],
                   check=True, capture_output=True)
    v, f = ler(tmp / "htdemucs" / "j" / "vocals.wav"), ler(tmp / "htdemucs" / "j" / "no_vocals.wav")
    n = len(trecho)
    pad = lambda x: np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))
    return pad(v), pad(f)


def remendar(take):
    cfg = REMENDOS[take]
    src = TAKES / f"{take}_seedance_2.5.mp4"
    tmp = Path(tempfile.mkdtemp())
    ff("-i", src, "-vn", "-ac", 2, "-ar", SR, "-c:a", "pcm_s16le", tmp / "a.wav")
    audio = ler(tmp / "a.wav")
    tw = [w for w in CA.transcrever(src)["words"] if w.get("type") == "word" and CA.norm(w["text"])]
    novo = audio.copy()
    print(take)
    for fid, (a, b), speed in cfg["falas"]:
        jan = [w for w in tw if a <= w["start"] <= b]
        boca = jan[-1]["end"] - jan[0]["start"]
        br, gw = voz(fid, speed, boca)
        i0, i1 = int(a * SR), min(len(audio), int(b * SR))
        vt, fundo = separar(audio[i0:i1])
        # casar palavras (do fim para o começo) e partir nas pausas
        ng, nt = [CA.norm(w["t"]) for w in gw], [CA.norm(w["text"]) for w in jan]
        casa = {}
        for p, q, k in difflib.SequenceMatcher(None, ng, nt, autojunk=False).get_matching_blocks():
            for x in range(k):
                casa[p + x] = jan[q + x]["start"]
        # partir só onde a gravação está em SILÊNCIO de verdade (19/12: o alinhamento do ElevenLabs marcou pausa entre
        # "na" e "mandíbula" onde ainda havia voz a -25 dB e o corte ficou brusco); o corte vai no ponto mais quieto
        grupos, g, cortes = [], [0], []
        for i in range(1, len(gw)):
            # candidato = entre duas palavras, achado pelo SOM (o alinhamento do ElevenLabs nem sempre marca a pausa)
            t, db = quieto(br, gw[i - 1]["e"] - 0.08, gw[i]["s"] + 0.08)
            if db <= SILENCIO and pausa(br, t) >= PAUSA_MIN and (not cortes or t - cortes[-1] > 0.1) and gw[i - 1]["s"] < t < gw[i]["e"]:
                grupos.append(g); g = []; cortes.append(t)
            g.append(i)
        grupos.append(g)
        d_tudo = float(np.median([casa[i] - gw[i]["s"] for i in casa]))
        g0, g1 = int(gw[0]["s"] * SR), int(gw[-1]["e"] * SR)
        # nível: o da voz do take medido só onde ela soa (não na janela inteira, que tem pausas)
        ativo = np.abs(vt).mean(1) > np.abs(vt).mean(1).max() * 0.05
        ganho = np.sqrt((vt[ativo] ** 2).mean() + 1e-20) / np.sqrt((br[g0:g1] ** 2).mean() + 1e-20)
        nova = np.zeros((i1 - i0, 2))
        ds, erros = [], []
        for gi, g in enumerate(grupos):
            ks = [i for i in g if i in casa]
            d = float(np.median([casa[i] - gw[i]["s"] for i in ks])) if ks else d_tudo
            if gi:
                d = max(d, ds[-1] - (gw[g[0]]["s"] - gw[grupos[gi - 1][-1]]["e"]) + 0.03)   # nunca encavala
            ds.append(d)
            erros += [abs(casa[i] - (gw[i]["s"] + d)) for i in ks]
            ini = max(0.0, gw[g[0]]["s"] - 0.08) if gi == 0 else cortes[gi - 1]
            fim = min(len(br) / SR, gw[g[-1]]["e"] + 0.25) if gi == len(grupos) - 1 else cortes[gi]
            seg = br[int(ini * SR): int(fim * SR)].copy()
            f = int(0.015 * SR)
            seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
            j = int(round((ini + d - a) * SR))
            if j < 0:
                seg, j = seg[-j:], 0
            m = min(len(seg), len(nova) - j)
            if m > 0:
                nova[j:j + m] += seg[:m] * ganho
        trecho = fundo + nova
        x = int(0.04 * SR)
        r = np.linspace(0, 1, x)[:, None]
        if i0 > 0:
            trecho[:x] = audio[i0:i0 + x] * (1 - r) + trecho[:x] * r
        if i1 < len(audio):
            trecho[-x:] = trecho[-x:] * (1 - r) + audio[i1 - x:i1] * r
        novo[i0:i1] = trecho
        print(f"  {fid}: janela {a:.2f}-{b:.2f} s, {len(grupos)} frase(s), desloc {', '.join(f'{v:+.2f}' for v in ds)} s, "
              f"ganho {20 * np.log10(ganho):+.1f} dB, boca: média {np.mean(erros) * 1000:.0f} ms, pior {max(erros) * 1000:.0f} ms")
    sf.write(str(tmp / "n.wav"), np.clip(novo, -1, 1).astype(np.float32), SR, subtype="PCM_24")
    dst = TAKES / f"{take}_seedance_2.5_fala.mp4"
    ff("-i", src, "-i", tmp / "n.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", dst)
    # cache de transcrição: as palavras ficam onde a boca as diz (a legenda usa o texto do roteiro)
    shutil.copy(STT / f"{src.stem}.json", STT / f"{dst.stem}.json")
    # prévia: o trecho antes e depois, em sequência
    a = min(w[1][0] for w in cfg["falas"]); b = max(w[1][1] for w in cfg["falas"])
    prev = BASE / "render" / f"previa_fala_{take}.mp4"
    ff("-ss", a, "-to", b, "-i", src, "-ss", a, "-to", b, "-i", dst, "-filter_complex",
       "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20",
       "-c:a", "aac", "-b:a", "256k", prev)
    print(f"  prévia (antes | depois): {prev}")
    if "--so-previa" not in sys.argv:
        ef = BASE / "seedance" / "escolha.json"
        esc = json.loads(ef.read_text(encoding="utf-8"))
        esc.setdefault(cfg["filme"], {})["arq"] = dst.name
        ef.write_text(json.dumps(esc, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    so = [x for a in sys.argv[1:] if not a.startswith("--") for x in a.split(",")]
    for t in so or list(REMENDOS):
        remendar(t)
