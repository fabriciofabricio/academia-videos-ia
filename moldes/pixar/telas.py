"""Telas de celular, tablet e TV: arte por código encaixada na tela verde do take. TELAS[nome](w, h, p) -> imagem RGB; p vai de 0 a 1 no plano.
  python telas.py            prévia de todas -> render/telas/
  python telas.py ENTRADA.mp4 SAIDA.mp4 nome
Escreva aqui as telas do seu roteiro (função nova + linha no TELAS) e use tela="nome" no plano, no filme.py.
Regras: texto grande (o celular ocupa um terço do quadro), poucas palavras, e só promessa que está no site do produto.
Telas mais ricas para copiar (post, conversa, agendamento, análise): moldes/seedance/exemplos/ia13/."""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from comum import B, saida_video
import rastreio as RT

PAPEL, TINTA, CINZA = (250, 249, 246), (24, 24, 27), (110, 110, 118)


def fonte(tam, peso="Bold"): return ImageFont.truetype(str(B / f"fontes/Inter-{peso}.ttf"), int(tam))


def centro(d, w, y, txt, f, cor): d.text((w / 2, y), txt, font=f, fill=cor, anchor="ma")


def cobrir(im, w, h):
    k = max(w / im.width, h / im.height); im = im.convert("RGB").resize((max(w, round(im.width * k)), max(h, round(im.height * k))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))


def imagem(rel):
    """uma imagem pronta do projeto (print do app, foto) preenchendo a tela"""
    return lambda w, h, p: cobrir(Image.open(B / rel), w, h)


def video(rel, ini=0.0, fim=2.0):
    """um trecho de vídeo do projeto rodando dentro da tela: tela viva em vez de imagem parada"""
    q = []
    def f(w, h, p):
        if not q:
            c = cv2.VideoCapture(str(B / rel)); fps = c.get(5); c.set(1, round(ini * fps))
            while c.isOpened() and len(q) < (fim - ini) * fps:
                ok, i = c.read()
                if not ok: break
                q.append(Image.fromarray(cv2.cvtColor(i, cv2.COLOR_BGR2RGB)))
        return cobrir(q[min(len(q) - 1, int(p * len(q)))], w, h)
    return f


def marca(w, h, p):
    """logo, nome e botão, com os dados do marca.json do projeto"""
    from kit.config import marca as ler_marca
    M = ler_marca(B); t = Image.new("RGB", (w, h), PAPEL); d = ImageDraw.Draw(t); lg = M.get("_logo_escuro") or M.get("_logo")
    if lg and Path(lg).exists() and not lg.endswith(".svg"):
        i = Image.open(lg).convert("RGBA"); i.thumbnail((int(w * .5), int(h * .16))); t.paste(i, ((w - i.width) // 2, int(h * .24)), i)
    f = fonte(w * .13)
    while d.textlength(M["nome"], font=f) > w * .86: f = fonte(f.size - 2)
    centro(d, w, h * .43, M["nome"], f, TINTA); r = int(h * .0375); y = int(h * .70); d.rounded_rectangle((w * .11, y, w * .89, y + 2 * r), radius=r, fill=TINTA)
    centro(d, w, y + r * .55, "Saiba mais", fonte(w * .066, "SemiBold"), (255, 255, 255)); return t


def comentarios(w, h, p):
    """lista de comentários subindo: troque pelos do seu roteiro (personagens da história, nunca depoimento inventado de cliente real)"""
    t = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(t); y = h * .10 - p * h * .12
    centro(d, w, h * .03, "Comentários", fonte(w * .055), TINTA)
    for nome, txt in (("vizinha.do.3", "Gente, o que aconteceu com ele?"), ("primo.gui", "Mudou até o jeito de andar"), ("dona.lu", "Eu vi de perto, é verdade")):
        y += h * .13; d.ellipse((w * .06, y, w * .17, y + w * .11), fill=(214, 206, 196)); d.text((w * .21, y - h * .004), nome, font=fonte(w * .04, "SemiBold"), fill=CINZA)
        for k, l in enumerate(quebrar(d, txt, fonte(w * .055, "Medium"), w * .72)): d.text((w * .21, y + h * .026 + k * w * .068), l, font=fonte(w * .055, "Medium"), fill=TINTA)
    return t


def quebrar(d, txt, f, larg):
    L = [""]
    for p in txt.split():
        if d.textlength((L[-1] + " " + p).strip(), font=f) > larg: L.append("")
        L[-1] = (L[-1] + " " + p).strip()
    return L


TELAS = {"marca": marca, "comentarios": comentarios}      # "post": imagem("imagens/tela_post.png"), "story": video("seedance/takes/....mp4", .2, 2)


def encaixar(ent, sai, nome, p0=0.0, p1=1.0):
    """põe a tela `nome` na área verde do vídeo, quadro a quadro, com o foco, o brilho e o grão da câmera do take"""
    w, h, r, fps = RT.info(ent); cv, ach, Q, fps = RT.rastrear(ent); com = [i for i, q in enumerate(Q) if q is not None]
    if not com: raise SystemExit(f"{Path(ent).name}: não achei a tela verde. Confira no take: python rastreio.py {ent} --folha folha.jpg")
    lado = lambda a, b: np.median([np.linalg.norm(Q[i][a] - Q[i][b]) for i in com]); cw = 900; ch = int(cw * lado(3, 0) / max(lado(1, 0), 1)); med = {}
    for i in com:      # medidas da câmera por trecho (mediana: o foco e a luz mudam devagar)
        viz = [a for a in ach[max(0, i - 12):i + 13] if a is not None] or [a for a in ach if a is not None]; med[i] = {k: float(np.median([a[k] for a in viz])) for k in ("L", "sigma", "ruido", "brilho")}
    borda = RT.candidatos_borda(Q); cache = {}; g = saida_video(sai, w, h, 12); n = 0
    for i, fr in enumerate(RT.ler(ent, w, h)):
        if Q[i] is None and i in borda and RT.tem_verde(fr, borda[i], cv): Q[i] = borda[i]; med[i] = med[min(med, key=lambda k: abs(k - i))]      # aparelho girando rápido
        if Q[i] is not None:
            fr = fr.copy(); p = round(p0 + (p1 - p0) * min(1, max(0, (i - com[0]) / max(1, com[-1] - com[0]))), 2)
            if p not in cache: cache[p] = np.asarray(TELAS[nome](cw, ch, p).convert("RGB"))
            a, b = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; vel = (b - a).mean(0) / 2 if a is not None and b is not None else None
            RT.compor(fr, Q[i], cache[p], cv, med[i], vel, semente=i); n += 1
        g.stdin.write(np.ascontiguousarray(fr[..., ::-1]).tobytes())
    g.stdin.close(); g.wait(); return n


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3: print(encaixar(*a), "quadros com a tela")
    else:
        o = B / "render/telas"; o.mkdir(parents=True, exist_ok=True)
        for n, f in TELAS.items():
            try: [f(540, 1170, p).save(o / f"{n}_{int(p * 10)}.jpg", quality=88) for p in (.3, 1.0)]
            except SystemExit as e: print(f"{n}: {e}")
        print("olhe:", o)
