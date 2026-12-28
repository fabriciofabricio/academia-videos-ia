"""Legenda em que a palavra falada fica AMARELA e dá um pulo, em sincronia com a voz. Branca, negrito, maiúscula, sombra macia, 1 a 4 palavras por vez."""
import re
from PIL import ImageFont
from comum import B, simples

LIGA = set("o a os as um uma no na nos nas do da dos das de e em que com pra pro por ao eu me tu ele ela num meu meus minha teu mesmo é você seu sua".split())
CAB = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Som,Inter,74,&H46000000,&H46000000,&H46000000,&H00000000,-1,0,0,0,100,100,-1,0,1,7,0,5,40,40,40,1
Style: Leg,Inter,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,-1,0,1,0,0,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _troca(ws, trocas):
    """"noventa e sete" falado -> "R$ 97" escrito, ocupando o tempo das três palavras"""
    ws = [dict(w) for w in ws]
    for de, para in trocas.items():
        alvo = [simples(x) for x in de.split()]; n = len(alvo); k = 0
        while k + n <= len(ws):
            if [simples(w["t"]) for w in ws[k:k + n]] == alvo: ws[k:k + n] = [dict(t=para, a=ws[k]["a"], b=ws[k + n - 1]["b"], pronto=True)]
            k += 1
    return ws


def blocos(L, trocas):
    fim = lambda w: re.search(r"[.?!,:]\W*$", w["t"]); bl = []
    for l in L:
        cur, ini = [], len(bl)
        for w in _troca(l["ws"], trocas):
            if cur and (len(cur) >= 4 or sum(len(x["t"]) + 1 for x in cur) + len(w["t"]) > 17 or w["a"] - cur[-1]["b"] > .3 or fim(cur[-1])): bl.append(cur); cur = []
            cur.append(w)
        if cur: bl.append(cur)
        for k in range(len(bl) - 1, ini, -1):      # palavra de ligação solta no fim do bloco vai para o bloco seguinte da mesma linha
            if len(bl[k - 1]) > 1 and not fim(bl[k - 1][-1]) and re.sub(r"\W", "", bl[k - 1][-1]["t"]).lower() in LIGA: bl[k].insert(0, bl[k - 1].pop())
    return bl


def legenda(L, altura, arq, trocas):
    """L = linhas com tempos já no zero do vídeo; altura(t) = y da legenda (px em 1920) no segundo t"""
    from fontTools.ttLib import TTFont
    fp = str(B / "fontes/Inter-Bold.ttf"); ft = TTFont(fp); kk = ft["head"].unitsPerEm / (ft["OS/2"].usWinAscent + ft["OS/2"].usWinDescent); G = ImageFont.truetype(fp, 1000)
    larg = lambda t, fs: G.getlength(t) * fs * kk / 1000 - len(t)      # largura real no libass
    tp = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"; ln = []; bl = blocos(L, trocas)
    esp = lambda fs: larg("n n", fs) - 2 * larg("n", fs) + fs * .24

    def ev(c, a, f, tags, t):
        if f - a > .015: ln.append(f"Dialogue: {c},{tp(max(0, a))},{tp(f)},{'Som' if c == 0 else 'Leg'},,0,0,0,,{{\\an5{tags}}}{t}")
    for k, b in enumerate(bl):
        a = b[0]["a"] - .03; f = min(bl[k + 1][0]["a"] - .03 if k + 1 < len(bl) else 1e9, b[-1]["b"] + .55)
        ps = [w["t"] if w.get("pronto") else re.sub(r"[\"“”.,;:]", "", w["t"]).upper() for w in b]; n = len(" ".join(ps)); y = altura(a + .1); fs = 80 if n <= 13 else 74 if n <= 15 else 66 if n <= 18 else 60
        while sum(larg(p, fs) for p in ps) + esp(fs) * (len(ps) - 1) > 960: fs -= 2
        x = 540 - (sum(larg(p, fs) for p in ps) + esp(fs) * (len(ps) - 1)) / 2
        for i, (w, p) in enumerate(zip(b, ps)):      # sobe 22 px, cresce até 19% e assenta um pouco maior; as outras ficam brancas e paradas
            lp = larg(p, fs); pk = int(100 * min(1.19, 1 + 2 * esp(fs) * .95 / lp)); as_ = min(103, pk); cx = x + lp / 2; x += lp + esp(fs)
            t0 = a if i == 0 else w["a"] - .03; t1 = b[i + 1]["a"] - .03 if i + 1 < len(b) else f
            for c, dy, fx in ((0, 5, f"\\fs{fs}\\blur14\\bord7"), (1, 0, f"\\fs{fs}\\blur0.6")):
                am = "\\1c&H0AD6FF&" if c else ""; Y = y + dy; q = 2 * c; P = f"\\pos({cx:.1f},{Y})"; u = min(t0 + .07, t1); v = min(u + .09, t1)
                ev(q, a, t0, P + fx, p); ev(q + c, t0, u, f"\\move({cx:.1f},{Y},{cx:.1f},{Y - 22})" + fx + am + f"\\fscx98\\fscy98\\t(\\fscx{pk}\\fscy{pk})", p)
                ev(q + c, u, v, f"\\move({cx:.1f},{Y - 22},{cx:.1f},{Y})" + fx + am + f"\\fscx{pk}\\fscy{pk}\\t(\\fscx{as_}\\fscy{as_})", p)
                ev(q + c, v, t1, P + fx + am + f"\\fscx{as_}\\fscy{as_}", p); ev(q, t1, f, P + fx, p)
    arq.write_text(CAB + "\n".join(ln) + "\n", encoding="utf-8")
