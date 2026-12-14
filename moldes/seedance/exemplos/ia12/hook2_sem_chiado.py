"""Hook 2 SÓ com vozes e efeitos DIRETO do ElevenLabs, sem chiado (12/12, pedido do usuário).

O chiado agudo do arquivo de 12:17 vinha da voz ESTICADA palavra por palavra (rubberband no alinhar_guia_hook2.py):
o esticamento deixa um "chiado" metálico no agudo da fala inteira. Aqui nada é esticado nem tratado:
  - voz = a gravação BRUTA do ElevenLabs de cada fala (audio/falas/<id>_bruto.mp3), inteira, só posta no lugar:
    deslocamento único por fala = mediana dos desvios das palavras casadas (scribe da gravação x scribe do take);
    nível igual ao da voz do take naquele trecho. O relatório mostra o desvio de boca de cada fala;
  - efeitos = os sons do ElevenLabs (sound-generation, audio/sfx) já encaixados pelo limpar_hook2.py
    (audio/limpo/<take>.wav menos a voz), sem filtro;
  - nada do áudio do take, nada de ambiente, nada de trilha.
Monta no MESMO tempo do pos.py (segmentos e fades dele), põe o msg_sent do "joguei no grupo", iguala o nível ao do
arquivo entregue e grava a prévia em entregas/ (vídeo copiado do entregue). Não altera pos.py nem limpar_hook2.py.

uso: python ia12/ferramentas/hook2_sem_chiado.py
"""
import difflib, json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import correlate

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos as P  # noqa: E402  (só funções; o main dele não roda)
import regravar_hook2 as RG  # noqa: E402

IA = Path(__file__).resolve().parents[1]
RAIZ = IA.parents[1]  # raiz do repositório
LIMPO = IA / "audio" / "limpo"
FALAS = IA / "audio" / "falas"
CORTES = {"h2_t03": [P.CORTE_H2T03]}   # o mesmo pulo do pos.py/montar.py (10,39 -> 10,94)
SOBRA = 0.4
PAUSA = 0.12   # s de silêncio na gravação que separam duas frases
OUT = IA / "audio" / "limpo_v2"
SR = 48000
TAKES = ["h2_t01", "h2_t02", "h2_t03"]
ENTREGUE = RAIZ / "entregas" / "2026-12-12_faciality-hook2-vozes-regravadas_sem-trilha_ia12.mp4"
SAIDA = RAIZ / "entregas" / "2026-12-12_faciality-hook2-sem-chiado_PARA-APROVAR_ia12.mp4"


def ler(p):
    a, sr = sf.read(p, dtype="float64", always_2d=True)
    assert sr == SR, (p, sr)
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def palavras(arq):
    return [w for w in json.loads(Path(arq).read_text(encoding="utf-8"))["words"] if w.get("type") == "word"]


def desloc_bruto(fid):
    """Onde a gravação tratada (falas/<id>.wav, que tem o scribe) começa dentro da bruta: correlação de envelope."""
    w, b = P.ler_audio(FALAS / f"{fid}.wav").mean(1), P.ler_audio(FALAS / f"{fid}_bruto.mp3").mean(1)
    def env(x):
        x = np.abs(x); n = len(x) // 240
        return x[: n * 240].reshape(n, 240).mean(1)
    ew, eb = env(w), env(b)
    c = correlate(eb - eb.mean(), ew - ew.mean(), "full")
    return (int(c.argmax()) - (len(ew) - 1)) * 240 / SR      # t_bruta = t_wav + isto


def voz_direta(t, n, ref):
    """Cada gravação bruta é partida nas PAUSAS (no meio do silêncio entre frases, >= PAUSA s) e cada frase vai para
    onde a boca a diz (deslocamento único por frase, mediana das palavras casadas). Nada é esticado: o som é o do
    ElevenLabs. Corte de montagem dentro da fala: a frase depois dele entra inteira, o antes fica mudo."""
    rot = json.loads((IA / "roteiro.json").read_text(encoding="utf-8"))
    tw = palavras(LIMPO / f"{t}_scribe.json")
    voz = np.zeros((n, 2))
    for fid, papel, a, b, txt in RG.janelas(t, tw, rot):
        gw = palavras(LIMPO / f"guia_{fid}_scribe.json")
        dw = desloc_bruto(fid)
        for w in gw:
            w["s"], w["e"] = w["start"] + dw, w["end"] + dw      # tempo na gravação bruta
        jan = [w for w in tw if a - 0.05 <= w["start"] <= b + 0.05]
        corte = [c1 for c0, c1 in CORTES.get(t, []) if any(c0 <= w["start"] < c1 for w in jan)]
        cut = max(corte) if corte else None
        if cut:
            jan = [w for w in jan if w["start"] >= cut]
        ng, nt = [RG.norm(w["text"]) for w in gw], [RG.norm(w["text"]) for w in jan]
        casa = {}   # índice da palavra da gravação -> início no take (casado do fim: "pô" repetido)
        for i, j, k in difflib.SequenceMatcher(None, ng[::-1], nt[::-1], autojunk=False).get_matching_blocks():
            for q in range(k):
                casa[len(ng) - 1 - (i + q)] = jan[len(nt) - 1 - (j + q)]["start"]
        # frases: grupos de palavras separados por pausa
        grupos, g = [], [0]
        for i in range(1, len(gw)):
            if gw[i]["s"] - gw[i - 1]["e"] >= PAUSA:
                grupos.append(g); g = []
            g.append(i)
        grupos.append(g)
        d_tudo = float(np.median([casa[i] - gw[i]["s"] for i in casa]))
        br = P.ler_audio(FALAS / f"{fid}_bruto.mp3").astype(np.float64)
        # nível: o da voz do take no trecho da fala
        i0, i1 = int(max(0, cut or a) * SR), int(min(n / SR, b) * SR)
        g0, g1 = int(max(0, gw[0]["s"]) * SR), int(gw[-1]["e"] * SR)
        ganho = np.sqrt((ref[i0:i1] ** 2).mean() + 1e-20) / np.sqrt((br[g0:g1] ** 2).mean() + 1e-20)
        erros, ds = [], []
        for gi, g in enumerate(grupos):
            ks = [i for i in g if i in casa]
            d = float(np.median([casa[i] - gw[i]["s"] for i in ks])) if ks else d_tudo
            if cut and ks and casa[ks[0]] >= cut:
                d = max(d, cut + 0.04 - gw[g[0]]["s"]) if gw[g[0]]["s"] + d < cut + 0.04 else d
            if gi > 0:   # nunca encavala: a frase só começa 30 ms depois que a anterior terminou
                gap = gw[g[0]]["s"] - gw[grupos[gi - 1][-1]]["e"]
                d = max(d, ds[-1] - gap + 0.03)
            ds.append(d)
            erros += [abs(casa[i] - (gw[i]["s"] + d)) for i in ks]
            # trecho da gravação: do meio da pausa anterior ao meio da pausa seguinte
            ini = 0.0 if gi == 0 else (gw[grupos[gi - 1][-1]]["e"] + gw[g[0]]["s"]) / 2
            fim = len(br) / SR if gi == len(grupos) - 1 else (gw[g[-1]]["e"] + gw[grupos[gi + 1][0]]["s"]) / 2
            seg = br[int(ini * SR): int(fim * SR)].copy()
            f = int(0.015 * SR)
            if gi > 0:
                seg[:f] *= np.linspace(0, 1, f)[:, None]
            if gi < len(grupos) - 1:
                seg[-f:] *= np.linspace(1, 0, f)[:, None]
            j = int(round((ini + d) * SR))
            if cut:   # mudo até o fim do corte
                z = int(cut * SR) - j
                if z > 0:
                    seg[:z] = 0
                    seg[z:z + int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None][: len(seg[z:z + int(0.02 * SR)])]
            if j < 0:
                seg, j = seg[-j:], 0
            m = min(len(seg), n - j)
            if m > 0:
                voz[j:j + m] += seg[:m] * ganho
        print(f"  {fid:10s} {papel:8s} no take {a:5.2f}-{b:5.2f}s  {len(grupos)} frase(s), desloc "
              f"{', '.join(f'{x:+.2f}' for x in ds)} s  ganho {20 * np.log10(ganho):+5.1f} dB  "
              f"boca: média {np.mean(erros) * 1000:4.0f} ms, pior {max(erros) * 1000:4.0f} ms ({len(erros)} palavras)")
    return voz


def refazer(t):
    guia = ler(LIMPO / f"{t}_voz_guia.wav")
    tudo = ler(LIMPO / f"{t}.wav")
    n = min(len(guia), len(tudo))
    efeitos = tudo[:n] - guia[:n]
    print(t)
    voz = voz_direta(t, n, guia[:n])
    OUT.mkdir(parents=True, exist_ok=True)
    sf.write(OUT / f"{t}.wav", (voz + efeitos).astype(np.float32), SR, subtype="FLOAT")
    sf.write(OUT / f"{t}_voz.wav", voz.astype(np.float32), SR, subtype="FLOAT")
    sf.write(OUT / f"{t}_efeitos.wav", efeitos.astype(np.float32), SR, subtype="FLOAT")


def montar(pasta):
    segs = [s for s in P.segmentos() if s["take"].startswith("h2_")]
    fim = segs[-1]["novo"] + segs[-1]["dv"]
    out = np.zeros((int(round(fim * SR)) + SR, 2), np.float32)
    for s in segs:
        nome = Path(s['arq']).name.split('_seedance')[0]
        if pasta == LIMPO:
            P.somar(out, P.fades(P.ler_audio(pasta / f"{nome}.wav", s["q0"], s["dv"])), s["novo"])
            continue
        P.somar(out, P.fades(P.ler_audio(pasta / f"{nome}_efeitos.wav", s["q0"], s["dv"])), s["novo"])
        # voz: a palavra que passa do fim do plano termina por cima do começo do próximo (até 0,4 s), sem ser cortada
        v = P.ler_audio(pasta / f"{nome}_voz.wav", s["q0"], s["dv"] + SOBRA).copy()
        f = int(0.012 * SR)
        v[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
        k = int(s["dv"] * SR)
        cauda = v[k:]
        cauda *= np.linspace(1, 0, len(cauda), dtype=np.float32)[:, None] ** 0.5
        P.somar(out, v, s["novo"])
    P.somar(out, P.sfx("msg_sent"), P.novo(34.72), P.db(-8))   # "já joguei o vídeo no grupo" (eventos do pos)
    return out[: int(round(fim * SR))]


def main():
    for t in TAKES:
        refazer(t)
    velho, novo_ = montar(LIMPO), montar(OUT)
    ent = P.ler_audio(ENTREGUE, 0.0, len(velho) / SR)
    n = min(len(ent), len(velho))
    g = float(np.sqrt((ent[:n] ** 2).sum() / ((velho[:n] ** 2).sum() + 1e-20)))   # ganho que o loudnorm do pos deu
    print(f"ganho do entregue: {20 * np.log10(g):+.1f} dB; conferência (correlação velho x entregue): "
          f"{float((ent[:n, 0] * velho[:n, 0]).sum() / np.sqrt((ent[:n, 0] ** 2).sum() * (velho[:n, 0] ** 2).sum())):.3f}")
    a = novo_ * g
    pico = np.abs(a).max()
    if pico > 10 ** (-1.5 / 20):
        a *= 10 ** (-1.5 / 20) / pico
    wav = OUT / "hook2_sem_chiado.wav"
    sf.write(wav, a.astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ENTREGUE), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(SAIDA)], check=True)
    print(f"pronto: {SAIDA}")


if __name__ == "__main__":
    main()
