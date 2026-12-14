"""ia12 · pós-produção (12/12): telas dos celulares, notificações, cartelas e gráficos do CTA.
Tudo em PIL, RGBA. Usado por pos.py (o compositor). Visual do app Faciality vem de tela_app.py.
Fontes: Inter (ia12/fontes), emojis Twemoji (ia12/fontes/emoji/<codepoint>.png).
    python ia12/ferramentas/pos_telas.py   -> prévias em ia12/render/pos/previas/
"""
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import tela_app as TA

BASE = Path(__file__).resolve().parent.parent
FON = BASE / "fontes"
EMO = FON / "emoji"
IMGS = BASE / "seedance" / "imagens"
W, H = 1080, 1920
SW, SH = 1080, 2340          # tela de celular (19,5:9)

WA_VERDE = (37, 211, 102)
WA_ESCURO = (17, 27, 33)
WA_FUNDO = (239, 234, 226)
WA_SAIDA = (217, 253, 211)
WA_CINZA = (102, 119, 129)
WA_AZUL = (83, 189, 235)


@lru_cache(None)
def F(tam, peso="Regular", disp=False):
    nome = f"{'InterDisplay' if disp else 'Inter'}-{peso}.ttf"
    if not (FON / nome).exists():
        nome = f"Inter-{peso}.ttf"
    return ImageFont.truetype(str(FON / nome), int(tam))


def suave(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def saida(p):            # ease-out cúbico
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def volta(p, s=1.6):     # ease-out com leve passada (back)
    p = min(1.0, max(0.0, p))
    p -= 1
    return 1 + p * p * ((s + 1) * p + s)


# ------------------------------------------------------------------ texto com emoji
_EMO_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿]️?")


@lru_cache(None)
def emoji(cp, tam):
    arq = EMO / f"{cp}.png"
    if not arq.exists():
        return None
    return Image.open(arq).convert("RGBA").resize((tam, tam), Image.LANCZOS)


def _partes(txt):
    out, i = [], 0
    for m in _EMO_RE.finditer(txt):
        if m.start() > i:
            out.append(("t", txt[i:m.start()]))
        cp = "%x" % ord(m.group(0)[0])
        out.append(("e", cp) if (EMO / f"{cp}.png").exists() else ("t", m.group(0).replace("\ufe0f", "")))
        i = m.end()
    if i < len(txt):
        out.append(("t", txt[i:]))
    return out


def largura(txt, f):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    tam = f.size
    return sum(d.textlength(s, font=f) if k == "t" else tam * 1.18 for k, s in _partes(txt))


def escrever(im, xy, txt, f, cor, ancora="la"):
    """Escreve texto com emojis coloridos (PNG). ancora: la (esquerda), ma (centro), ra (direita)."""
    d = ImageDraw.Draw(im)
    x, y = xy
    wt = largura(txt, f)
    if ancora == "ma":
        x -= wt / 2
    elif ancora == "ra":
        x -= wt
    tam = f.size
    for k, s in _partes(txt):
        if k == "t":
            d.text((x, y), s, font=f, fill=cor)
            x += d.textlength(s, font=f)
        else:
            e = emoji(s, int(tam * 1.08))
            if e is not None:
                im.alpha_composite(e, (int(x + tam * 0.05), int(y + tam * 0.02))) if im.mode == "RGBA" else im.paste(e, (int(x), int(y)), e)
            x += tam * 1.18
    return wt


def quebrar(txt, f, larg):
    linhas, cur = [], ""
    for p in txt.split(" "):
        t = (cur + " " + p).strip()
        if largura(t, f) <= larg or not cur:
            cur = t
        else:
            linhas.append(cur)
            cur = p
    if cur:
        linhas.append(cur)
    return linhas


def redondo(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(np.minimum(np.asarray(out.getchannel("A")), np.asarray(m))))
    return out


def circulo(im, d):
    im = im.convert("RGBA").resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    im.putalpha(m.resize((d, d), Image.LANCZOS))
    return im


def recorte(cod, caixa=None, tam=None):
    """Foto de seedance/imagens; caixa em frações (x0, y0, x1, y1)."""
    im = Image.open(next(IMGS.glob(cod + ".*"))).convert("RGB")
    if caixa:
        x0, y0, x1, y1 = caixa
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    if tam:
        im = cobrir(im, tam)
    return im


def cobrir(im, tam):
    w, h = tam
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def sombra(im, raio=28, opac=0.45, desl=(0, 14)):
    """Devolve (imagem maior com sombra, deslocamento do canto)."""
    pad = raio * 2
    a = im.getchannel("A")
    s = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sa = Image.new("L", s.size, 0)
    sa.paste(a.point(lambda v: int(v * opac)), (pad + desl[0], pad + desl[1]))
    s.putalpha(sa.filter(ImageFilter.GaussianBlur(raio)))
    s.alpha_composite(im, (pad, pad))
    return s, pad


# ------------------------------------------------------------------ ícones
@lru_cache(None)
def icone_chat(tam=84):
    im = Image.new("RGBA", (tam * 4, tam * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = tam * 4
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.23), fill=WA_VERDE)
    c, r = s / 2, s * 0.30
    d.ellipse((c - r, c - r - s * 0.02, c + r, c + r - s * 0.02), outline=(255, 255, 255), width=int(s * 0.055))
    d.polygon([(c - r * 0.85, c + r * 0.45), (c - r * 1.08, c + r * 1.08), (c - r * 0.35, c + r * 0.86)], fill=(255, 255, 255))
    return im.resize((tam, tam), Image.LANCZOS)


@lru_cache(None)
def icone_faciality(tam=84):
    im = Image.new("RGBA", (tam * 4, tam * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = tam * 4
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.23), fill=TA.INK)
    lg = TA.logo("branco", int(s * 0.52))
    im.alpha_composite(lg, ((s - lg.width) // 2, (s - lg.height) // 2))
    return im.resize((tam, tam), Image.LANCZOS)


# ------------------------------------------------------------------ notificação (estilo iOS, conteúdo sobre vidro)
def banner(icone, titulo, texto, hora="agora", w=980):
    """Conteúdo do banner (fundo transparente). O pos.py desenha o vidro fosco embaixo, no mesmo formato."""
    ft, fb, fh = F(35, "SemiBold"), F(34), F(28)
    ix, iy, it = 30, 30, 84
    xt = ix + it + 26
    larg = w - xt - 34
    linhas = quebrar(texto, fb, larg)[:3]
    h = max(iy + it + 30, 34 + 44 + len(linhas) * 44 + 30)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ic = icone_faciality(it) if icone == "faciality" else icone_chat(it)
    im.alpha_composite(ic, (ix, (h - it) // 2 if len(linhas) > 1 else iy))
    escrever(im, (xt, 32), titulo, ft, (15, 15, 18))
    escrever(im, (w - 34, 36), hora, fh, (110, 110, 118), "ra")
    for k, l in enumerate(linhas):
        escrever(im, (xt, 32 + 46 + k * 44), l, fb, (30, 30, 34))
    return im


# ------------------------------------------------------------------ status bar do celular
def status_bar(d, im, hora, escuro=True, y=46):
    cor = (255, 255, 255) if escuro else (10, 10, 10)
    escrever(im, (120, y), hora, F(46, "SemiBold"), cor, "ma")
    x = SW - 70
    d.rounded_rectangle((x - 62, y + 8, x, y + 38), radius=9, outline=cor, width=3)
    d.rounded_rectangle((x - 57, y + 13, x - 14, y + 33), radius=5, fill=cor)
    d.rectangle((x + 3, y + 17, x + 7, y + 29), fill=cor)
    for i in range(4):
        hh = 10 + i * 7
        d.rounded_rectangle((x - 150 + i * 14, y + 38 - hh, x - 141 + i * 14, y + 38), radius=2, fill=cor)


# ------------------------------------------------------------------ t04: print do grupo (cartão flutuante)
def cartao_grupo(p, views, thumb):
    """p 0..1 = entrada das partes; views = número mostrado; thumb = quadro do vídeo (PIL RGB)."""
    w = 860
    head = 128
    im = Image.new("RGBA", (w, 820), WA_FUNDO + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, head), fill=(246, 246, 246))
    d.line((0, head, w, head), fill=(222, 222, 222), width=2)
    escrever(im, (26, 34), "‹", F(64, "Medium"), (0, 122, 255))
    av = circulo(recorte("CASA_PISC", (0.25, 0.25, 0.75, 0.75)), 76)
    im.alpha_composite(av, (70, 26))
    escrever(im, (166, 26), "Turma da Piscina 🏖", F(36, "SemiBold"), (17, 17, 17))
    escrever(im, (166, 72), "Bruno, Camila, Larissa, Vanessa, você", F(27), WA_CINZA)
    # chip do dia
    chip = "Hoje"
    cw = largura(chip, F(26, "Medium")) + 36
    d.rounded_rectangle(((w - cw) / 2, head + 22, (w + cw) / 2, head + 68), radius=14, fill=(255, 255, 255))
    escrever(im, (w / 2, head + 30), chip, F(26, "Medium"), WA_CINZA, "ma")
    # bolha de vídeo da Camila
    a = saida(p / 0.25)
    if a > 0:
        bw, bx, by = 600, 24, head + 92
        bol = Image.new("RGBA", (bw, 560), (0, 0, 0, 0))
        db = ImageDraw.Draw(bol)
        db.rounded_rectangle((0, 0, bw - 1, 559), radius=18, fill=(255, 255, 255))
        escrever(bol, (18, 12), "Camila", F(29, "SemiBold"), (204, 64, 118))
        th = redondo(cobrir(thumb, (bw - 16, 352)), 12)
        bol.alpha_composite(th, (8, 54))
        cx, cy = bw // 2, 54 + 176
        db.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=(0, 0, 0, 120))
        db.polygon([(cx - 15, cy - 25), (cx - 15, cy + 25), (cx + 27, cy)], fill=(255, 255, 255))
        escrever(bol, (24, 54 + 352 - 46), "▶ 0:47", F(26, "SemiBold"), (255, 255, 255))
        escrever(bol, (18, 418), "O ficante acabado Vanessa 💀", F(33), (17, 17, 17))
        escrever(bol, (bw - 18, 470), "08:02", F(24), WA_CINZA, "ra")
        escrever(bol, (18, 466), f"👁 {views} visualizações", F(28, "SemiBold"), (0, 150, 90))
        bol = redondo(bol, 18)
        y = by + int((1 - a) * 40)
        bol.putalpha(bol.getchannel("A").point(lambda v: int(v * min(1, a * 1.4))))
        im.alpha_composite(bol, (bx, y))
        # reações
        b = volta((p - 0.45) / 0.2)
        if b > 0:
            rx, ry = bx + 26, by + 560 - 10
            rw = 170
            r = Image.new("RGBA", (rw, 58), (0, 0, 0, 0))
            ImageDraw.Draw(r).rounded_rectangle((0, 0, rw - 1, 57), radius=29, fill=(255, 255, 255), outline=(230, 230, 230), width=2)
            escrever(r, (16, 10), "😂💀 31", F(30, "SemiBold"), (60, 60, 60))
            s = max(0.01, b)
            r = r.resize((max(1, int(rw * s)), max(1, int(58 * s))), Image.LANCZOS)
            im.alpha_composite(r, (rx, ry))
    return redondo(im, 34)


# ------------------------------------------------------------------ h2_t03: o vídeo enviado no grupo
def bolha_enviada(p):
    w = 560
    im = Image.new("RGBA", (w, 196), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 195), radius=26, fill=(255, 255, 255, 240))
    escrever(im, (26, 18), "Turma da Piscina 🏖", F(30, "SemiBold"), (17, 17, 17))
    d.rounded_rectangle((20, 70, w - 20, 176), radius=18, fill=WA_SAIDA)
    escrever(im, (42, 96), "🎥 Vídeo · 0:47", F(34, "Medium"), (17, 60, 30))
    ok = p > 0.35
    escrever(im, (w - 42, 104), "08:01 ✓✓" if ok else "08:01 ✓", F(26), WA_AZUL if ok else WA_CINZA, "ra")
    return im


# ------------------------------------------------------------------ t09: o vídeo da piscina tocando no celular
def tela_video_grupo(quadro, prog, views=98, pausado=False):
    t = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    t.alpha_composite(cobrir(quadro, (SW, SH)).convert("RGBA"))
    d = ImageDraw.Draw(t)
    grad = Image.linear_gradient("L").resize((SW, 420))
    topo = Image.new("RGBA", (SW, 420), (0, 0, 0, 255))
    topo.putalpha(grad.transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.75)))
    t.alpha_composite(topo, (0, 0))
    base = Image.new("RGBA", (SW, 620), (0, 0, 0, 255))
    base.putalpha(Image.linear_gradient("L").resize((SW, 620)).point(lambda v: int(v * 0.85)))
    t.alpha_composite(base, (0, SH - 620))
    status_bar(d, t, "22:47")
    escrever(t, (40, 150), "‹", F(80, "Medium"), (255, 255, 255))
    av = circulo(recorte("CAM_PISC", (0.3, 0.05, 0.7, 0.35)), 92)
    t.alpha_composite(av, (110, 140))
    escrever(t, (224, 142), "Camila", F(44, "SemiBold"), (255, 255, 255))
    escrever(t, (224, 196), "Turma da Piscina 🏖 · sábado", F(32), (220, 220, 220))
    escrever(t, (60, SH - 430), "O ficante acabado Vanessa 💀", F(52, "SemiBold"), (255, 255, 255))
    escrever(t, (60, SH - 350), f"👁 {views} visualizações", F(40, "Medium"), (230, 230, 230))
    y = SH - 250
    d.rounded_rectangle((60, y, SW - 60, y + 10), radius=5, fill=(255, 255, 255, 90))
    d.rounded_rectangle((60, y, 60 + max(12, int((SW - 120) * prog)), y + 10), radius=5, fill=(255, 255, 255))
    cx = 60 + int((SW - 120) * prog)
    d.ellipse((cx - 16, y - 11, cx + 16, y + 21), fill=(255, 255, 255))
    seg = int(47 * prog)
    escrever(t, (60, y + 34), f"0:{seg:02d}", F(34), (230, 230, 230))
    escrever(t, (SW - 60, y + 34), "0:47", F(34), (230, 230, 230), "ra")
    if pausado:
        cx, cy = SW // 2, SH // 2
        d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=(0, 0, 0, 120))
        d.rectangle((cx - 34, cy - 45, cx - 12, cy + 45), fill=(255, 255, 255))
        d.rectangle((cx + 12, cy - 45, cx + 34, cy + 45), fill=(255, 255, 255))
    return t


# ------------------------------------------------------------------ t08: o app do Gabriel
def _topo(t, d, olho, titulo, destaque):
    mx = 76
    lg = TA.logo("escuro", 58)
    t.paste(lg, (mx, 170), lg)
    escrever(t, (mx + lg.width + 22, 168), "Faciality", F(50, "SemiBold"), TA.INK)
    d.line((0, 268, SW, 268), fill=TA.LINE, width=3)
    escrever(t, (mx, 312), olho.upper(), F(30, "Medium"), TA.INK3)
    escrever(t, (mx, 360), titulo, F(78, "SemiBold", True), TA.INK)
    escrever(t, (mx, 450), destaque, F(78, "SemiBold", True), TA.EMPH)
    return mx, 580


def _foto(t, d, im, x, y, w, h, tag):
    t.paste(redondo(cobrir(im, (w, h)), 22), (x, y), redondo(cobrir(im, (w, h)), 22))
    f = F(28, "SemiBold")
    tw = largura(tag, f)
    d.rounded_rectangle((x + 18, y + 18, x + 18 + tw + 32, y + 66), radius=12, fill=(255, 255, 255))
    escrever(t, (x + 34, y + 26), tag, f, TA.INK)


def tela_gabriel(p):
    """p 0..1 sobre a janela da tela: antes e depois (0-0.42), protocolo (0.42-0.78), tira-dúvidas (0.78-1)."""
    t = Image.new("RGB", (SW, SH), TA.PAPER)
    d = ImageDraw.Draw(t)
    status_bar(d, t, "21:12", escuro=False)
    if p < 0.42:
        mx, y = _topo(t, d, "Relatório · Gabriel", "Meu antes", "e depois")
        lado = (SW - 2 * mx - 24) // 2
        alto = int(lado * 1.42)
        a = recorte("GAB_ANTES", (0.12, 0.02, 0.88, 0.62))
        b = recorte("GAB", (0.12, 0.02, 0.88, 0.62))
        _foto(t, d, a, mx, y, lado, alto, "FACULDADE")
        e = saida(p / 0.12)
        if e > 0:
            dep = Image.new("RGB", (lado, alto), TA.PAPER)
            x0 = mx + lado + 24
            _foto(t, d, b, x0, y, lado, alto, "HOJE")
            if e < 1:   # cortina revelando o "hoje"
                d.rectangle((x0 + int(lado * e), y, x0 + lado, y + alto), fill=TA.PAPER)
        yy = y + alto + 50
        for k, (o, v) in enumerate((("PONTUAÇÃO", "6,1  →  8,7"), ("TEMPO", "4 meses"))):
            x = mx + k * (lado + 24)
            d.rounded_rectangle((x, yy, x + lado, yy + 200), radius=22, fill=TA.SURFACE)
            escrever(t, (x + 34, yy + 36), o, F(28, "Medium"), TA.INK3)
            escrever(t, (x + 34, yy + 98), v, F(54, "SemiBold", True), TA.INK)
        return t
    if p < 0.78:
        q = (p - 0.42) / 0.36
        mx, y = _topo(t, d, "Protocolo · Gabriel", "Seu protocolo", "personalizado")
        itens = [("H", "Corte", "Fade baixo, topo alinhado"), ("J", "Barba", "Desenhada no ângulo do maxilar"),
                 ("EY", "Sobrancelha", "Abrir o olhar, sem afinar"), ("P", "Postura", "Queixo nivelado, ombros atrás"),
                 ("S", "Pele", "3 produtos, na ordem certa")]
        for k, (cod, tit, sub) in enumerate(itens):
            a = saida((q - k * 0.13) / 0.22)
            if a <= 0:
                continue
            yy = y + k * 300 + int((1 - a) * 40)
            card = Image.new("RGB", (SW - 2 * mx, 260), TA.SURFACE)
            dc = ImageDraw.Draw(card)
            dc.rounded_rectangle((34, 60, 174, 200), radius=22, fill=TA.PAPER)
            escrever(card, (104, 104), cod, F(46, "SemiBold"), TA.ACCENT, "ma")
            escrever(card, (210, 62), tit, F(54, "SemiBold", True), TA.INK)
            escrever(card, (210, 142), sub, F(38), TA.INK2)
            card = redondo(card, 26)
            fundo = t.crop((mx, yy, mx + card.width, yy + card.height)).convert("RGBA")
            t.paste(Image.blend(fundo, card, a).convert("RGB"), (mx, yy), card)
        return t
    q = (p - 0.78) / 0.22
    mx, y = _topo(t, d, "Equipe Faciality", "Tira-dúvidas", "com a equipe")
    msgs = [(False, "Oi, Gabriel! Vi tuas fotos novas. A barba ficou no ponto certo 👏"),
            (True, "Valeu! Posso manter o mesmo corte no verão?"),
            (False, "Pode sim. Só sobe um pouco o degradê.")]
    yy = y
    for k, (meu, txt) in enumerate(msgs):
        a = saida((q - k * 0.25) / 0.3)
        if a <= 0:
            continue
        f = F(42)
        linhas = quebrar(txt, f, 700)
        bw = int(max(largura(l, f) for l in linhas)) + 64
        bh = len(linhas) * 58 + 44
        bol = Image.new("RGBA", (bw, bh), TA.ACCENT if meu else TA.SURFACE2)
        for i, l in enumerate(linhas):
            escrever(bol, (32, 22 + i * 58), l, f, (255, 255, 255) if meu else TA.INK)
        bol = redondo(bol, 30)
        x = SW - mx - bw if meu else mx
        t.paste(bol, (x, yy + int((1 - a) * 30)), bol)
        yy += bh + 36
    return t


# ------------------------------------------------------------------ t11: tela de bloqueio e conversa com a Bia
MSG_BIA = "Tô pronta. Chega comigo de mão dada, que eu quero ver a cara dela 😈"


def _fundo_bloqueio():
    im = recorte("APTO_SALA", None, (SW, SH)).filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(im).astype(np.float32) * 0.55
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


_BLOQ = None


def tela_bloqueio(p_notif):
    global _BLOQ
    if _BLOQ is None:
        _BLOQ = _fundo_bloqueio()
    t = _BLOQ.copy()
    d = ImageDraw.Draw(t)
    status_bar(d, t, "", escuro=True)
    escrever(t, (SW / 2, 230), "sábado, 14 de dezembro", F(46, "Medium"), (255, 255, 255), "ma")
    escrever(t, (SW / 2, 290), "20:41", F(250, "SemiBold", True), (255, 255, 255), "ma")
    if p_notif > 0:
        a = volta(p_notif / 0.35, 1.2)
        bw = SW - 80
        bn = banner("chat", "Bia ❤", MSG_BIA, "agora", bw)
        caixa = Image.new("RGBA", bn.size, (245, 245, 245, 235))
        caixa = redondo(caixa, 44)
        caixa.alpha_composite(bn)
        s = 0.86 + 0.14 * a
        caixa = caixa.resize((int(bn.width * s), int(bn.height * s)), Image.LANCZOS)
        caixa.putalpha(caixa.getchannel("A").point(lambda v: int(v * min(1, p_notif / 0.15))))
        t.alpha_composite(caixa, ((SW - caixa.width) // 2, 720 + int((1 - a) * 60)))
    escrever(t, (SW / 2, SH - 120), "Deslize para abrir", F(34), (230, 230, 230), "ma")
    return t


def tela_chat_bia():
    t = Image.new("RGBA", (SW, SH), WA_FUNDO + (255,))
    d = ImageDraw.Draw(t)
    d.rectangle((0, 0, SW, 300), fill=(246, 246, 246))
    status_bar(d, t, "20:41", escuro=False)
    escrever(t, (40, 150), "‹", F(80, "Medium"), (0, 122, 255))
    av = circulo(recorte("BIA_CASA", (0.25, 0.05, 0.75, 0.42)), 110)
    t.alpha_composite(av, (110, 150))
    escrever(t, (246, 158), "Bia ❤", F(52, "SemiBold"), (17, 17, 17))
    escrever(t, (246, 220), "online", F(36), WA_CINZA)
    d.line((0, 300, SW, 300), fill=(222, 222, 222), width=3)
    y = 380

    def bolha(txt, meu, hora, y):
        f = F(48)
        linhas = quebrar(txt, f, 760)
        bw = int(max(largura(l, f) for l in linhas)) + 70
        bw = max(bw, 330)
        bh = len(linhas) * 64 + 96
        b = Image.new("RGBA", (bw, bh), (WA_SAIDA if meu else (255, 255, 255)) + (255,))
        for i, l in enumerate(linhas):
            escrever(b, (34, 24 + i * 64), l, f, (17, 17, 17))
        escrever(b, (bw - 30, bh - 52), hora + (" ✓✓" if meu else ""), F(30), WA_AZUL if meu else WA_CINZA, "ra")
        b = redondo(b, 28)
        x = SW - 40 - bw if meu else 40
        t.alpha_composite(b, (x, y))
        return y + bh + 26

    cw = largura("Hoje", F(32, "Medium")) + 44
    d.rounded_rectangle(((SW - cw) / 2, y, (SW + cw) / 2, y + 60), radius=18, fill=(255, 255, 255))
    escrever(t, (SW / 2, y + 12), "Hoje", F(32, "Medium"), WA_CINZA, "ma")
    y += 100
    y = bolha("Passo aí 20h50. Mesa no Lume às 21h 🍷", True, "19:02", y)
    y = bolha(MSG_BIA, False, "20:41", y)
    return t


# ------------------------------------------------------------------ v03: mapa da sobrancelha (celular na bancada)
def tela_sobrancelha():
    t = Image.new("RGB", (SW, SH), TA.PAPER)
    d = ImageDraw.Draw(t)
    status_bar(d, t, "22:15", escuro=False)
    mx, y = _topo(t, d, "Protocolo · semana 2", "Mapa da", "sobrancelha")
    ph = 760
    foto = recorte("RAF_CORTE", (0.30, 0.17, 0.70, 0.36), (SW - 2 * mx, ph))
    t.paste(redondo(foto, 26), (mx, y), redondo(foto, 26))
    # guias (início, arco, fim) por cima da foto
    for fx, cor in ((0.30, (255, 255, 255)), (0.47, (255, 214, 0)), (0.62, (255, 255, 255))):
        x = mx + int((SW - 2 * mx) * fx)
        for yy in range(y + 40, y + ph - 40, 34):
            d.line((x, yy, x, yy + 18), fill=cor, width=5)
    yy = y + ph + 50
    for k, (n, txt) in enumerate((("1", "Início alinhado com a narina"), ("2", "Arco acima da íris"), ("3", "Tirar só os fios de baixo"))):
        d.rounded_rectangle((mx, yy, SW - mx, yy + 150), radius=22, fill=TA.SURFACE)
        d.ellipse((mx + 30, yy + 37, mx + 106, yy + 113), fill=TA.ACCENT)
        escrever(t, (mx + 68, yy + 50), n, F(42, "SemiBold"), (255, 255, 255), "ma")
        escrever(t, (mx + 140, yy + 50), txt, F(44, "Medium"), TA.INK)
        yy += 176
    return t


# ------------------------------------------------------------------ CTA: análise com 160 marcadores (rosto do antes)
_MALHA = None


def _malha():
    """160 pontos do próprio rosto (MediaPipe) em fração da foto recortada."""
    global _MALHA
    if _MALHA is not None:
        return _MALHA
    im = recorte("RAF_URB", (0.14, 0.03, 0.86, 0.58))
    pts = []
    try:
        import mediapipe as mp
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=TA._MODELO_ROSTO)))
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(im))))
        if r.face_landmarks:
            lm = r.face_landmarks[0]
            idx = np.linspace(0, len(lm) - 1, 160).astype(int)
            pts = [(lm[i].x, lm[i].y) for i in idx]
    except Exception as e:
        print("mediapipe:", e)
    if not pts:
        rng = np.random.default_rng(3)
        pts = [(0.5 + 0.28 * np.cos(a) * r, 0.47 + 0.36 * np.sin(a) * r) for a, r in zip(rng.uniform(0, 6.28, 160), rng.uniform(0, 1, 160))]
    order = np.argsort([y for _, y in pts])
    _MALHA = (im, [pts[i] for i in order])
    return _MALHA


def tela_analise(p):
    im, pts = _malha()
    t = Image.new("RGB", (SW, SH), TA.PAPER)
    d = ImageDraw.Draw(t)
    status_bar(d, t, "08:12", escuro=False)
    mx, y = _topo(t, d, "Análise facial · Rafael", "Analisando", "seu rosto")
    fw = SW - 2 * mx
    fh = int(fw * 1.12)
    foto = cobrir(im, (fw, fh))
    t.paste(redondo(foto, 26), (mx, y), redondo(foto, 26))
    n = int(160 * suave(p / 0.85))
    for k, (px, py) in enumerate(pts[:n]):
        cx, cy = mx + px * fw, y + py * fh
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 255, 255), outline=TA.ACCENT, width=3)
    yv = y + fh * ((p * 1.7) % 1.0)
    d.rectangle((mx, yv - 3, mx + fw, yv + 3), fill=(255, 255, 255))
    yy = y + fh + 44
    d.rounded_rectangle((mx, yy, SW - mx, yy + 190), radius=24, fill=TA.SURFACE)
    escrever(t, (mx + 40, yy + 34), "MARCADORES AVALIADOS", F(30, "Medium"), TA.INK3)
    escrever(t, (mx + 40, yy + 86), f"{n} / 160", F(72, "SemiBold", True), TA.INK)
    yy += 230
    for k, it in enumerate(("Formato do rosto", "Mandíbula", "Pele", "Proporções")):
        ok = p > 0.25 + k * 0.17
        d.rounded_rectangle((mx, yy, SW - mx, yy + 116), radius=22, fill=TA.SURFACE)
        escrever(t, (mx + 40, yy + 34), it, F(44, "Medium"), TA.INK if ok else TA.INK3)
        if ok:
            escrever(t, (SW - mx - 40, yy + 38), "✓ AVALIADO", F(32, "SemiBold"), TA.OK, "ra")
        yy += 136
    return t


# ------------------------------------------------------------------ t07: interface da câmera (pt-BR)
def camera_ui(miniatura=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 150), fill=(0, 0, 0, 255))
    d.rectangle((0, 1500, W, H), fill=(0, 0, 0, 255))
    # topo: flash, seta, live
    d.ellipse((60, 52, 112, 104), outline=(255, 255, 255), width=4)
    d.polygon([(90, 60), (74, 82), (88, 82), (80, 98), (98, 74), (84, 74)], fill=(255, 255, 255))
    d.polygon([(W / 2 - 22, 88), (W / 2, 68), (W / 2 + 22, 88)], outline=(255, 255, 255), width=4)
    d.ellipse((W - 112, 52, W - 60, 104), outline=(255, 255, 255), width=4)
    d.ellipse((W - 96, 68, W - 76, 88), fill=(255, 255, 255))
    modos = ["CINEMA", "VÍDEO", "FOTO", "RETRATO", "PANO"]
    f = F(34, "SemiBold")
    centro = W / 2
    wf = largura("FOTO", f)
    x = centro - wf / 2 - largura("CINEMA", f) - largura("VÍDEO", f) - 2 * 56
    for m in modos:
        escrever(im, (x, 1556), m, f, (255, 204, 0) if m == "FOTO" else (255, 255, 255))
        x += largura(m, f) + 56
    cy = 1752
    d.ellipse((W / 2 - 92, cy - 92, W / 2 + 92, cy + 92), outline=(255, 255, 255), width=10)
    d.ellipse((W / 2 - 74, cy - 74, W / 2 + 74, cy + 74), fill=(255, 255, 255))
    if miniatura is not None:
        th = redondo(cobrir(miniatura, (104, 104)), 14)
        im.alpha_composite(th, (110, cy - 52))
    else:
        d.rounded_rectangle((110, cy - 52, 214, cy + 52), radius=14, fill=(60, 60, 60))
    d.ellipse((W - 214, cy - 52, W - 110, cy + 52), fill=(40, 40, 40))
    d.arc((W - 194, cy - 32, W - 130, cy + 32), 200, 340, fill=(255, 255, 255), width=6)
    d.arc((W - 194, cy - 32, W - 130, cy + 32), 20, 160, fill=(255, 255, 255), width=6)
    d.polygon([(W - 136, cy - 26), (W - 122, cy - 10), (W - 144, cy - 8)], fill=(255, 255, 255))
    d.polygon([(W - 188, cy + 26), (W - 202, cy + 10), (W - 180, cy + 8)], fill=(255, 255, 255))
    return im


# ------------------------------------------------------------------ cartelas de capítulo
def cartela_capitulo(txt, sub, p, dur):
    """p em segundos desde o início; dur = duração total."""
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    ent = saida(p / 0.55)
    sai = 1 - suave((p - (dur - 0.4)) / 0.4)
    a = min(ent, sai)
    if a <= 0:
        return im
    f = F(96, "Bold", True)
    esp = 10 + 10 * ent
    larg = sum(ImageDraw.Draw(im).textlength(c, font=f) for c in txt) + esp * (len(txt) - 1)
    x = (W - larg) / 2
    s = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(s)
    xx = x
    for c in txt:
        ds.text((xx, 96), c, font=f, fill=(0, 0, 0, 170))
        xx += ds.textlength(c, font=f) + esp
    s = s.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(s)
    d = ImageDraw.Draw(im)
    for c in txt:
        d.text((x, 90), c, font=f, fill=(255, 255, 255, 255))
        x += d.textlength(c, font=f) + esp
    lw = int(260 * ent)
    d.rectangle((W / 2 - lw / 2, 232, W / 2 + lw / 2, 236), fill=(255, 255, 255, 230))
    if sub:
        escrever(im, (W / 2 + 2, 262), sub, F(40, "Medium"), (0, 0, 0, 140), "ma")
        escrever(im, (W / 2, 258), sub, F(40, "Medium"), (255, 255, 255, 235), "ma")
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


# ------------------------------------------------------------------ CTA: chips do produto
def chip(txt, escuro=False, check=False, tam=44, logo=False):
    f = F(tam, "SemiBold")
    pad = int(tam * 0.7)
    extra = int(tam * 1.1) if (check or logo) else 0
    w = int(largura(txt, f)) + 2 * pad + extra
    h = int(tam * 2.0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=(TA.INK + (240,)) if escuro else (255, 255, 255, 245))
    x = pad
    if check:
        r = int(tam * 0.42)
        cy = h // 2
        d.ellipse((x, cy - r, x + 2 * r, cy + r), fill=TA.OK)
        d.line([(x + r * 0.5, cy), (x + r * 0.9, cy + r * 0.4), (x + r * 1.5, cy - r * 0.45)], fill=(255, 255, 255), width=max(3, tam // 10))
        x += extra
    if logo:
        lg = TA.logo("branco" if escuro else "escuro", int(tam * 0.9))
        im.alpha_composite(lg, (x, (h - lg.height) // 2))
        x += extra
    escrever(im, (x, (h - tam) // 2 - int(tam * 0.12)), txt, f, (255, 255, 255) if escuro else TA.INK)
    return im


def cartao_oferta(t):
    """t = segundos desde o início da cartela (410,3 s no filme). Sincronizado com a narração."""
    w, h = 940, 760
    im = Image.new("RGBA", (w, h), (255, 255, 255, 250))
    d = ImageDraw.Draw(im)
    lg = TA.logo("escuro", 54)
    im.alpha_composite(lg, (56, 54))
    escrever(im, (56 + lg.width + 18, 50), "Faciality", F(48, "SemiBold"), TA.INK)
    f_eb = F(28, "SemiBold")
    eb = "OFERTA POR TEMPO LIMITADO"
    ew = largura(eb, f_eb) + 40
    d.rounded_rectangle((w - 56 - ew, 52, w - 56, 104), radius=26, fill=(255, 236, 200))
    escrever(im, (w - 56 - ew / 2, 62), eb, f_eb, (150, 84, 0), "ma")
    # De R$ 217 (risco desenhado em 411,5 s)
    f_de = F(64, "Medium", True)
    escrever(im, (56, 170), "de", F(40, "Medium"), TA.INK3)
    x0 = 56 + 74
    wde = escrever(im, (x0, 150), "R$ 217", f_de, TA.INK3)
    r = saida((t - 1.15) / 0.35)
    if r > 0:
        d.line((x0 - 6, 196, x0 - 6 + (wde + 12) * r, 186), fill=(220, 40, 40), width=8)
    # por R$ 97 (entra em 412,8 s)
    a = volta((t - 2.55) / 0.45, 1.8)
    if a > 0.08 and t > 2.55:
        f_por = F(210, "Black", True)
        txt = "R$ 97"
        lay = Image.new("RGBA", (w, 280), (0, 0, 0, 0))
        escrever(lay, (56 + 82, 10), txt, f_por, TA.INK)
        escrever(lay, (56, 108), "por", F(40, "Medium"), TA.INK3)
        s = max(0.05, a)
        lay = lay.resize((int(w * s), int(280 * s)), Image.LANCZOS)
        im.alpha_composite(lay, (int((w - lay.width) * 0.0), 250 + int((1 - s) * 120)))
    y = 560
    for k, (txt, t0) in enumerate((("Pagamento único", 4.1), ("7 dias de garantia", 5.3))):
        b = saida((t - t0) / 0.35)
        if b <= 0:
            continue
        c = chip(txt, escuro=False, check=True, tam=36)
        cbg = Image.new("RGBA", c.size, (0, 0, 0, 0))
        ImageDraw.Draw(cbg).rounded_rectangle((0, 0, c.width - 1, c.height - 1), radius=c.height // 2, fill=TA.SURFACE2)
        cbg.alpha_composite(c)
        x = 56 if k == 0 else 56 + 420
        cbg.putalpha(cbg.getchannel("A").point(lambda v: int(v * b)))
        im.alpha_composite(cbg, (x, y + int((1 - b) * 20)))
    escrever(im, (56, 680), "faciality.com.br", F(34, "Medium"), TA.INK3)
    return redondo(im, 44)


def seta_link(t):
    """'Link aqui embaixo' com seta que quica (a partir de 417,3 s)."""
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    a = saida(t / 0.3)
    if a <= 0:
        return im
    c = chip("Link aqui embaixo", escuro=True, tam=48)
    im.alpha_composite(c, ((W - c.width) // 2, 10))
    d = ImageDraw.Draw(im)
    q = 22 * abs(np.sin(t * 6.0))
    cx, cy = W / 2, 150 + q
    d.polygon([(cx - 46, cy), (cx + 46, cy), (cx, cy + 62)], fill=(255, 255, 255))
    d.rectangle((cx - 14, cy - 50, cx + 14, cy + 2), fill=(255, 255, 255))
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def frase_final(t, dur):
    """'Quem decide como o mundo te vê é você.' grande, palavra por palavra."""
    im = Image.new("RGBA", (W, 600), (0, 0, 0, 0))
    pal = [("Quem", 0.0), ("decide", 0.2), ("como", 0.8), ("o", 1.0), ("mundo", 1.1), ("te", 1.4), ("vê", 1.6), ("é", 2.4), ("você.", 2.5)]
    linhas = [pal[:3], pal[3:7], pal[7:]]
    f = F(104, "Bold", True)
    sai = 1 - suave((t - (dur - 0.45)) / 0.45)
    for li, ln in enumerate(linhas):
        txt = " ".join(p for p, _ in ln)
        larg = largura(txt, f)
        x = (W - larg) / 2
        for p, t0 in ln:
            a = saida((t - t0) / 0.3) * sai
            if a > 0:
                cor = (255, 214, 0) if p == "você." else (255, 255, 255)
                lay = Image.new("RGBA", (int(largura(p, f)) + 20, 140), (0, 0, 0, 0))
                escrever(lay, (0, 0), p, f, cor)
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
                im.alpha_composite(lay, (int(x), 40 + li * 150 + int((1 - a) * 24)))
            x += largura(p + " ", f)
    return im


def cartela_fim(t):
    im = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
    a = saida(t / 0.6)
    lg = TA.logo("branco", int(170 * (0.85 + 0.15 * a)))
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lg, ((W - lg.width) // 2, 40))
    b = saida((t - 0.25) / 0.5)
    if b > 0:
        lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        escrever(lay, (W / 2, 0), "Faciality", F(110, "Bold", True), (255, 255, 255), "ma")
        escrever(lay, (W / 2, 150), "Análise facial com especialistas reais", F(42, "Medium"), (220, 220, 220), "ma")
        escrever(lay, (W / 2, 216), "faciality.com.br", F(42, "SemiBold"), (255, 214, 0), "ma")
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * b)))
        im.alpha_composite(lay, (0, 260 + int((1 - b) * 30)))
    return im


if __name__ == "__main__":
    out = BASE / "render" / "pos" / "previas"
    out.mkdir(parents=True, exist_ok=True)
    thumb = Image.new("RGB", (600, 400), (90, 120, 140))
    prev = [
        ("banner", banner("chat", "Turma da Piscina 🏖", "Bruno: Jantar da turma sábado 14/12, 21h, no Lume 🍷")),
        ("banner2", banner("faciality", "Faciality", "Lembrete de postura: queixo nivelado e ombros para trás.")),
        ("grupo", cartao_grupo(1.0, 98, thumb)),
        ("enviada", bolha_enviada(1.0)),
        ("video", tela_video_grupo(thumb, 0.4)),
        ("gab1", tela_gabriel(0.3)), ("gab2", tela_gabriel(0.7)), ("gab3", tela_gabriel(1.0)),
        ("bloq", tela_bloqueio(1.0)), ("chat", tela_chat_bia()), ("sobr", tela_sobrancelha()),
        ("analise", tela_analise(0.7)), ("camera", camera_ui()), ("cap", cartela_capitulo("SEMANA 1", "o corte", 1.0, 2.2)),
        ("chip", chip("160+ marcadores do rosto", check=True)), ("oferta", cartao_oferta(7.0)), ("seta", seta_link(0.5)),
        ("frase", frase_final(3.0, 3.0)), ("fim", cartela_fim(2.0)),
    ]
    for n, im in prev:
        bg = Image.new("RGBA", im.size, (40, 60, 70, 255))
        bg.alpha_composite(im.convert("RGBA"))
        bg.convert("RGB").save(out / f"{n}.jpg", quality=88)
    print(out)
