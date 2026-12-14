"""ia13 · conteúdo das telas verdes (#00FF00) e o encaixe quadro a quadro.
Cada tela é uma função (w, h, p) -> PIL RGB, p = 0..1 dentro do plano.
    python ia13/ferramentas/telas13.py                       -> prévias em ia13/render/telas/
    python ia13/ferramentas/telas13.py ENTRADA.mp4 SAIDA.mp4 TELA [p0 p1]   -> encaixa a tela na mancha verde do vídeo
Encaixe: tela_celular.py do ia12 (maior mancha verde, 4 cantos suavizados no tempo, perspectiva, despill).
"""
import subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_telas as PT  # noqa: E402
import tela_app as TA  # noqa: E402
import tela_celular as TC  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
SW, SH = PT.SW, PT.SH
F, escrever, quebrar = PT.F, PT.escrever, PT.quebrar
IG_ROSA = (225, 48, 108)


def _ajustar(im, w, h):
    return PT.cobrir(im.convert("RGB"), (w, h))


# ------------------------------------------------------------------ t04: post da Thaís -> agendamento na Dra. Kelly
def tela_post_thais(w, h, p):
    t = Image.new("RGBA", (SW, SH), (255, 255, 255, 255))
    d = ImageDraw.Draw(t)
    PT.status_bar(d, t, "02:14", escuro=False)
    if p < 0.42:      # o post
        av = PT.circulo(PT.recorte("THAIS", (0.25, 0.08, 0.75, 0.45)), 104)
        d.ellipse((38, 168, 154, 284), outline=IG_ROSA, width=5)
        t.alpha_composite(av, (44, 174))
        escrever(t, (180, 184), "thais.mendes", F(42, "SemiBold"), (17, 17, 17))
        escrever(t, (180, 236), "Rooftop Lumière · São Paulo", F(32), (110, 110, 110))
        foto = PT.cobrir(PT.recorte("THAIS"), (SW, 1180))
        t.paste(foto, (0, 310))
        d = ImageDraw.Draw(t)
        y = 1520
        escrever(t, (40, y), "♥ 2.847 curtidas", F(40, "SemiBold"), (17, 17, 17))
        for k, l in enumerate(quebrar("thais.mendes 25 com a cara que eu sempre quis 👑✨ obrigada @dra.kellyestetica "
                                      "pelo rosto novo 💉💖", F(40), SW - 80)[:3]):
            escrever(t, (40, y + 70 + k * 56), l, F(40), (17, 17, 17))
        # a marcação da doutora (onde ela toca)
        d.rounded_rectangle((60, 1380, 470, 1460), radius=16, fill=(0, 0, 0, 170))
        escrever(t, (90, 1398), "@dra.kellyestetica", F(36, "SemiBold"), (255, 255, 255))
    else:             # agendamento
        d.rectangle((0, 0, SW, 330), fill=(252, 238, 243))
        PT.status_bar(d, t, "02:15", escuro=False)
        av = PT.circulo(PT.recorte("KELLY", (0.25, 0.06, 0.75, 0.42)), 150)
        t.alpha_composite(av, (60, 150))
        escrever(t, (240, 168), "Dra. Kelly Estética", F(50, "SemiBold"), (17, 17, 17))
        escrever(t, (240, 234), "Harmonização facial · Jardins", F(34), (120, 90, 100))
        y = 420
        escrever(t, (60, y), "Agendar avaliação", F(58, "Bold", True), (17, 17, 17))
        y += 110
        for k, (lin, val) in enumerate((("Procedimento", "Harmonização full face"), ("Data", "Amanhã, 15:00"),
                                       ("Local", "Rua Oscar Freire, 1120"))):
            d.rounded_rectangle((60, y, SW - 60, y + 150), radius=24, fill=(246, 246, 248))
            escrever(t, (100, y + 26), lin.upper(), F(28, "SemiBold"), (140, 140, 150))
            escrever(t, (100, y + 70), val, F(44, "Medium"), (17, 17, 17))
            y += 176
        ok = p > 0.68
        by = 1660
        d.rounded_rectangle((60, by, SW - 60, by + 150), radius=75, fill=(60, 170, 110) if ok else IG_ROSA)
        escrever(t, (SW / 2, by + 44), "✓ Agendado" if ok else "Confirmar horário", F(52, "SemiBold"), (255, 255, 255), "ma")
        if ok:
            escrever(t, (SW / 2, by + 200), "Te esperamos! 💖 Chegue 10 min antes.", F(38), (110, 110, 110), "ma")
    return _ajustar(t, w, h)


# ------------------------------------------------------------------ t06: o tablet da Kelly (a paciente modelo é a Thaís)
def tela_tablet_kelly(w, h, p):
    TW, TH = 1536, 2048
    t = Image.new("RGBA", (TW, TH), (255, 255, 255, 255))
    d = ImageDraw.Draw(t)
    d.rectangle((0, 0, TW, 220), fill=(252, 238, 243))
    escrever(t, (80, 70), "Dra. Kelly Estética · Resultados", F(66, "SemiBold"), (17, 17, 17))
    foto = PT.cobrir(PT.recorte("F_THA_FESTA", (0.0, 0.0, 0.34, 1.0)), (TW - 160, 1420))
    t.paste(PT.redondo(foto, 40), (80, 300), PT.redondo(foto, 40))
    d = ImageDraw.Draw(t)
    escrever(t, (80, 1770), "Harmonização full face ✨", F(70, "Bold", True), (17, 17, 17))
    escrever(t, (80, 1870), "Paciente T. M., 25 anos · noiva em janeiro 💍", F(52), (110, 110, 120))
    return _ajustar(t, w, h)


# ------------------------------------------------------------------ t09 (celular da Lívia) e r01 (celular da Clara): o app
def tela_app_livia(w, h, p):
    TA.FOTO = "LIVIA"
    return TA.tela_analise(w, h, 0.35 + 0.65 * p)


def tela_protocolo_clara(w, h, p):
    t = Image.new("RGB", (w, h), TA.PAPER); d = ImageDraw.Draw(t)
    mx, y = TA.topo(t, d, w, h, "Protocolo · Clara", "Seu plano", "personalizado")
    cw = w - 2 * mx; gap = int(w * 0.03); lado = (cw - gap) // 2; alto = int(lado * 1.22)
    TA.foto_palco(t, d, "CLARA_ANTES", mx, y, lado, alto, int(h * 0.008), "ANTES", h)
    TA.foto_palco(t, d, "CLARA_DEPOIS", mx + lado + gap, y, lado, alto, int(h * 0.008), "POTENCIAL", h)
    itens = [("H", "Cabelo", "Camadas que abrem o rosto + franja"), ("EB", "Sobrancelha", "Desenho que segue os seus olhos"),
             ("S", "Pele", "4 passos, manhã e noite"), ("P", "Postura", "Queixo nivelado, ombros abertos")]
    yy0 = y + alto + int(h * 0.022)
    for k, (cod, tit, sub) in enumerate(itens):
        yy = yy0 + k * int(h * 0.088)
        card = Image.new("RGB", (cw, int(h * 0.078)), TA.SURFACE); dc = ImageDraw.Draw(card)
        q = int(h * 0.04); qy = (card.height - q) // 2; qx = int(w * 0.03)
        dc.rounded_rectangle((qx, qy, qx + q, qy + q), radius=int(h * 0.006), fill=TA.PAPER)
        fc = TA.fnt(h * 0.016, 500, True); tw = dc.textlength(cod, font=fc)
        dc.text((qx + (q - tw) / 2, qy + q * 0.2), cod, font=fc, fill=TA.ACCENT)
        xt = qx + q + int(w * 0.035)
        dc.text((xt, int(card.height * 0.14)), tit, font=TA.fnt(h * 0.02, 500), fill=TA.INK)
        dc.text((xt, int(card.height * 0.55)), sub, font=TA.fnt(h * 0.0145, 400), fill=TA.INK2)
        TA.colar_redondo(t, card, (mx, yy), int(h * 0.008))
    by = int(h * 0.92)
    d.text((mx, by), "PRAZO ESPERADO", font=TA.fnt(h * 0.0125, 400, True), fill=TA.INK3)
    d.text((mx + int(w * 0.45), by - int(h * 0.007)), "4 semanas", font=TA.fnt(h * 0.024, 500), fill=TA.INK)
    # rolagem leve (o polegar passa uma vez)
    dy = int(h * 0.04 * PT.suave(p))
    return t.crop((0, dy, w, h)).resize((w, h)) if dy else t


# ------------------------------------------------------------------ v01: câmera frontal (selfie das 6 fotos)
def tela_selfie(w, h, p):
    prev = PT.recorte("F_CLA_CASA", (0.0, 0.0, 0.34, 0.62))
    prev = prev.transpose(Image.FLIP_LEFT_RIGHT)
    t = Image.new("RGBA", (PT.W, PT.H), (0, 0, 0, 255))
    t.paste(PT.cobrir(prev, (PT.W, 1350)), (0, 150))
    t.alpha_composite(PT.camera_ui(PT.cobrir(prev, (200, 200)) if p > 0.55 else None))
    d = ImageDraw.Draw(t)
    escrever(t, (PT.W / 2, 1420), "Foto 1 de 6 · rosto de frente" if p < 0.55 else "Foto 2 de 6 · perfil", F(36, "SemiBold"),
             (255, 214, 0), "ma")
    for k in range(6):
        cx = PT.W / 2 - 125 + k * 50
        d.ellipse((cx - 10, 1478, cx + 10, 1498), fill=(255, 214, 0) if k < (1 if p < 0.55 else 2) else (90, 90, 90))
    if 0.52 < p < 0.6:   # clarão do obturador
        t = Image.blend(t.convert("RGB"), Image.new("RGB", t.size, (255, 255, 255)), 0.5).convert("RGBA")
    return _ajustar(t, w, h)


# ------------------------------------------------------------------ v03: a mensagem do Henrique na tela de bloqueio
def tela_msg_henrique(w, h, p):
    fundo = PT.recorte("RUA", None, (SW, SH)).filter(ImageFilter.GaussianBlur(36))
    t = Image.fromarray((np.asarray(fundo).astype(np.float32) * 0.6).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(t)
    PT.status_bar(d, t, "", escuro=True)
    escrever(t, (SW / 2, 230), "sábado, 10 de janeiro", F(46, "Medium"), (255, 255, 255), "ma")
    escrever(t, (SW / 2, 290), "07:52", F(250, "SemiBold", True), (255, 255, 255), "ma")
    pn = (p - 0.12) / 0.88
    if pn > 0:
        a = PT.volta(min(1, pn / 0.3), 1.2)
        bn = PT.banner("chat", "Henrique", "Oi, sumida. Vi teus stories... tá diferente, hein? Bora tomar um café? 🙂",
                       "agora", SW - 80)
        caixa = PT.redondo(Image.new("RGBA", bn.size, (245, 245, 245, 235)), 44)
        caixa.alpha_composite(bn)
        s = 0.86 + 0.14 * a
        caixa = caixa.resize((int(bn.width * s), int(bn.height * s)), Image.LANCZOS)
        t.alpha_composite(caixa, ((SW - caixa.width) // 2, 720 + int((1 - a) * 60)))
    return _ajustar(t, w, h)


TELAS = {"post_thais": tela_post_thais, "tablet_kelly": tela_tablet_kelly, "app_livia": tela_app_livia,
         "protocolo_clara": tela_protocolo_clara, "selfie": tela_selfie, "msg_henrique": tela_msg_henrique}


# ------------------------------------------------------------------ encaixe
def encaixar(ent, sai, nome, p0=0.0, p1=1.0, janela=None):
    """janela=(t0, t1) em segundos do vídeo: p vai de p0 a p1 dentro dela (senão, no vídeo inteiro)."""
    func = TELAS[nome]
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                             "stream=width,height", "-of", "csv=p=0", str(ent)], text=True).strip().split(","))
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                                   "-of", "csv=p=0", str(ent)], text=True).strip()
    achados = [TC.achar_tela(fr) for fr in TC.ler(ent, w, h)]
    n = len(achados)
    quads = [r[0] if r else None for r in achados]
    if not any(q is not None for q in quads):
        print(f"{Path(ent).name}: sem tela verde"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ent), "-c", "copy",
                                                                   str(sai)], check=True)
        return 0
    Q = [None] * n
    for i in range(n):
        viz = [quads[j] for j in range(max(0, i - 3), min(n, i + 4)) if quads[j] is not None]
        Q[i] = np.mean(viz, 0) if quads[i] is not None and viz else None
    cw, ch = TC.tamanho_tela(quads)
    cache = {}
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps,
                           "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-r", fps, str(sai)],
                          stdin=subprocess.PIPE)
    for i, fr in enumerate(TC.ler(ent, w, h)):
        if Q[i] is not None:
            _, masc, comp = achados[i]
            num, den = map(float, fps.split("/")) if "/" in fps else (float(fps), 1.0)
            if janela is None:   # p corre entre o 1º e o último quadro com tela verde
                com = [j for j in range(n) if Q[j] is not None]
                janela = (com[0] * den / num, max(com[-1], com[0] + 1) * den / num)
            if janela:
                q = min(1.0, max(0.0, (i * den / num - janela[0]) / max(0.1, janela[1] - janela[0])))
            else:
                q = i / max(1, n - 1)
            p = round(p0 + (p1 - p0) * q, 2)
            if p not in cache:
                cache[p] = func(cw, ch, p)
            ys, xs = np.nonzero(comp)
            fr = TC.despill(fr, [(max(0, xs.min() - 45), max(0, ys.min() - 45), xs.max() + 45, ys.max() + 45)])
            fr = TC.luz_da_tela(fr, (xs.min(), ys.min(), xs.max(), ys.max()))
            tela = Image.blend(cache[p], Image.new("RGB", (cw, ch), (255, 255, 255)), 0.04)
            camada = tela.transform(fr.size, Image.PERSPECTIVE, TC.coef_perspectiva([tuple(x) for x in Q[i]], cw, ch),
                                    Image.BICUBIC)
            fr.paste(camada, (0, 0), masc)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    k = sum(q is not None for q in Q)
    print(f"{Path(sai).name}: {nome} em {k}/{n} quadros")
    return k


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        encaixar(a[0], a[1], a[2], float(a[3]) if len(a) > 3 else 0.0, float(a[4]) if len(a) > 4 else 1.0)
    else:
        out = BASE / "render" / "telas"
        out.mkdir(parents=True, exist_ok=True)
        for n, f in TELAS.items():
            for p in (0.2, 0.8):
                f(540, 1170, p).save(out / f"{n}_{int(p * 10)}.jpg", quality=85)
        print(out)
