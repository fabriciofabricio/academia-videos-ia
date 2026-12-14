"""ia13 · CTA (§7c): narração em off da Clara sobre recapitulação, telas do app, r01/r02, oferta e frase final.
Chamado pelo montar13.py: montar(pos_no_filme) -> (video.mp4, audio.wav, duração, palavras p/ legenda, sobreposições)
Cada corte cai numa palavra da narração (palavras.json).
"""
import json, subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import pos_telas as PT
import tela_app as TA
import telas13 as T13
import montar13 as M

BASE = M.BASE
SEG, OV, R, FPS, W, H = M.SEG, M.OV, M.R, M.FPS, M.W, M.H
PAL = M.PAL
DUR = {f"cta_0{i}": M.dur(BASE / "audio" / "falas" / f"cta_0{i}.wav") for i in range(1, 6)}
INI = {}
_t = 0.4
for i in range(1, 6):
    INI[f"cta_0{i}"] = _t
    _t += DUR[f"cta_0{i}"] + 0.5
FIM_NARR = _t - 0.5
TOTAL = FIM_NARR + 2.6          # + cartela do logo


def w(f, i):
    return INI[f] + PAL[f][i]["ini"]


# instante real (s, no take JÁ cortado pelas partes) escolhido olhando a folha do take gerado:
# o Seedance não corta onde o plano previa, então o CTA usa estes quando existem
REAL = {
    ("h01", 2): 4.3,    # h01b R3 (bruto 5.4-9.0): close da Paloma torcendo o nariz
    ("h03", 5): 14.45,  # h03 R5 (14.4-16.9): close da Clara chorando
    ("t05", 1): 0.4,    # t05 R1 (0-3.0): sala de espera rosa com as pacientes iguais
    ("t04", 3): 7.1,    # t04 R3 (bruto 5.7-10.1, depois do celular desacelerado): Clara de pijama, olhar vazio
}


def plano(tid, n, desloc=0.0):
    if (tid, n) in REAL:
        return REAL[(tid, n)]
    a, _ = M.corte(tid)
    return M.FILME[tid]["planos"][n - 1]["ini"] - a + desloc


# (fim do trecho, fonte). fonte = ("take", id, plano, deslocamento) | ("tela", nome) | ("fundo", id, plano)
def roteiro():
    c1, c2, c3 = "cta_01", "cta_02", "cta_03"
    return [
        (w(c1, 7) - 0.1, ("take", "t04", 3, 0.0)),
        (w(c1, 12) - 0.1, ("take", "h01", 2, 0.3)),
        (w(c1, 21) - 0.1, ("take", "t05", 1, 0.4)),
        (w(c1, 34) - 0.1, ("take", "h03", 5, 0.0)),
        (w(c1, 45) - 0.1, ("take", "v02", 1, 0.2)),
        (INI[c2], ("take", "r01", 2, 0.2)),
        (w(c2, 12) - 0.1, ("take", "t06", 5, 0.6)),
        (w(c2, 20) - 0.1, ("take", "c01", 4, 0.0)),
        (INI[c3], ("take", "c02", 3, 0.6)),
        (w(c3, 6) - 0.1, ("take", "r01", 1, 0.2)),
        (w(c3, 10) - 0.1, ("take", "v01", 2, 0.4)),
        (w(c3, 23) - 0.1, ("tela", "analise_clara")),
        (w(c3, 28) - 0.1, ("tela", "protocolo_clara")),
        (w(c3, 29) - 0.05, ("take", "v02", 4, 0.6)),
        (w(c3, 30) - 0.05, ("take", "v03", 3, 1.6)),
        (w(c3, 32) - 0.05, ("take", "v03", 1, 0.8)),
        (w(c3, 33) - 0.1, ("take", "c01", 5, 0.4)),
        (INI["cta_04"], ("take", "r02", 2, 0.0)),
        (INI["cta_04"] + 7.0, ("fundo", "r02", 1)),
        (INI["cta_05"], ("fundo", "r01", 3)),
        (TOTAL, ("escuro", "c03", 4)),
    ]


def tela_analise_clara(w_, h_, p):
    TA.FOTO = "CLARA_ANTES"
    return TA.tela_analise(w_, h_, p)


def render_tela(nome, d, saida):
    func = tela_analise_clara if nome == "analise_clara" else T13.TELAS[nome]
    n = int(round(d * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        p = round(min(1.0, i / max(1, n - 1)), 2)
        if p not in cache:
            # o app ocupa a tela de um celular centralizado sobre fundo grafite
            tela = PT.redondo(func(740, 1600, p).convert("RGBA"), 54)
            fundo = Image.new("RGB", (W, H), (22, 30, 28))
            fundo.paste(tela, ((W - 740) // 2, 250), tela)
            cache[p] = fundo
        ff.stdin.write(cache[p].tobytes())
    ff.stdin.close(); ff.wait()


def montar(pos_filme):
    fontes = {}
    for _, f in roteiro():
        if f[0] != "tela" and f[1] not in fontes:
            r = M.preparar_take(f[1])
            fontes[f[1]] = r[0] if r else None
    partes, t0 = [], 0.0
    for k, (fim, fonte) in enumerate(roteiro()):
        d = round(fim - t0, 3)
        out = SEG / f"cta_{k:02d}.mp4"
        if fonte[0] == "tela":
            render_tela(fonte[1], d, out)
        else:
            tid, n = fonte[1], fonte[2]
            src = fontes.get(tid)
            if src is None:
                print(f"  CTA: falta o take {tid}; uso tela escura"); src = next(v for v in fontes.values() if v)
            ini = plano(tid, n, fonte[3] if fonte[0] == "take" else 0.0)
            vf = f"fps={FPS},setsar=1"
            if fonte[0] == "fundo":
                vf += ",gblur=sigma=18,eq=brightness=-0.12:saturation=0.85"
            if fonte[0] == "escuro":
                vf += ",gblur=sigma=10,eq=brightness=-0.32:saturation=0.7"
            disp = M.dur(src) - ini
            loop = ["-stream_loop", "-1"] if disp < d else []
            M.run(*loop, "-ss", f"{max(0, ini):.3f}", "-i", src, "-t", f"{d:.3f}", "-vf", vf, "-an", "-c:v", "libx264",
                  "-crf", "14", "-pix_fmt", "yuv420p", out)
        partes.append(out)
        t0 = fim
    lista = R / "lista_cta.txt"
    lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
    video = SEG / "cta.mp4"
    M.run("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", video)
    # áudio: narração + trilha (ElevenLabs Music) baixinha, sobe no fim
    ins, fil = [], []
    for i in range(1, 6):
        f = f"cta_0{i}"
        ins += ["-i", BASE / "audio" / "falas" / f"{f}.wav"]
        ms = int(INI[f] * 1000)
        fil.append(f"[{i - 1}]loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[n{i}]")
    ins += ["-i", BASE / "audio" / "musica" / "cta.mp3"]
    fil.append(f"[5]atrim=0:{TOTAL:.2f},aresample=48000,aformat=channel_layouts=stereo,volume=0.16,"
               f"afade=t=in:d=1.2,afade=t=out:st={TOTAL - 1.6:.2f}:d=1.6[mus]")
    fil.append("".join(f"[n{i}]" for i in range(1, 6)) + "amix=inputs=5:normalize=0[narr]")
    fil.append("[narr]asplit[narr1][narr2];[mus][narr2]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[duck];"
               f"[narr1][duck]amix=inputs=2:normalize=0,atrim=0:{TOTAL:.2f},apad=whole_dur={TOTAL:.2f}[o]")
    audio = SEG / "cta.wav"
    M.run(*ins, "-filter_complex", ";".join(fil), "-map", "[o]", audio)
    # legenda da narração
    pal = []
    for i in range(1, 6):
        f = f"cta_0{i}"
        pal += [{"t": x["t"], "a": pos_filme + INI[f] + x["ini"], "b": pos_filme + INI[f] + x["fim"]} for x in PAL[f]]
    # sobreposições
    ovs = []
    c3, c4, c5 = INI["cta_03"], INI["cta_04"], INI["cta_05"]
    # chips empilhados no topo: entram com a narração e ficam até o fim do plano (protocolo)
    fim_chips = w("cta_03", 28) - 0.1
    chips = [("6 fotos pelo celular", w("cta_03", 6)), ("Especialistas reais", w("cta_03", 11)),
             ("160+ marcadores do rosto", w("cta_03", 16))]
    for k, (txt, t) in enumerate(chips):
        dd = fim_chips - (t - 0.05)

        def f(tt, txt=txt, dd=dd, k=k):
            c = PT.chip(txt, escuro=False, check=True, tam=40)
            a = PT.saida(tt / 0.3) * (1 - PT.suave((tt - (dd - 0.25)) / 0.25))
            c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
            return M.tela_cheia(c, 30 + k * 72 + int((1 - a) * 16))
        ovs.append((pos_filme + t - 0.05, M.render_ov(f"chip_{k}", int(dd * FPS), f)))
    t_ag = w("cta_03", 33) - 0.05
    dd_ag = INI["cta_04"] - t_ag - 0.1

    def f_ag(tt):
        c = PT.chip("Sem agulha · sem cirurgia", escuro=True, check=True, tam=48)
        a = PT.saida(tt / 0.3) * (1 - PT.suave((tt - (dd_ag - 0.25)) / 0.25))
        c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
        return M.tela_cheia(c, 260 + int((1 - a) * 16))
    ovs.append((pos_filme + t_ag, M.render_ov("chip_agulha", int(dd_ag * FPS), f_ag)))
    d4 = INI["cta_05"] - c4

    def oferta(tt):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        c = PT.cartao_oferta(tt)
        a = PT.saida(tt / 0.35)
        s, pad = PT.sombra(c)
        s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(s, ((W - s.width) // 2, 420 + int((1 - a) * 50)))
        if tt > PAL["cta_04"][19]["ini"]:
            sl = PT.seta_link(tt - PAL["cta_04"][19]["ini"])
            im.alpha_composite(sl, (0, 1300))
        return im
    ovs.append((pos_filme + c4, M.render_ov("oferta", int(d4 * FPS), oferta)))
    dfim = TOTAL - c5

    def final(tt):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        im.alpha_composite(frase13(tt, DUR["cta_05"] + 0.4), (0, 560))
        if tt > DUR["cta_05"] + 0.3:
            im.alpha_composite(PT.cartela_fim(tt - DUR["cta_05"] - 0.3), (0, 560))
        return im
    ovs.append((pos_filme + c5, M.render_ov("final", int(dfim * FPS), final)))
    return video, audio, TOTAL, pal, ovs


def frase13(t, dur):
    """'Antes de mudar o teu rosto, conhece ele.' palavra por palavra, no tempo da narração."""
    im = Image.new("RGBA", (W, 600), (0, 0, 0, 0))
    ws = PAL["cta_05"]
    linhas = [ws[:3], ws[3:6], ws[6:]]
    f = PT.F(104, "Bold", True)
    sai = 1 - PT.suave((t - (dur - 0.35)) / 0.35)
    for li, ln in enumerate(linhas):
        txt = " ".join(x["t"] for x in ln)
        x = (W - PT.largura(txt, f)) / 2
        for p in ln:
            a = PT.saida((t - p["ini"] + 0.05) / 0.25) * sai
            if a > 0:
                cor = (255, 214, 0) if p["t"].startswith("conhece") or p["t"].startswith("ele") else (255, 255, 255)
                lay = Image.new("RGBA", (int(PT.largura(p["t"], f)) + 20, 140), (0, 0, 0, 0))
                PT.escrever(lay, (0, 0), p["t"], f, cor)
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
                im.alpha_composite(lay, (int(x), 40 + li * 150 + int((1 - a) * 24)))
            x += PT.largura(p["t"] + " ", f)
    return im
