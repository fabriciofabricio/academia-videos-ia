"""Rastreio e encaixe de tela verde (celular, tablet, TV) no take. Versão 2, de 19/12/2026.
Substitui o encaixe antigo pelos 4 pontos extremos da mancha: canto tapado pelo dedo virava canto torto e a média de 7 quadros
fazia a imagem escorregar quando o aparelho mexia.
Como funciona agora:
  1. COR DA CHAVE amostrada no próprio take (verde puro ou verde-azulado): o fosco é a projeção da cor na direção da chave
     menos o desvio para os lados (tipo Keylight), então pele, parede verde-escura e reflexo não entram;
  2. QUADRILÁTERO por ajuste de reta em cada lado (cv2.fitLine no contorno): canto escondido pelo dedo
     sai do cruzamento das retas; lado que sai do quadro mantém a proporção do quadro anterior;
  3. TRILHA: preenche buracos curtos (≤ 6 quadros), corta nos saltos (troca de plano) e suaviza por regressão linear local
     (tira o tremor sem atrasar o movimento); ordem dos cantos travada para a imagem nunca girar;
  4. ENCAIXE com cara de câmera: desfoque igual ao da borda verde (medido), borrão de movimento pela velocidade dos cantos,
     brilho da tela pelo nível do verde, grão igual ao do take, reflexo leve de vidro, borda estendida (nunca canto preto),
     despill + a luz da tela devolvida nos dedos (spill replacement).
Teste: python rastreio.py ENTRADA.mp4 --folha SAIDA.jpg   (só o rastreio, desenha os cantos)
"""
import subprocess, sys
from pathlib import Path

import cv2
import numpy as np

LUMA = np.array([0.299, 0.587, 0.114], np.float32)


# ------------------------------------------------------------------ vídeo
def info(caminho):
    s = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                 "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(caminho)], text=True).strip()
    w, h, r = s.split(",")[:3]
    num, den = (map(float, r.split("/")) if "/" in r else (float(r), 1.0))
    return int(w), int(h), r, num / den


def ler(caminho, w, h):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(caminho), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = proc.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    proc.wait()


# ------------------------------------------------------------------ 1. chave
def candidato_verde(fr):
    """Verde puro OU verde-azulado: G domina o R e não perde do B."""
    a = fr.astype(np.int16)
    return (a[..., 1] - a[..., 0] > 26) & (a[..., 1] >= a[..., 2] - 4) & (a[..., 1] > 45)


def amostrar_chave(caminho, ativo=None, passo=3):
    w, h, _, fps = info(caminho)
    amostras = []
    for i, fr in enumerate(ler(caminho, w, h)):
        if i % passo:
            continue
        t = i / fps
        if ativo and not (ativo[0] - 0.4 <= t <= ativo[1] + 0.4):
            continue
        m = candidato_verde(fr).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        melhor, nota = None, 0
        for k in range(1, n):
            area = st[k, cv2.CC_STAT_AREA]
            if area < 0.0015 * m.size:
                continue
            pts = np.column_stack(np.nonzero(lab == k)[::-1]).astype(np.float32)
            (_, _), (rw, rh), _ = cv2.minAreaRect(pts)
            ench = area / max(1.0, rw * rh)
            if ench < 0.55:
                continue
            px = fr[lab == k].astype(np.float32)
            forca = float(np.median(px[:, 1] - px[:, 0]))
            if area * forca * ench > nota:
                melhor, nota = px, area * forca * ench
        if melhor is not None:
            s = melhor[:, 1] - melhor[:, 0]
            amostras.append(melhor[s >= np.percentile(s, 40)][::7])
    if not amostras:
        return None
    return np.median(np.vstack(amostras), 0)


class Chave:
    def __init__(self, cor):
        self.cor = np.asarray(cor, np.float32)
        c = self.cor - self.cor.mean()
        self.kp = float(np.linalg.norm(c))
        self.dir = (c / self.kp).astype(np.float32)
        self.dir_luma = float(self.dir @ LUMA)

    def partes(self, fr):
        f = fr.astype(np.float32)
        c = f - f.mean(2, keepdims=True)
        proj = c @ self.dir
        return proj, np.sqrt(np.maximum((c * c).sum(2) - proj * proj, 0))

    def fosco(self, fr, tolerancia=1.2):
        """> 0 onde a cor puxa para a chave. Na própria chave vale kp. tolerancia menor = aceita verde de outro tom."""
        proj, perp = self.partes(fr)
        return proj - tolerancia * perp


# ------------------------------------------------------------------ 2. quadrilátero
def _intersec(l1, l2):
    (x1, y1), (x2, y2) = l1
    (x3, y3), (x4, y4) = l2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-6:
        return None
    a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return np.array([(a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d])


def ordenar(q):
    """TL, TR, BR, BL com o alto do aparelho = lado curto mais alto na imagem."""
    q = np.asarray(q, np.float64)
    c = q.mean(0)
    q = q[np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))]
    lados = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    curtos = (0, 2) if lados[0] + lados[2] < lados[1] + lados[3] else (1, 3)
    cima = min(curtos, key=lambda i: (q[i][1] + q[(i + 1) % 4][1]) / 2)
    return np.array([q[cima], q[(cima + 1) % 4], q[(cima + 2) % 4], q[(cima + 3) % 4]])


def alinhar(q, ant):
    """Mesma ordem de cantos do quadro anterior (a imagem não gira 90/180° num tablet quase quadrado)."""
    if ant is None:
        return q
    rot = [np.roll(q, -k, 0) for k in range(4)]
    return min(rot, key=lambda r: np.abs(r - ant).sum())


def achar_quad(fr, chave, ant=None, nivel_take=None):
    H, W = fr.shape[:2]
    g = chave.fosco(fr)
    v = g[g > 0.15 * chave.kp]
    if v.size < 300:
        return None
    L = float(np.percentile(v, 97))
    if L < 0.22 * (nivel_take or chave.kp):     # celular largado na sombra (v01 na cama: 28 % da chave)
        return None
    m = (g > 0.5 * L).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    if n < 2:
        return None
    areas = st[1:, cv2.CC_STAT_AREA]
    if ant is not None:   # segue o mesmo aparelho: entre as manchas grandes, a mais perto do anterior
        c0 = ant.mean(0)
        ok = [k for k in range(1, n) if areas[k - 1] > 0.3 * areas.max()]
        k = min(ok, key=lambda j: np.hypot(*(cen[j] - c0)))
    else:
        k = 1 + int(np.argmax(areas))
    if st[k, cv2.CC_STAT_AREA] < max(600, 0.0003 * W * H):
        return None
    comp = (lab == k).astype(np.uint8)
    # a mão parte a tela em pedaços: junta os pedaços colados no principal
    lado = int(max(st[k, cv2.CC_STAT_WIDTH], st[k, cv2.CC_STAT_HEIGHT]) * 0.25) | 1
    viz = cv2.dilate(comp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (lado, lado)))
    for j in range(1, n):
        if j != k and st[j, cv2.CC_STAT_AREA] > 300 and (viz[lab == j] > 0).any():
            comp |= (lab == j).astype(np.uint8)
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cnt = np.vstack(cnts)
    hull = cv2.convexHull(cnt)
    caixa = cv2.boxPoints(cv2.minAreaRect(hull))
    pts = cnt[:, 0, :].astype(np.float64)
    borda = (pts[:, 0] <= 2) | (pts[:, 0] >= W - 3) | (pts[:, 1] <= 2) | (pts[:, 1] >= H - 3)
    linhas = []
    for i in range(4):
        a, b = caixa[i].astype(np.float64), caixa[(i + 1) % 4].astype(np.float64)
        vv = b - a
        Ln = np.linalg.norm(vv)
        u = vv / max(Ln, 1e-6)
        nrm = np.array([-u[1], u[0]])
        proj = (pts - a) @ u
        dist = np.abs((pts - a) @ nrm)
        sel = (proj > 0.15 * Ln) & (proj < 0.85 * Ln) & (dist < max(6, 0.05 * Ln)) & ~borda
        if sel.sum() >= 12:
            vx, vy, x0, y0 = cv2.fitLine(pts[sel].astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
            linhas.append((np.array([x0, y0]), np.array([x0 + vx * 100, y0 + vy * 100])))
        else:
            linhas.append((a, b))
    q = [_intersec(linhas[i - 1], linhas[i]) for i in range(4)]
    q = caixa if any(p is None for p in q) else np.array(q)
    q = ordenar(q)
    area_q = cv2.contourArea(q.astype(np.float32))
    area_h = cv2.contourArea(hull)
    if not (0.85 * area_h < area_q < 1.4 * area_h):
        q = ordenar(caixa)
        area_q = cv2.contourArea(q.astype(np.float32))
    # forma de tela: preenchida (mesmo com dedo por cima) e proporção de celular/tablet
    lw = np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])
    lh = np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])
    toca = bool(borda.any())
    if not toca and not (1.02 < lh / max(lw, 1) < 7.0):    # deitado na mesa e visto de lado chega a 5,9:1
        return None
    if comp.sum() < 0.42 * area_q:
        return None
    if toca and ant is not None:   # lado cortado pelo quadro: mantém o comprimento do anterior
        la, lq = np.linalg.norm(ant[3] - ant[0]), np.linalg.norm(q[3] - q[0])
        if lq < 0.97 * la:
            eixo = (q[3] - q[0]) / max(lq, 1)
            if max(q[2][1], q[3][1]) >= H - 6 or max(q[2][0], q[3][0]) >= W - 6:
                q[2], q[3] = q[1] + eixo * la, q[0] + eixo * la
            else:
                q[0], q[1] = q[3] - eixo * la, q[2] - eixo * la
    q = alinhar(q, ant)
    c = q.mean(0)
    q = c + (q - c) * 1.012
    # medidas para o encaixe: desfoque da borda (degrau gaussiano: inclinação máx. = L / (σ·√2π)), ruído, brilho
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 8
    anel = cv2.dilate(comp, np.ones((5, 5), np.uint8)) - cv2.erode(comp, np.ones((5, 5), np.uint8))
    gm = np.hypot(gx, gy)[anel > 0]
    sigma = L / (2.5066 * max(np.percentile(gm, 90), 1e-3)) if gm.size > 50 else 1.0
    dentro = cv2.erode(comp, np.ones((15, 15), np.uint8)) > 0
    Y = fr.astype(np.float32) @ LUMA
    ruido = float(np.std((Y - cv2.GaussianBlur(Y, (0, 0), 1.5))[dentro])) if dentro.sum() > 400 else 1.5
    brilho = float(np.percentile(fr[comp > 0].max(1), 95)) / 255
    return {"q": q, "L": L, "sigma": float(sigma), "ruido": ruido, "brilho": brilho}


# ------------------------------------------------------------------ 3. trilha
def _diag(q):
    return float(np.linalg.norm(q[2] - q[0]) + np.linalg.norm(q[3] - q[1])) / 2


def _corte(qa, qb):
    """Troca de plano entre dois quadros: o centro pula mais de meia diagonal ou o tamanho muda mais de 1,6x.
    (Movimento rápido de verdade, como o tablet subindo e girando no t06, NÃO corta.)"""
    da, db = _diag(qa), _diag(qb)
    return np.linalg.norm(qa.mean(0) - qb.mean(0)) > 0.5 * max(da, db) or not (0.62 < db / max(da, 1) < 1.6)


def _orientar(Q, tr):
    """Gira a ordem dos cantos do trecho inteiro para a orientação da maioria (alto do aparelho = lado curto de cima)."""
    votos = np.zeros(4)
    for i in tr:
        nat = ordenar(Q[i])
        votos[int(np.argmin([np.abs(np.roll(Q[i], -k, 0) - nat).sum() for k in range(4)]))] += 1
    k = int(np.argmax(votos))
    if k:
        for i in tr:
            Q[i] = np.roll(Q[i], -k, 0)


def trilha(achados, fps):
    """achados: lista (por quadro) de dict|None -> lista de quads suavizados (np 4x2) ou None."""
    n = len(achados)
    Q = [a["q"].copy() if a else None for a in achados]
    # trechos contínuos (corta na troca de plano)
    trechos, cur = [], []
    for i in range(n):
        if Q[i] is None:
            if cur:
                trechos.append(cur); cur = []
            continue
        if cur and _corte(Q[cur[-1]], Q[i]):
            trechos.append(cur); cur = []
        if cur:
            Q[i] = alinhar(Q[i], Q[cur[-1]])
        cur.append(i)
    if cur:
        trechos.append(cur)
    # buraco curto entre dois trechos parecidos: interpola (dedo cobriu tudo, borrão de movimento)
    junt = []
    for tr in trechos:
        if junt:
            a, b = junt[-1][-1], tr[0]
            if 1 < b - a <= 7 and not _corte(Q[a], Q[b]):
                k = int(np.argmin([np.abs(np.roll(Q[b], -r, 0) - Q[a]).sum() for r in range(4)]))
                for j in tr:      # o trecho todo gira junto para casar com o anterior
                    Q[j] = np.roll(Q[j], -k, 0)
                for j in range(a + 1, b):
                    Q[j] = Q[a] + (Q[b] - Q[a]) * (j - a) / (b - a)
                junt[-1] += list(range(a + 1, b)) + tr
                continue
        junt.append(list(tr))
    out = [None] * n
    for tr in junt:
        if len(tr) < 2:      # detecção solta de 1 quadro: ruído
            continue
        _orientar(Q, tr)
        arr = np.array([Q[i] for i in tr]).reshape(len(tr), 8)
        vel = np.r_[0, np.abs(np.diff(arr, axis=0)).max(1)]
        for k, i in enumerate(tr):
            meia = 2 if vel[max(0, k - 1):k + 2].max() > 14 else 4
            j0, j1 = max(0, k - meia), min(len(tr), k + meia + 1)
            if j1 - j0 < 3:
                out[i] = arr[k].reshape(4, 2); continue
            t = np.arange(j0, j1) - k
            wts = (1 - (np.abs(t) / (meia + 1)) ** 3) ** 3
            coef = np.polyfit(t, arr[j0:j1], 1, w=np.sqrt(wts))
            out[i] = coef[1].reshape(4, 2)
    return out


def candidatos_borda(Q, n=2):
    """Quadros colados no começo/fim de cada trecho rastreado (até n) onde a detecção falhou: o aparelho girando rápido
    (t06: a Kelly levanta o tablet quase de perfil) deixava 1 quadro verde. Devolve {quadro: quad extrapolado}; quem chama
    só usa se houver verde de verdade ali (num corte de plano não há)."""
    out = {}
    for i in range(len(Q)):
        if Q[i] is None:
            continue
        for d in (-1, 1):
            j = i - d                      # vizinho do outro lado tem que existir para dar a velocidade
            if 0 <= j < len(Q) and Q[j] is not None and (0 <= i + d < len(Q)) and Q[i + d] is None:
                v = Q[i] - Q[j]
                for k in range(1, n + 1):
                    if 0 <= i + d * k < len(Q) and Q[i + d * k] is None:
                        out.setdefault(i + d * k, Q[i] + v * k)
    return out


def tem_verde(fr, quad, chave, minimo=150):
    q = np.asarray(quad, np.float32)
    H, W = fr.shape[:2]
    x0, y0 = np.clip(np.floor(q.min(0)).astype(int) - 30, 0, [W, H])
    x1, y1 = np.clip(np.ceil(q.max(0)).astype(int) + 30, 0, [W, H])
    if x1 - x0 < 4 or y1 - y0 < 4:
        return False
    return int((chave.fosco(fr[y0:y1, x0:x1]) > 0.35 * chave.kp).sum()) >= minimo


# ------------------------------------------------------------------ 4. encaixe
def tela_apagada(cw, ch):
    """Celular largado com a tela apagada: vidro preto com reflexo suave."""
    y = np.linspace(0, 1, ch, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, cw, dtype=np.float32)[None, :]
    base = 9 + 10 * np.clip(1 - np.abs((x + y) - 0.9) / 0.5, 0, 1) ** 2
    return np.repeat(base[..., None], 3, 2) * np.array([1.0, 1.02, 1.08], np.float32)


def compor(fr, quad, cont, chave, medidas, vel=None, semente=0):
    """fr: np RGB uint8 (alterado no lugar). cont: np RGB (qualquer tamanho, proporção da tela)."""
    H, W = fr.shape[:2]
    q = np.asarray(quad, np.float32)
    x0, y0 = np.floor(q.min(0)).astype(int) - 60
    x1, y1 = np.ceil(q.max(0)).astype(int) + 60
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return
    ch, cw = cont.shape[:2]
    larg = max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3]))
    esc = min(1.0, 2.0 * larg / cw)         # reduz antes de deformar (sem serrilhado)
    pq = cv2.resize(cont.astype(np.float32), (max(8, int(cw * esc)), max(8, int(ch * esc))), interpolation=cv2.INTER_AREA) \
        if esc < 1 else cont.astype(np.float32)
    ph, pw = pq.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), q - np.float32([x0, y0]))
    war = cv2.warpPerspective(pq, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # desfoque da lente igual ao da borda verde (o vídeo já tem ~0,7 px de maciez própria)
    s = float(np.sqrt(max(0.0, min(medidas["sigma"], 2.0) ** 2 - 0.7 ** 2)))   # teto: a tela continua legível
    if s > 0.25:
        war = cv2.GaussianBlur(war, (0, 0), min(s, 6.0))
    # borrão de movimento (obturador de 180°: metade do deslocamento por quadro)
    if vel is not None:
        dx, dy = vel * 0.5
        comp_b = float(np.hypot(dx, dy))
        if comp_b > 1.2:
            k = int(np.ceil(comp_b)) | 1
            ker = np.zeros((k, k), np.float32)
            cv2.line(ker, (int(k / 2 - dx / 2), int(k / 2 - dy / 2)), (int(k / 2 + dx / 2), int(k / 2 + dy / 2)), 1, 1)
            if ker.sum() > 0:
                war = cv2.filter2D(war, -1, ker / ker.sum())
    # brilho da tela pelo nível do verde (verde escuro = tela fraca na luz da cena), preto nunca é 0 (reflexo)
    ganho = float(np.clip(0.5 + 0.5 * medidas["brilho"], 0.8, 1.0))
    war = war * ganho * 0.975 + 4.0
    # reflexo de vidro: faixa diagonal suave de 3 %
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    c = q.mean(0) - np.float32([x0, y0])
    faixa = np.clip(1 - np.abs(((xx - c[0]) + (yy - c[1])) / max(larg, 1) + 0.35) / 0.55, 0, 1) ** 2
    war += (255 - war) * (0.03 * faixa)[..., None]
    # grão igual ao do take
    rng = np.random.default_rng(semente)
    war += rng.normal(0, float(np.clip(medidas["ruido"], 0.6, 5.0)), war.shape[:2]).astype(np.float32)[..., None]
    # fosco: verde dentro do quadrilátero (mão e dedos ficam por cima)
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    proj, perp = chave.partes(reg)
    g = proj - 1.2 * perp
    poly = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillConvexPoly(poly, (q - np.float32([x0, y0])).round().astype(np.int32), 1)
    poly = cv2.dilate(poly, np.ones((7, 7), np.uint8))
    L = medidas["L"]
    perto = cv2.dilate(poly, np.ones((61, 61), np.uint8))
    poly = np.maximum(poly, ((g > 0.35 * L) & (perto > 0)).astype(np.uint8))
    al = np.clip((g - 0.3 * L) / (0.45 * L), 0, 1) * poly
    # dentro do quadrilátero a chave é tolerante: o brilho da tela muda de tom (centro mais claro) e a borda do dedo
    # misturada com verde não pode ficar verde. Pele tem projeção negativa e continua por cima.
    miolo = np.zeros_like(poly)
    cv2.fillConvexPoly(miolo, (q - np.float32([x0, y0])).round().astype(np.int32), 1)
    miolo = cv2.erode(miolo, np.ones((5, 5), np.uint8))
    al = np.maximum(al, np.clip((proj - 0.35 * perp - 0.08 * L) / (0.22 * L), 0, 1) * miolo)
    al = cv2.GaussianBlur(al, (0, 0), float(np.clip(0.6 + 0.5 * s, 0.6, 2.0)))[..., None]
    # despill + a luz da tela volta nos dedos/borda no lugar do verde
    anel = (cv2.dilate(poly, np.ones((45, 45), np.uint8)) > 0)[..., None]
    cc = reg - reg.mean(2, keepdims=True)
    exc = np.clip(cc @ chave.dir - 2.0, 0, None)[..., None] * anel
    reg = reg - exc * chave.dir
    cor = war[poly > 0].mean(0) if (poly > 0).any() else np.full(3, 128, np.float32)
    cor_n = cor / max(float(cor @ LUMA), 8.0)
    reg = reg + exc * max(chave.dir_luma, 0.05) * cor_n * 0.9
    fr[y0:y1, x0:x1] = np.clip(reg * (1 - al) + war * al, 0, 255).astype(np.uint8)


def rastrear(caminho, ativo=None, chave=None):
    """-> (chave, achados por quadro, quads suavizados, fps)"""
    w, h, _, fps = info(caminho)
    if chave is None:
        cor = amostrar_chave(caminho, ativo)
        if cor is None:
            return None, [], [], fps
        chave = Chave(cor)
    achados, ant = [], None
    for i, fr in enumerate(ler(caminho, w, h)):
        r = achar_quad(fr, chave, ant)
        if r is not None and ant is not None and _corte(ant, r["q"]):
            r = achar_quad(fr, chave, None) or r   # troca de plano: procura sem a âncora
        achados.append(r)
        ant = r["q"] if r else None
    return chave, achados, trilha(achados, fps), fps


def folha(caminho, saida, n=8):
    """Conferência: quadros com os cantos rastreados desenhados."""
    w, h, _, fps = info(caminho)
    chave, achados, Q, fps = rastrear(caminho)
    com = [i for i, q in enumerate(Q) if q is not None]
    print(f"chave {None if chave is None else chave.cor.round()}  tela em {len(com)}/{len(Q)} quadros")
    if not com:
        return
    pick = set(np.linspace(com[0], com[-1], n).astype(int))
    tiles = []
    for i, fr in enumerate(ler(caminho, w, h)):
        if i in pick:
            im = fr.copy()
            if Q[i] is not None:
                cv2.polylines(im, [Q[i].round().astype(np.int32)], True, (255, 0, 255), 3)
            tiles.append(cv2.resize(im, (w // 4, h // 4)))
    cv2.imwrite(str(saida), cv2.cvtColor(np.hstack(tiles), cv2.COLOR_RGB2BGR))


if __name__ == "__main__":
    a = sys.argv[1:]
    folha(a[0], a[a.index("--folha") + 1] if "--folha" in a else Path(a[0]).with_suffix(".folha.jpg"))
