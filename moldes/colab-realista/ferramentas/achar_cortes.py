"""Acha as trocas de plano (corte seco OU fusão) dentro de um clipe de vários planos (Seedance, LTX-2.5, Wan...).
Lição de 30/11/2026 (novela cr01, S2): o Seedance NÃO corta seco entre os planos: faz uma fusão de ~0,45 s. A emenda feita no
tempo do prompt (2,2 s) deixou meio segundo do plano antigo aparecendo. Rode isto ANTES de cortar qualquer pedaço.

    python ferramentas/achar_cortes.py clipe.mp4 [--limiar 0.6]

Para cada quadro, compara com o anterior; um plano novo começa onde a semelhança com o plano anterior cai. Mostra
INÍCIO e FIM de cada transição: para usar só o plano novo, corte DEPOIS do "fim" (ex.: trim=start=<fim + 0,05>).
Compara HISTOGRAMA DE COR (câmera na mão não engana). Dois planos com cores muito parecidas podem passar sem aviso:
confira os tempos do prompt; na dúvida, corte uns quadros depois.
"""
import argparse
import cv2
import numpy as np


def cor(x, y):
    """Semelhança de histograma de cor (HSV): ignora câmera na mão e gente se mexendo; muda quando o plano muda."""
    return float(cv2.compareHist(x, y, cv2.HISTCMP_CORREL))


def hist(f):
    h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clipe"); ap.add_argument("--limiar", type=float, default=0.6,
                                              help="semelhança de cor com 0,5 s atrás abaixo disto = mudança de plano")
    a = ap.parse_args()
    cap = cv2.VideoCapture(a.clipe)
    fs, ts = [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fs.append(hist(cv2.resize(f, (90, 160))))
        ts.append(cap.get(cv2.CAP_PROP_POS_MSEC) / 1000)
    if not fs:
        raise SystemExit("sem quadros")
    fps = (len(ts) - 1) / (ts[-1] - ts[0]) if len(ts) > 1 and ts[-1] > ts[0] else 24
    k = max(1, int(round(fps * 0.5)))
    sem = [1.0] * k + [cor(fs[i], fs[i - k]) for i in range(k, len(fs))]   # semelhança com 0,5 s atrás
    trans, i = [], 0
    while i < len(fs):
        if sem[i] < a.limiar:
            j = i
            while j < len(fs) and sem[j] < a.limiar:
                j += 1
            # limites: último quadro ainda igual ao plano anterior (A) e primeiro já igual ao plano novo (B)
            A, B = fs[max(0, i - k)], fs[min(len(fs) - 1, j + k)]
            ini = max(0, i - k)
            while ini < j and cor(fs[ini], A) >= 0.9:
                ini += 1
            fim = min(len(fs) - 1, j + k)
            while fim > ini and cor(fs[fim], B) >= 0.9:
                fim -= 1
            fim = min(len(fs) - 1, fim + 1)
            if trans and ts[ini] <= trans[-1][1] + 0.1:     # detecções sobrepostas = a mesma transição
                x0 = trans.pop()[0]
                trans.append((x0, ts[fim], ts[fim] - x0))
            else:
                trans.append((ts[ini], ts[fim], ts[fim] - ts[ini]))
            i = j
        else:
            i += 1
    print(f"{a.clipe}: {ts[-1]:.2f} s, {len(fs)} quadros, {len(trans)} troca(s) de plano")
    for n, (x, y, d) in enumerate(trans, 1):
        tipo = "corte seco" if d <= 2.5 / fps else "FUSÃO"
        print(f"  {n}. {tipo:10s} entre {x:.2f} s e {y:.2f} s  -> plano novo limpo a partir de {y + 0.05:.2f} s")


if __name__ == "__main__":
    main()
