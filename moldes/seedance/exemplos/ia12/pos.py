"""ia12 · pós-produção do filme completo com o hook 2 (12/12/2026).
Parte do corte cru que o montar.py deixa em render/ (video_seco.mp4, seg/, linha_do_tempo.json, scribe_fala.json)
e entrega o filme pronto:
  1. áudio refeito trecho a trecho com a duração REAL de cada vídeo (o montar.py arredonda cada vídeo para cima em
     quadros inteiros e o áudio não: a imagem ia atrasando até 0,9 s no fim);
  2. narração do t04 inteira (o corte em 8,8 s engolia "...98 visualizações no grupo dos amigos");
  3. telas verdes trocadas com rastreio quadro a quadro (t08, t09, v01, t11, CTA), sem verde vazado;
  4. notificações, print do grupo, câmera em pt-BR no t07, fotos do t09, cartelas de semana, gráficos do CTA,
     cartela da oferta, frase final e cartela de fim;
  5. efeitos sonoros, trilha por ato com ducking, legenda refeita no tempo novo, loudness -14 LUFS.
    python ia12/ferramentas/pos.py --rastrear      (só o rastreio das telas verdes + quadros de conferência)
    python ia12/ferramentas/pos.py --quadros 57,146,299   (quadros de conferência já compostos, sem render)
    python ia12/ferramentas/pos.py                 (tudo: áudio, legenda, vídeo final)
    python ia12/ferramentas/pos.py --de 140 --ate 160   (prévia de um trecho)
"""
import json, re, subprocess, sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import requests
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_telas as PT  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
RAIZ = BASE.parents[1]  # raiz do repositório (projetos/<nome>/ -> raiz)
R = BASE / "render"
SEG = R / "seg"
POS = R / "pos"
TAKES = BASE / "seedance" / "takes"
SFX = BASE / "audio" / "sfx"
TRI = BASE / "audio" / "trilha"
V_SECO = R / "video_seco.mp4"
W, H, FPS, SR = 1080, 1920, 30, 48000
SAIDA = RAIZ / "entregas" / "2026-12-14_faciality-caridade-completo-hook2-pos_v10_com-trilha_ia12.mp4"
SAIDA_SEM = RAIZ / "entregas" / "2026-12-14_faciality-caridade-completo-hook2-pos_v10_sem-trilha_ia12.mp4"
ARG = sys.argv[1:]
# 14/12 (pedido do usuário): padrão = o áudio ORIGINAL de cada take gerado, sem alterar nada (sem efeitos, sem trilha, sem
# ambiente de carro no t04, sem fades, sem loudness). O mix antigo (efeitos + trilha + -14 LUFS) só com --com-trilha.
AUDIO_PURO = "--com-trilha" not in ARG


def opt(nome, padrao=None):
    return ARG[ARG.index(nome) + 1] if nome in ARG else padrao


def run(*a, **kw):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True, **kw)


def dur(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout)


# ====================================================================== 1. linha do tempo real
TAKE = {"h2_t01": "h2_t01", "h2_t02": "h2_t02", "h2_t03": "h2_t03", "t04": "t04", "t04b": "t04b", "t05": "t05", "t06": "t06f",
        "t07": "t07g", "t08": "t08d", "t09": "t09d", "v01": "v01e", "v02": "v02b", "v03": "v03c", "v04": "v04d", "v05": "v05",
        "v06": "v06b", "t11": "t11b", "t12": "t12g", "t13": "t13e", "t14": "t14d"}   # os takes do corte cru de 12/12 01:23
INICIO = {"h2_t01": 2.22, "h2_t02": 0.85, "h2_t03": 0.00}
CORTE_H2T03 = (10.39, 10.94)


# 12/12 (2): os tempos fixos desta pós foram medidos no corte de 12/12 01:23. Esta tabela (segmentos daquele corte:
# take, início no vídeo, duração no vídeo, início na linha crua, duração na linha crua) leva cada tempo para o corte atual
# pelo take em que ele cai (VV: tempo de vídeo; VL: tempo da linha crua, que depois passa por novo()).
SEG_ANTIGO = [("h2_t01", 0.000, 16.633, 0.000, 16.630), ("h2_t02", 16.633, 16.133, 16.630, 16.100),
              ("h2_t03", 32.767, 10.433, 32.730, 10.390), ("h2_t03", 43.200, 8.400, 43.120, 8.410),
              ("t04", 51.600, 8.800, 51.530, 8.800), ("t04b", 60.400, 21.400, 60.330, 21.380),
              ("t05", 81.800, 13.400, 81.710, 13.380), ("t06", 95.200, 19.933, 95.090, 19.914),
              ("t07", 115.133, 20.933, 115.004, 20.906), ("t08", 136.067, 27.400, 135.910, 27.364),
              ("t09", 163.467, 14.400, 163.274, 14.372), ("v01", 177.867, 26.400, 177.646, 26.372),
              ("v02", 204.267, 14.400, 204.018, 14.372), ("v03", 218.667, 18.400, 218.390, 18.372),
              ("v04", 237.067, 21.400, 236.762, 21.380), ("v05", 258.467, 10.400, 258.142, 10.372),
              ("v06", 268.867, 25.400, 268.514, 25.380), ("t11", 294.267, 11.400, 293.894, 11.364),
              ("t12", 305.667, 15.400, 305.258, 15.364), ("t13", 321.067, 22.400, 320.622, 22.372),
              ("t14", 343.467, 18.400, 342.994, 18.372), ("cta", 361.867, 65.000, 361.366, 64.600)]


def _achar(t, col):
    k = {}
    for tk, nv, dv, vl, vd in SEG_ANTIGO:
        i = k.get(tk, 0)
        k[tk] = i + 1
        a, d = (nv, dv) if col == "v" else (vl, vd)
        if a - 1e-6 <= t < a + d + 1e-6:
            return tk, i, t - a
    raise ValueError(t)


def VV(t):
    """tempo de vídeo do corte de 12/12 01:23 -> tempo de vídeo do corte atual (mesmo ponto dentro do take)."""
    tk, i, d = _achar(t, "v")
    return ini(tk, i) + d


def VL(t):
    """tempo da linha crua do corte de 12/12 01:23 -> tempo da linha crua atual (para passar por novo())."""
    tk, i, d = _achar(t, "l")
    return [s for s in segmentos() if s["take"] == tk][i]["velho"] + d


# t09e (12/12 (2)): telas verdes medidas no take (verde 7,90-9,60 no plano 3; plano 5 começa em 12,08), "Tão feio..." do
# vídeo no celular aos 8,34 s do take, e as 3 fotos do plano 1 (flash de frente 0,9 s; um perfil ~2,1; o outro ~3,4; corte 4,05)
T09A, T09B, T09_FALA = (7.88, 9.62), (12.08, 13.00), 8.38
T09_FOTOS, T09_FOTOS_FIM = (0.9, 1.7, 3.4), 4.0


def arq_take(gerado):
    for p in (TAKES / f"{gerado}_seedance_2.5_draft.mp4", TAKES / "_arquivo" / f"{gerado}_seedance_2.5_draft.mp4"):
        if p.exists():
            return p
    raise FileNotFoundError(gerado)


@lru_cache(None)
def segmentos():
    lin = {x["take"]: x for x in json.loads((R / "linha_do_tempo.json").read_text(encoding="utf-8"))}
    vids = [Path(l.strip()[6:-1]) for l in (SEG / "videos.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    segs, novo = [], 0.0
    cta = None
    for v in vids:
        nome = v.stem[:-len("_video")]
        dv = dur(v)
        if "_rc_cta_" in nome:
            if cta is None:
                cta = {"take": "cta", "arq": None, "q0": 0.0, "dv": 0.0, "novo": novo, "velho": lin["cta"]["ini"],
                       "vdur": lin["cta"]["fim"] - lin["cta"]["ini"]}
                segs.append(cta)
            cta["dv"] += dv
            novo += dv
            continue
        m = re.match(r"(.+?)(?:_(\d))?$", nome)
        t, k = m.group(1), m.group(2)
        x = lin[t]
        if x.get("pedacos"):   # 14/12: SEMPRE os pedaços do montar (o INICIO daqui estava velho: h2_t01 2,22 x 4,25, v03z 0 x 11,22 -> som fora de sincronia)
            q0, velho, vdur = x["pedacos"][int(k) if k is not None else 0]
        elif k == "1":
            q0, velho, vdur = CORTE_H2T03[1], x["ini"] + CORTE_H2T03[0] - INICIO.get(t, 0), x["fim"] - (x["ini"] + CORTE_H2T03[0] - INICIO.get(t, 0))
        elif k == "0":
            q0, velho, vdur = INICIO.get(t, 0.0), x["ini"], CORTE_H2T03[0] - INICIO.get(t, 0.0)
        else:
            q0, velho, vdur = INICIO.get(t, 0.0), x["ini"], x["fim"] - x["ini"]
        segs.append({"take": t, "arq": Path(x["arq"]) if x.get("arq") else arq_take(TAKE[t]), "q0": q0, "dv": dv, "novo": novo, "velho": velho, "vdur": vdur})
        novo += dv
    return segs


def novo(t_velho):
    """tempo na linha antiga (áudio do corte cru / scribe_fala.json) -> tempo no vídeo."""
    for s in segmentos():
        if s["velho"] - 1e-6 <= t_velho < s["velho"] + s["vdur"] + 1e-6:
            return s["novo"] + (t_velho - s["velho"])
    s = segmentos()[-1]
    return s["novo"] + (t_velho - s["velho"])


def ini(take, k=0):
    return [s for s in segmentos() if s["take"] == take][k]["novo"]


# ====================================================================== 2. áudio
def ler_audio(arq, ss=0.0, d=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-i", str(arq)]
    if d:
        cmd += ["-t", f"{d:.4f}"]
    cmd += ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    if d:
        n = int(round(d * SR))
        a = a[:n] if len(a) >= n else np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    return a


def fades(a, ms=12):
    n = min(len(a) // 2, int(SR * ms / 1000))
    if n:
        r = np.linspace(0, 1, n, dtype=np.float32)[:, None]
        a[:n] *= r
        a[-n:] *= r[::-1]
    return a


def somar(dst, src, t, ganho=1.0):
    i = int(round(t * SR))
    if i < 0:
        src, i = src[-i:], 0
    j = min(len(dst), i + len(src))
    if j > i:
        dst[i:j] += src[: j - i] * ganho


T04_NARR = (0.76, 8.31, 0.76)   # trecho da narração no take t04c (s) e onde entra no plano (no t04 antigo: 5,20-12,75 -> 0,45)
T04_98 = 5.70                    # "98" na narração do t04c (no t04 antigo: 10,22)


# 14/12: som do take com UMA palavra trocada (o Seedance falou "turpa"; vem o "turma" da guia), trocar_palavra_t08g.py
AUDIO_TROCA = {"t08g_seedance_2.5.mp4": BASE / "audio" / "correcoes" / "t08g_audio.wav"}
LEG_CORRIGE = {"turpa": "turma"}


def som_take(arq):
    t = AUDIO_TROCA.get(Path(arq).name)
    return t if t and t.exists() else arq


def audio_cena():
    segs = segmentos()
    total = segs[-1]["novo"] + segs[-1]["dv"]
    out = np.zeros((int(round(total * SR)) + SR, 2), np.float32)
    for s in segs:
        if s["take"] == "cta":
            a = ler_audio(SEG / "cta_audio.wav")
            a = a[: int(s["dv"] * SR)]
            somar(out, a if AUDIO_PURO else fades(a), s["novo"])
            continue
        if AUDIO_PURO:   # o som do take, do mesmo quadro em que a imagem começa, com a mesma duração
            somar(out, ler_audio(som_take(s["arq"]), s["q0"], s["dv"]), s["novo"])
            continue
        if s["take"] == "t04":
            a0, a1, em = T04_NARR
            cama = fades(ler_audio(s["arq"], 0.0, a0))
            somar(out, cama, s["novo"])
            amb = ler_audio(SFX / "amb_carro.mp3", 0.0, s["dv"] - a0 + 0.3)
            r = np.minimum(1, np.linspace(0, 3, len(amb)))[:, None].astype(np.float32)
            somar(out, fades(amb * r), s["novo"] + a0 - 0.3, 0.35)
            narr = fades(ler_audio(s["arq"], a0, a1 - a0), 40)
            somar(out, narr[: int((s["dv"] - em) * SR)], s["novo"] + em)
            continue
        # hook 2: áudio sem o chiado (voz isolada + efeitos refeitos + ambiente), do limpar_hook2.py; mesmo tempo do take
        # 12/12 (3), pedido do usuário: áudio BRUTO de todos os takes, com o chiado do original (sem limpo/limpo_v2)
        somar(out, fades(ler_audio(som_take(s["arq"]), s["q0"], s["dv"])), s["novo"])
    return out[: int(round(total * SR))]


@lru_cache(None)
def sfx(nome):
    p = SFX / "pos" / f"{nome}.mp3"
    if not p.exists():
        p = SFX / f"{nome}.mp3"
    a = ler_audio(p)
    pico = np.abs(a).max() or 1.0
    return fades(a / pico * 0.5, 5)   # pico em -6 dB; o ganho de cada uso vem da lista


def db(x):
    return 10 ** (x / 20)


# ====================================================================== 3. eventos (todos em tempo de vídeo)
def eventos():
    """Monta a lista de gráficos e sons. Tempos de fala vêm do scribe (linha antiga) e passam por novo()."""
    E = {"banners": [], "cards": [], "chips": [], "sfx": []}
    t04, t09, t11 = ini("t04"), ini("t09"), ini("t11")
    # --- h2_t03: "já joguei o vídeo no grupo"
    E["bolha"] = (-10.0, -9.0)   # 12/12 (3): notificação "Vídeo 0:47" tirada (pedido do usuário)
    # --- t04 plano 1: notificações do grupo; plano 2: o print do grupo com as 98 visualizações
    grupo = "Turma da Piscina 🏖"
    msgs = [(0.30, "Camila: 🎥 Vídeo"), (1.05, "Bruno: KKKKKKKKKKKKKKK 💀"),
            (1.85, "Bruno: Jantar da turma dia 14/01, 21h, no Lume 🍷"), (2.75, "Camila: o ficante acabado vai pagar? 💀")]
    E["t04_banners"] = [(t04 + a, grupo, b) for a, b in msgs]
    E["t04_banners_fim"] = t04 + 4.00
    E["sfx"] += [(t04 + a, "notif_pop", -12) for a, _ in msgs]
    E["t04_card"] = (t04 + 4.30, t04 + 7.90, t04 + T04_NARR[2] + (T04_98 - T04_NARR[0]))   # entra, sai, "98"
    E["sfx"] += [(t04 + 4.30, "whoosh", -20)]
    # --- t09 plano 1: as 3 fotos da análise
    E["fotos"] = [(t09 + a, txt) for a, txt in zip(T09_FOTOS, ("Foto 1 de 3 · de frente", "Foto 2 de 3 · perfil",
                                                                 "Foto 3 de 3 · outro perfil"))]
    E["fotos_fim"] = t09 + T09_FOTOS_FIM
    # --- v03: 12/12 (4) lembrete de postura TIRADO do roteiro (os planos do carro saem no montar.CORTES)
    # --- t11: a mensagem da Bia (chega com o som do próprio take)
    E["banners"] += [(t11 + 4.15, t11 + 7.0, "chat", "Bia ❤", PT.MSG_BIA)]
    # --- cartelas de capítulo
    for tk, txt, sub in (("v01", "SEMANA 1", "o corte"), ("v03", "SEMANA 2", "a rotina"), ("v04", "SEMANA 3", "o trabalho"),
                         ("v05", "SEMANA 4", "o reencontro"), ("t11", "UM MÊS DEPOIS", "a noite do jantar")):
        a = ini(tk) + 0.12
        E["cards"].append((a, 2.3, txt, sub))
        E["sfx"].append((a, "whoosh", -22))
    # --- CTA: produto (falas do scribe na linha antiga)
    grupoA = [(397.55, "Análise facial Faciality", "logo"), (398.8, "6 fotos pelo celular", "ok"),
              (400.4, "Especialistas reais", "ok"), (402.05, "160+ marcadores do rosto", "ok")]
    grupoB = [(404.75, "Seu protocolo", "logo"), (405.7, "Corte", "ok"), (406.4, "Barba", "ok"),
              (407.0, "Sobrancelha", "ok"), (407.9, "Postura", "ok"), (408.9, "Sem cirurgia", "escuro")]
    E["chipsA"] = ([(novo(VL(a)), t, k) for a, t, k in grupoA], novo(VL(404.55)))
    E["chipsB"] = ([(novo(VL(a)), t, k) for a, t, k in grupoB], novo(VL(410.15)))
    E["sfx"] += [(novo(VL(a)), "ui_tick", -16) for a, _, _ in grupoA + grupoB]
    # --- oferta, frase final, fim
    of0 = novo(VL(410.30))
    E["oferta"] = (of0, novo(VL(419.65)))
    E["seta"] = novo(VL(417.30))
    E["sfx"] += [(of0, "whoosh", -16), (of0 + 1.15, "strike", -12), (of0 + 2.55, "ding_ok", -12),
                 (of0 + 4.1, "ui_tick", -14), (of0 + 5.3, "ui_tick", -14), (novo(VL(417.30)), "notif_pop", -16)]
    E["frase"] = (novo(VL(420.15)), novo(VL(423.35)))
    E["sfx"] += [(novo(VL(422.6)), "impact", -14)]
    E["fim"] = novo(VL(423.35))
    E["sfx"] += [(novo(VL(423.35)), "whoosh", -18)]
    # janelas de legenda: no alto ou sem legenda
    E["leg_topo"] = [(t04 + 4.2, t04 + 8.0)]
    E["leg_fora"] = [(of0 - 0.1, 10_000)]
    return E


# ====================================================================== 4. telas verdes: rastreio
def verdura(fr):
    f = fr.astype(np.int16)
    return f[..., 1] - np.maximum(f[..., 0], f[..., 2])


def _linhas_quad(caixa):
    return [(caixa[i], caixa[(i + 1) % 4]) for i in range(4)]


def _intersec(l1, l2):
    (x1, y1), (x2, y2) = l1
    (x3, y3), (x4, y4) = l2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-6:
        return None
    a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return np.array([(a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d])


def ordenar(q):
    """TL, TR, BR, BL com o 'alto' do celular = lado curto mais alto na imagem."""
    q = np.asarray(q, np.float64)
    c = q.mean(0)
    ang = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0])
    q = q[np.argsort(ang)]                         # sentido horário na imagem (y para baixo)
    lados = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    # o lado curto de cima: entre os dois lados curtos (0/2 ou 1/3), o de menor y médio
    curtos = (0, 2) if lados[0] + lados[2] < lados[1] + lados[3] else (1, 3)
    cima = min(curtos, key=lambda i: (q[i][1] + q[(i + 1) % 4][1]) / 2)
    # no sentido horário, o lado de cima vai de TL para TR
    return np.array([q[cima], q[(cima + 1) % 4], q[(cima + 2) % 4], q[(cima + 3) % 4]])


def nivel_verde(g):
    v = g[g > 40]
    return float(np.percentile(v, 97)) if v.size > 2000 else 0.0


def achar_quad(fr, ant=None):
    g = verdura(fr)
    L = nivel_verde(g)
    if L < 60:
        return None
    m = (g > 0.6 * L).astype(np.uint8)   # o verde vazado nos dedos/rosto fica abaixo de 60 % do verde da tela
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    if st[k, cv2.CC_STAT_AREA] < 2500:
        return None
    comp = (lab == k).astype(np.uint8)
    # a mão pode partir a tela em pedaços: junta os pedaços de verde colados no principal
    viz = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (281, 281)))
    for j in range(1, n):
        if j != k and st[j, cv2.CC_STAT_AREA] > 400 and (viz[lab == j] > 0).any():
            comp |= (lab == j).astype(np.uint8)
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cnt = np.vstack(cnts) if len(cnts) > 1 else cnts[0]
    hull = cv2.convexHull(cnt)
    caixa = cv2.boxPoints(cv2.minAreaRect(hull))
    pts = cnt[:, 0, :].astype(np.float64)
    borda = (pts[:, 0] <= 2) | (pts[:, 0] >= W - 3) | (pts[:, 1] <= 2) | (pts[:, 1] >= H - 3)
    linhas, cortado = [], []
    for a, b in _linhas_quad(caixa):
        v = b - a
        L = np.linalg.norm(v)
        u = v / L
        nrm = np.array([-u[1], u[0]])
        proj = (pts - a) @ u
        dist = np.abs((pts - a) @ nrm)
        sel = (proj > 0.18 * L) & (proj < 0.82 * L) & (dist < max(6, 0.05 * L)) & ~borda
        if sel.sum() >= 12:
            vx, vy, x0, y0 = cv2.fitLine(pts[sel].astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
            linhas.append((np.array([x0, y0]), np.array([x0 + vx * 100, y0 + vy * 100])))
            cortado.append(False)
        else:
            linhas.append((a, b))
            cortado.append(((pts[:, 0] <= 2) | (pts[:, 0] >= W - 3) | (pts[:, 1] <= 2) | (pts[:, 1] >= H - 3)).any())
    q = [_intersec(linhas[i - 1], linhas[i]) for i in range(4)]
    if any(p is None for p in q):
        q = caixa
    q = ordenar(np.array(q))
    area_q = cv2.contourArea(q.astype(np.float32))
    area_h = cv2.contourArea(hull)
    if not (0.85 * area_h < area_q < 1.35 * area_h):
        q = ordenar(caixa)
    # lado cortado pela borda do quadro: mantém as proporções do quadro anterior
    toca = bool(((pts[:, 0] <= 2) | (pts[:, 0] >= W - 3) | (pts[:, 1] <= 2) | (pts[:, 1] >= H - 3)).any())
    if toca and ant is not None:
        la = np.linalg.norm(ant[3] - ant[0])
        lq = np.linalg.norm(q[3] - q[0])
        if lq < 0.97 * la:          # o comprimento encolheu porque saiu do quadro: estica para o lado que saiu
            fora_baixo = max(q[2][1], q[3][1]) >= H - 6 or max(q[2][0], q[3][0]) >= W - 6
            eixo = (q[3] - q[0]) / max(lq, 1)
            if fora_baixo:
                q[2] = q[1] + eixo * la
                q[3] = q[0] + eixo * la
            else:
                q[0] = q[3] - eixo * la
                q[1] = q[2] - eixo * la
    c = q.mean(0)
    return c + (q - c) * 1.015


def suavizar(qs):
    """Média centrada de 5 quadros dentro de cada trecho contínuo (corta onde há salto: troca de plano)."""
    ks = sorted(qs)
    out = {}
    runs, cur = [], []
    for k in ks:
        if cur and (k != cur[-1] + 1 or np.abs(qs[k] - qs[cur[-1]]).max() > 60):
            runs.append(cur)
            cur = []
        cur.append(k)
    if cur:
        runs.append(cur)
    for r in runs:
        arr = np.array([qs[k] for k in r])
        vel = np.abs(np.diff(arr, axis=0)).max(axis=(1, 2)) if len(arr) > 1 else np.zeros(1)
        for i, k in enumerate(r):
            rapido = vel[max(0, i - 1):i + 1].max() > 14 if len(vel) else False
            j0, j1 = (i, i + 1) if rapido else (max(0, i - 2), min(len(arr), i + 3))
            out[k] = arr[j0:j1].mean(0)
    return out


VERDES = [  # nome, t0, t1 (tempo de vídeo, dos cortes detectados), desfoque, ganho
    ("t08", VV(145.04), VV(150.80), 0.8, 0.93),
    ("t09a", ini("t09") + T09A[0], ini("t09") + T09A[1], 1.0, 0.92),   # t09e (12/12 (2)): janelas medidas no take novo
    ("t09b", ini("t09") + T09B[0], ini("t09") + T09B[1], 1.2, 0.92),
    ("v01", VV(201.60), VV(203.10), 0.8, 0.95),
    ("t11", VV(297.90), VV(303.18), 0.9, 0.90),
    ("cta", VV(402.74), VV(404.58), 0.9, 0.94),
]


def ler_video(t0, t1, escala=None):
    n0 = int(round(t0 * FPS))
    vf = ["-vf", f"scale={escala[0]}:{escala[1]}"] if escala else []
    w, h = escala or (W, H)
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(n0 - 0.5) / FPS:.4f}", "-t", f"{t1 - t0:.4f}", "-i", str(V_SECO), *vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)
    return n0, fr


def rastrear():
    POS.mkdir(parents=True, exist_ok=True)
    tudo = {}
    for nome, t0, t1, _, _ in VERDES:
        n0, frs = ler_video(t0, t1)
        qs, ant = {}, None
        for i, fr in enumerate(frs):
            q = achar_quad(fr, ant)
            if q is not None:
                qs[n0 + i] = q
                ant = q
        sq = suavizar(qs)
        ks = sorted(sq)
        for k in range(n0, n0 + len(frs)):          # buracos (mão rápida, borrão): interpola entre vizinhos próximos
            if k in sq or not ks:
                continue
            a = max([x for x in ks if x < k], default=None)
            b = min([x for x in ks if x > k], default=None)
            if a is not None and b is not None and b - a <= 8 and np.abs(sq[a] - sq[b]).max() < 120:
                w = (k - a) / (b - a)
                sq[k] = sq[a] * (1 - w) + sq[b] * w
            elif a is not None and k - a <= 3:
                sq[k] = sq[a]
            elif b is not None and b - k <= 3:
                sq[k] = sq[b]
        tudo[nome] = {str(k): v.round(2).tolist() for k, v in sq.items()}
        print(f"{nome}: {len(frs)} quadros, tela em {len(sq)}", flush=True)
        # conferência: 3 quadros com o quadrilátero
        conf = []
        ks = sorted(sq)
        for k in (ks[0], ks[len(ks) // 2], ks[-1]) if ks else []:
            im = frs[k - n0].copy()
            cv2.polylines(im, [sq[k].astype(np.int32)], True, (255, 0, 0), 4)
            cv2.circle(im, tuple(sq[k][0].astype(int)), 14, (255, 255, 0), -1)
            conf.append(cv2.resize(im, (360, 640)))
        if conf:
            Image.fromarray(np.hstack(conf)).save(POS / f"rastreio_{nome}.jpg", quality=85)
    (POS / "quads.json").write_text(json.dumps(tudo), encoding="utf-8")


# ====================================================================== 5. composição
@lru_cache(None)
def mascara_redonda(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return np.asarray(m, np.float32) / 255


def colar(fr, im, x, y, opac=1.0):
    """im: PIL RGBA ou np RGBA. Cola com alfa (recorta nas bordas)."""
    a = np.asarray(im, np.float32) if not isinstance(im, np.ndarray) else im.astype(np.float32)
    h, w = a.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or opac <= 0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255 * opac
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = (reg * (1 - al) + sub[..., :3] * al).astype(np.uint8)


def vidro(fr, x, y, w, h, r=44, opac=1.0, claro=0.62):
    """Vidro fosco (fundo do banner): desfoca o que está atrás e clareia."""
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or opac <= 0:
        return
    reg = fr[y0:y1, x0:x1]
    pq = cv2.resize(reg, (max(1, (x1 - x0) // 6), max(1, (y1 - y0) // 6)), interpolation=cv2.INTER_AREA)
    pq = cv2.GaussianBlur(pq, (0, 0), 4)
    bl = cv2.resize(pq, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    vid = bl * (1 - claro) + 248 * claro
    m = mascara_redonda(w, h, r)[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * opac
    # sombra suave embaixo
    fr[y0:y1, x0:x1] = (reg.astype(np.float32) * (1 - m) + vid * m).astype(np.uint8)


def escurecer(fr, k, y0=0, y1=H):
    if k > 0:
        fr[y0:y1] = (fr[y0:y1].astype(np.float32) * (1 - k)).astype(np.uint8)


def gradiente_topo(fr, k, alt=560):
    if k <= 0:
        return
    g = (np.linspace(1, 0, alt, dtype=np.float32) ** 1.6 * k)[:, None, None]
    fr[:alt] = (fr[:alt].astype(np.float32) * (1 - g)).astype(np.uint8)


def despill(fr, forca=1.0, mascara=None):
    f = fr.astype(np.int16)
    lim = np.maximum(f[..., 0], f[..., 2]) + 6
    exc = np.clip(f[..., 1] - lim, 0, None)
    if mascara is not None:
        exc = (exc * mascara).astype(np.int16)
    f[..., 1] -= (exc * forca).astype(np.int16)
    fr[:] = np.clip(f, 0, 255).astype(np.uint8)


_CONT = {}


def conteudo_tela(nome, t):
    """Imagem (np RGB, SWxSH) que vai na tela verde no tempo t."""
    if nome == "t08":
        a, b, c, t0 = novo(VL(147.50)), novo(VL(149.50)), VV(150.84), VV(145.0)
        p = 0.42 * (t - t0) / (a - t0) if t < a else (0.42 + 0.36 * (t - a) / (b - a) if t < b else 0.78 + 0.22 * (t - b) / (c - b))
        return np.asarray(PT.tela_gabriel(min(1, max(0, p))).convert("RGB"))
    if nome in ("t09a", "t09b"):
        src = t - (ini("t09") + T09_FALA - novo(2.64))          # sincroniza com a fala da Camila que toca no celular
        pausado = nome == "t09b"
        if pausado:
            src = 5.2
        q = quadro_video(src)
        k = ("t09", round(src * FPS), pausado)
        if k not in _CONT:
            _CONT.clear() if len(_CONT) > 40 else None
            _CONT[k] = np.asarray(PT.tela_video_grupo(q, min(1, max(0, (src + 9.0) / 47)), 98, pausado).convert("RGB"))
        return _CONT[k]
    if nome == "v01":
        if "v01" not in _CONT:
            _CONT["v01"] = np.asarray(PT.TA.tela_antes_depois(PT.SW, PT.SH).convert("RGB"))
        return _CONT["v01"]
    if nome == "t11":
        t11 = ini("t11")
        if t < VV(300.53):
            pn = max(0.0, t - (t11 + 4.15))
            k = ("bloq", round(min(pn, 1.0) * 30))
            if k not in _CONT:
                _CONT[k] = np.asarray(PT.tela_bloqueio(min(pn, 1.0)).convert("RGB"))
            return _CONT[k]
        if "chat" not in _CONT:
            _CONT["chat"] = np.asarray(PT.tela_chat_bia().convert("RGB"))
        return _CONT["chat"]
    if nome == "cta":
        p = (t - VV(402.70)) / (VV(404.62) - VV(402.70))
        return np.asarray(PT.tela_analise(0.15 + 0.85 * p).convert("RGB"))
    raise KeyError(nome)


_QV = {}


def quadro_video(src):
    """Quadro do próprio filme (hook) para o vídeo que toca no celular do t09."""
    n = int(round(src * FPS))
    if not _QV:
        n0, frs = ler_video(1.5, 6.5, (540, 960))
        for i, f in enumerate(frs):
            _QV[n0 + i] = Image.fromarray(f)
    return _QV.get(n, _QV[min(_QV, key=lambda k: abs(k - n))])


def encaixar(fr, quad, cont, desfoque=0.8, ganho=0.93, n=0, ciano=False):
    """Encaixa o conteúdo na tela verde: alfa pelo verde (mão e câmera furada ficam por cima), perspectiva, grão."""
    q = np.asarray(quad, np.float32)
    x0, y0 = np.floor(q.min(0)).astype(int) - 70
    x1, y1 = np.ceil(q.max(0)).astype(int) + 70
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return
    ch, cw = cont.shape[:2]
    src = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]])
    M = cv2.getPerspectiveTransform(src, q - np.float32([x0, y0]))
    # reduz antes de deformar (evita serrilhado) quando a tela é pequena
    esc = max(0.15, min(1.0, 2.2 * (x1 - x0) / cw))
    if esc < 1:
        pq = cv2.resize(cont, (int(cw * esc), int(ch * esc)), interpolation=cv2.INTER_AREA)
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [pq.shape[1], 0], [pq.shape[1], pq.shape[0]], [0, pq.shape[0]]]),
                                        q - np.float32([x0, y0]))
    else:
        pq = cont
    war = cv2.warpPerspective(pq, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if desfoque > 0:
        war = cv2.GaussianBlur(war, (0, 0), desfoque)
    war *= ganho
    rng = np.random.default_rng(n)
    war += rng.normal(0, 2.2, war.shape[:2])[..., None]
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    g = verdura(fr[y0:y1, x0:x1]).astype(np.float32)
    poly = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillConvexPoly(poly, (q - np.float32([x0, y0])).astype(np.int32), 1)
    poly = cv2.dilate(poly, np.ones((9, 9), np.uint8))
    L = max(60.0, nivel_verde(g * poly))
    # verde que o quadrilátero não pegou (borda coberta pela mão): entra também, com a borda do conteúdo estendida
    perto = cv2.dilate(poly, np.ones((101, 101), np.uint8))
    poly = np.maximum(poly, ((g > 0.3 * L) & (perto > 0)).astype(np.uint8))
    poly = cv2.morphologyEx(poly, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    al = np.clip((g - 0.35 * L) / (0.45 * L), 0, 1) * poly
    if ciano:   # t11: o Seedance pôs um brilho ciano na borda da tela embaixo do polegar
        f = fr[y0:y1, x0:x1].astype(np.float32)
        c = np.clip((f[..., 1] - f[..., 0] - 35) / 40, 0, 1) * (f[..., 2] - f[..., 0] > 20) * (perto > 0)
        al = np.maximum(al, c)
    al = cv2.GaussianBlur(al, (0, 0), 0.8)[..., None]
    # tira o verde vazado na borda, nos dedos e na moldura
    lim = np.maximum(reg[..., 0], reg[..., 2])
    anel = cv2.dilate(poly, np.ones((41, 41), np.uint8)).astype(np.float32)
    reg[..., 1] = np.where(anel > 0, np.minimum(reg[..., 1], lim + 4), reg[..., 1])
    # leve brilho da tela sobre a mão/borda (no lugar do verde)
    fr[y0:y1, x0:x1] = np.clip(reg * (1 - al) + war * al, 0, 255).astype(np.uint8)


@lru_cache(None)
def banner_img(icone, titulo, texto, hora="agora"):
    return PT.banner(icone, titulo, texto, hora)


def desenhar_banner(fr, im, x, y, opac):
    vidro(fr, x, y, im.width, im.height, 44, opac)
    colar(fr, im, x, y, opac)


@lru_cache(None)
def chip_img(txt, kind):
    if kind == "logo":
        return PT.chip(txt, escuro=True, logo=True, tam=46)
    if kind == "escuro":
        return PT.chip(txt, escuro=True, check=True, tam=52)
    return PT.chip(txt, check=True, tam=44)


@lru_cache(None)
def thumb_grupo():
    _, f = ler_video(38.0, 38.04)
    return Image.fromarray(f[0]).crop((0, 300, 1080, 1300))


@lru_cache(None)
def camera_layer():
    _, f = ler_video(VV(123.6), VV(123.6) + 0.04)
    return np.asarray(PT.camera_ui(Image.fromarray(f[0]).crop((140, 200, 940, 1000))))


def compor(fr, n, E, Q):
    t = n / FPS
    # -- despill do rosto no CTA (a luz verde da tela vazou no rosto e nos dedos)
    if VV(401.10) <= t <= VV(406.20):
        despill(fr, 0.9)
    # -- telas verdes
    for nome, t0, t1, desf, ganho in VERDES:
        if t0 - 0.05 <= t <= t1 + 0.05:
            q = Q.get(nome, {}).get(str(n))
            if q is not None:
                encaixar(fr, q, conteudo_tela(nome, t), desf, ganho, n, ciano=(nome == "t11"))
            g = verdura(fr)
            sobra = (g > 45).astype(np.float32)        # o que sobrou de verde vira cinza escuro (vidro apagado)
            if sobra.any():
                despill(fr, 1.0, cv2.GaussianBlur(sobra, (0, 0), 2))
    # -- t07: interface da câmera em pt-BR (o Seedance escreveu "PEDRA", "VIOI"...)
    if VV(124.733) <= t < VV(128.467):
        colar(fr, camera_layer(), 0, 0)
    # -- h2_t03: o vídeo indo para o grupo
    a, b = E["bolha"]
    if a <= t <= b:
        p = (t - a) / 0.9
        e = PT.volta((t - a) / 0.35)
        s = 1 - PT.suave((t - (b - 0.3)) / 0.3)
        im = PT.bolha_enviada(min(1, p))
        im = im.resize((max(1, int(im.width * (0.85 + 0.15 * e))), max(1, int(im.height * (0.85 + 0.15 * e)))), Image.LANCZOS)
        colar(fr, np.asarray(PT.sombra(im, 24, 0.35)[0]), (W - im.width) / 2 - 48, 160 - 48 + (1 - e) * 30, min(1, e * 1.5) * s)
    # -- t04: pilha de notificações
    fim = E["t04_banners_fim"]
    vis = [(ta, ti, tx) for ta, ti, tx in E["t04_banners"] if ta <= t < fim + 0.3]
    if vis:
        sai = PT.suave((t - (fim - 0.25)) / 0.25)
        y = 110 - sai * 80
        for k, (ta, ti, tx) in enumerate(sorted(vis, reverse=True)):   # mais nova em cima
            im = banner_img("chat", ti, tx)
            e = PT.saida((t - ta) / 0.32)
            yy = y - (1 - e) * (im.height + 30)
            desenhar_banner(fr, im, 50, yy, min(1, e * 1.6) * (1 - sai))
            y += (im.height + 18) * e
    # -- t04 plano 2: o print do grupo
    a, b, t98 = E["t04_card"]
    if a <= t <= b:
        e = PT.saida((t - a) / 0.38)
        s = 1 - PT.suave((t - (b - 0.25)) / 0.25)
        escurecer(fr, 0.30 * min(e, s), 900, H)
        v = int(round(min(98, 57 + 41 * PT.suave((t - (t98 - 1.1)) / 1.1))))
        p = min(1, (t - a) / 1.6)
        card = PT.cartao_grupo(p, v, thumb_grupo())
        sc = 0.92 + 0.08 * e
        card = card.resize((int(card.width * sc), int(card.height * sc)), Image.LANCZOS)
        sh, pad = PT.sombra(card, 30, 0.5)
        colar(fr, np.asarray(sh), (W - card.width) / 2 - pad, 1010 + (1 - e) * 90 - pad, min(e * 1.4, 1) * s)
    # -- t09: as 3 fotos
    for k, (ta, txt) in enumerate(E["fotos"]):
        tb = E["fotos"][k + 1][0] if k + 1 < len(E["fotos"]) else E["fotos_fim"]
        if ta - 0.05 <= t < tb:
            e = PT.volta((t - ta) / 0.3)
            s = 1 - PT.suave((t - (tb - 0.15)) / 0.15) if k + 1 == len(E["fotos"]) else 1
            if t - ta < 0.12:   # flash
                fr[:] = np.clip(fr.astype(np.float32) * (1 - 0.35 * (1 - (t - ta) / 0.12)) + 255 * 0.35 * (1 - (t - ta) / 0.12), 0, 255).astype(np.uint8)
            im = chip_img(txt, "ok")
            im2 = im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.LANCZOS)
            gradiente_topo(fr, 0.35 * s, 420)
            colar(fr, im2, (W - im2.width) / 2, 170 + (im.height - im2.height) / 2, s)
    # -- banners soltos (v03, t11)
    for ta, tb, icone, ti, tx in E["banners"]:
        if ta <= t <= tb:
            im = banner_img(icone, ti, tx)
            e = PT.saida((t - ta) / 0.35)
            s = 1 - PT.suave((t - (tb - 0.3)) / 0.3)
            desenhar_banner(fr, im, 50, 110 - (1 - e) * (im.height + 30) - (1 - s) * 60, min(1, e * 1.6) * s)
    # -- cartelas de capítulo
    for ta, d, txt, sub in E["cards"]:
        if ta <= t <= ta + d:
            gradiente_topo(fr, 0.5 * min(PT.suave((t - ta) / 0.4), 1 - PT.suave((t - (ta + d - 0.4)) / 0.4)), 640)
            colar(fr, PT.cartela_capitulo(txt, sub, t - ta, d), 0, 110)
    # -- CTA: chips do produto
    for (lista, tfim), y0 in ((E["chipsA"], 150), (E["chipsB"], 150)):
        if lista[0][0] - 0.05 <= t <= tfim:
            s = 1 - PT.suave((t - (tfim - 0.3)) / 0.3)
            gradiente_topo(fr, 0.45 * s, 760)
            y = y0
            linha = []
            for ta, txt, kind in lista:
                if t < ta:
                    break
                im = chip_img(txt, kind)
                e = PT.volta((t - ta) / 0.3)
                linha.append((im, e))
            # layout: 1º chip sozinho; os outros em linhas que cabem na largura
            filas, cur, wcur = [], [], 0
            for k, (im, e) in enumerate(linha):
                if k <= 1 or wcur + im.width + 20 > W - 100 or lista[k][2] == "escuro":
                    if cur:
                        filas.append(cur)
                    cur, wcur = [], 0
                cur.append((im, e))
                wcur += im.width + 20
            if cur:
                filas.append(cur)
            for fila in filas:
                larg = sum(im.width for im, _ in fila) + 20 * (len(fila) - 1)
                x = (W - larg) / 2
                alt = max(im.height for im, _ in fila)
                for im, e in fila:
                    im2 = im.resize((max(1, int(im.width * e)), max(1, int(im.height * e))), Image.LANCZOS)
                    colar(fr, im2, x + (im.width - im2.width) / 2, y + (im.height - im2.height) / 2 - (1 - s) * 40, s)
                    x += im.width + 20
                y += alt + 22
    # -- oferta
    a, b = E["oferta"]
    if a <= t <= b:
        e = PT.saida((t - a) / 0.45)
        s = 1 - PT.suave((t - (b - 0.35)) / 0.35)
        escurecer(fr, 0.38 * min(e, s))
        card = PT.cartao_oferta(t - a)
        sh, pad = PT.sombra(card, 34, 0.55)
        colar(fr, np.asarray(sh), (W - card.width) / 2 - pad, 760 + (1 - e) * 120 - pad, min(1, e * 1.5) * s)
        if t >= E["seta"]:
            colar(fr, PT.seta_link(t - E["seta"]), 0, 1560, s)
    # -- frase final + fim
    a, b = E["frase"]
    if a - 0.3 <= t < E["fim"] + 0.4:
        escurecer(fr, 0.55 * PT.suave((t - (a - 0.3)) / 0.4))
    if a <= t <= b:
        colar(fr, PT.frase_final(t - a, b - a), 0, 620)
    if t >= E["fim"]:
        escurecer(fr, 0.55 * PT.suave((t - E["fim"]) / 0.5))
        colar(fr, PT.cartela_fim(t - E["fim"]), 0, 560)


# ====================================================================== 6. legenda
def palavras_t04():
    cache = POS / "t04_scribe.json"
    if not cache.exists():
        s = next(x for x in segmentos() if x["take"] == "t04")
        mp3 = POS / "t04.mp3"
        run("-i", str(s["arq"]), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k", str(mp3))
        K = next(l.split("=", 1)[1].strip().strip('"') for l in open(RAIZ / ".env", encoding="utf-8")
                 if l.startswith("ELEVEN"))
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": K},
                          data={"model_id": "scribe_v1", "language_code": "por", "timestamps_granularity": "word"},
                          files={"file": ("a.mp3", mp3.open("rb"), "audio/mpeg")}, timeout=300)
        r.raise_for_status()
        cache.write_text(json.dumps(r.json(), ensure_ascii=False), encoding="utf-8")
    return [w for w in json.loads(cache.read_text(encoding="utf-8"))["words"] if w.get("type") == "word"]


def tempo_ass(s):
    h, s = divmod(max(0, s), 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def legenda(E):
    ws = [w for w in json.loads((R / "scribe_fala.json").read_text(encoding="utf-8"))["words"] if w.get("type") == "word"]
    s04 = next(x for x in segmentos() if x["take"] == "t04")
    pal = []
    for w in ws:
        if s04["velho"] - 0.05 <= w["start"] < s04["velho"] + s04["vdur"]:
            continue                              # a narração do t04 vem do scribe próprio (posição nova)
        t = w["text"].strip()
        for e, c in LEG_CORRIGE.items():
            t = re.sub(rf"\b{e}\b", c, t, flags=re.I)
        pal.append({"t": t, "a": novo(w["start"]), "b": novo(w["end"])})
    a0, _, em = T04_NARR
    for w in palavras_t04():
        if a0 - 0.05 <= w["start"] <= T04_NARR[1]:
            d = s04["novo"] + em - a0
            pal.append({"t": w["text"].strip(), "a": w["start"] + d, "b": w["end"] + d})
    pal = sorted([p for p in pal if p["t"] and not any(a <= (p["a"] + p["b"]) / 2 <= b for a, b in E["leg_fora"])], key=lambda p: p["a"])
    blocos, cur = [], []
    for p in pal:
        if cur and (len(cur) == 3 or p["a"] - cur[-1]["b"] > 0.35 or p["b"] - cur[0]["a"] > 1.3 or re.search(r"[.?!…,]$", cur[-1]["t"])):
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
            topo = any(a <= p["a"] <= b2 for a, b2 in E["leg_topo"])
            ev.append([p["a"], b, (r"{\an8\pos(540,230)}" if topo else "") + " ".join(partes)])
    ev.sort()
    for i in range(len(ev) - 1):
        ev[i][1] = min(ev[i][1], ev[i + 1][0])
    ass = POS / "legenda.ass"
    ass.write_text("\n".join([
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
        "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Leg,Arial,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,1,2,90,90,430,1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        *[f"Dialogue: 0,{tempo_ass(a)},{tempo_ass(b)},Leg,,0,0,0,,{x}" for a, b, x in ev if b - a > 0.04]]) + "\n", encoding="utf-8")
    return ass, len(blocos)


# ====================================================================== 7. mixagem
ATOS = [("a1_piscina", "h2_t01", "h2_t03"), ("a2_ressaca", "t04", "t05"), ("a3_descoberta", "t06", "t09"),
        ("a3b_virada", "v01", "t11"), ("a4_vinganca_cta", "t12", "t14"), ("a5_cta", "cta", "cta")]


def escrever_wav(a, arq):
    run("-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(arq), input=np.ascontiguousarray(a, np.float32).tobytes())


def trilha_atos(cena):
    mus = np.zeros_like(cena)
    segs = segmentos()
    for tema, a, b in ATOS:
        sa = next(s for s in segs if s["take"] == a)
        sb = [s for s in segs if s["take"] == b][-1]
        t0, t1 = sa["novo"], sb["novo"] + sb["dv"]
        d = t1 - t0
        m = ler_audio(TRI / f"{tema}.mp3")
        while len(m) < int(d * SR) + SR:
            m = np.vstack([m, m])
        m = m[: int(d * SR)].copy()
        fi, fo = int(0.5 * SR), int((2.5 if tema == "a5_cta" else 1.2) * SR)
        m[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
        m[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
        somar(mus, m, t0, db(-3))
    return mus


def mixar(E):
    POS.mkdir(parents=True, exist_ok=True)
    cena = audio_cena()
    if AUDIO_PURO:
        # 14/12 (2), pedido do usuário: versão sem trilha = áudio bruto dos takes; versão com trilha = o MESMO áudio bruto
        # (sem efeitos, sem loudness) com a trilha de cada ato por baixo, abaixando quando há voz (o ducking mexe só na trilha)
        escrever_wav(cena, POS / "cena.wav")
        escrever_wav(cena, POS / "mix_sem_trilha.wav")
        escrever_wav(trilha_atos(cena), POS / "musica.wav")
        run("-i", str(POS / "musica.wav"), "-i", str(POS / "cena.wav"), "-filter_complex",
            "[0:a]volume=0.30[m];[1:a]asplit[c1][c2];[m][c2]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=420[md];"
            "[c1][md]amix=inputs=2:duration=first:normalize=0[o]", "-map", "[o]", "-ar", str(SR), str(POS / "mix_final.wav"))
        print(f"áudio original dos takes: {len(cena) / SR:.2f} s (com e sem trilha)", flush=True)
        return
    for t, nome, g in E["sfx"]:
        somar(cena, sfx(nome), t, db(g))
    escrever_wav(cena, POS / "cena.wav")
    total = len(cena) / SR
    # trilha com ducking pela voz + loudness
    bruto, sem = POS / "mix_bruto.wav", POS / "mix_sem_bruto.wav"
    run("-i", str(POS / "musica.wav"), "-i", str(POS / "cena.wav"), "-filter_complex",
        "[0:a]volume=0.30[m];[1:a]asplit[c1][c2];[m][c2]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=420[md];"
        "[c1][md]amix=inputs=2:duration=first:normalize=0[o]", "-map", "[o]", "-ar", str(SR), str(bruto))
    run("-i", str(POS / "cena.wav"), "-ar", str(SR), str(sem))
    for ent, sai in ((bruto, POS / "mix_final.wav"), (sem, POS / "mix_sem_trilha.wav")):
        med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ent), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                              "-f", "null", "-"], capture_output=True, text=True).stderr
        m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
        run("-i", str(ent), "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
            "-ar", str(SR), str(sai))
    print(f"áudio: {total:.2f} s", flush=True)


# ====================================================================== 8. render
def render(E, de=None, ate=None):
    Q = json.loads((POS / "quads.json").read_text(encoding="utf-8"))
    ass, nleg = legenda(E)
    fontes = (RAIZ / "fontes").as_posix().replace(":", r"\:")
    prev = de is not None
    t0 = de or 0.0
    t1 = ate or dur(V_SECO)
    n0 = int(round(t0 * FPS))
    saida = POS / f"previa_{int(t0)}_{int(t1)}.mp4" if prev else SAIDA
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{(n0 - 0.5) / FPS:.4f}", "-t", f"{t1 - t0:.4f}", "-i", str(V_SECO),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    audio = POS / "mix_final.wav"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", str(audio),
                            "-vf", f"setpts=PTS+{t0:.4f}/TB,ass=legenda.ass:fontsdir='{fontes}',setpts=PTS-STARTPTS",
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium" if not prev else "veryfast",
                            "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE, cwd=POS)
    tam = W * H * 3
    n = n0
    while True:
        b = dec.stdout.read(tam)
        if len(b) < tam:
            break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        compor(fr, n, E, Q)
        enc.stdin.write(fr.tobytes())
        n += 1
        if n % 600 == 0:
            print(f"  {n / FPS:6.1f} s", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"pronto: {saida} ({nleg} legendas)", flush=True)
    if not prev:
        run("-i", str(SAIDA), "-i", str(POS / "mix_sem_trilha.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SAIDA_SEM))
        print(f"pronto: {SAIDA_SEM}", flush=True)


def quadros(ts, E):
    Q = json.loads((POS / "quads.json").read_text(encoding="utf-8"))
    ims = []
    for t in ts:
        n0, f = ler_video(t, t + 0.04)
        fr = f[0].copy()
        compor(fr, n0, E, Q)
        ims.append(cv2.resize(fr, (360, 640), interpolation=cv2.INTER_AREA))
    cols = 5
    while len(ims) % cols:
        ims.append(np.zeros_like(ims[0]))
    linhas = [np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]
    out = POS / "conferencia.jpg"
    Image.fromarray(np.vstack(linhas)).save(out, quality=86)
    print(out)


if __name__ == "__main__":
    POS.mkdir(parents=True, exist_ok=True)
    if "--segmentos" in ARG:
        for s in segmentos():
            print(f"{s['take']:7s} novo {s['novo']:8.3f} dv {s['dv']:7.3f} velho {s['velho']:8.3f} vdur {s['vdur']:7.3f} q0 {s['q0']}")
        sys.exit()
    if "--rastrear" in ARG:
        rastrear()
        sys.exit()
    E = eventos()
    if "--quadros" in ARG:
        quadros([float(x) for x in opt("--quadros").split(",")], E)
        sys.exit()
    if "--so-audio" in ARG or not (POS / "mix_final.wav").exists() or "--audio" in ARG:
        mixar(E)
        if "--so-audio" in ARG:
            sys.exit()
    de, ate = opt("--de"), opt("--ate")
    render(E, float(de) if de else None, float(ate) if ate else None)
