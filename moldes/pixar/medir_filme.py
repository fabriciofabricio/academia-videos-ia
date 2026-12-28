"""medir_filme.py video.mp4 -> quanto cada plano do vídeo montado se mexe, comparado com o vídeo aprovado (v7) e o reprovado por agitado (v6).
Serve aos dois modos; é o portão principal do MODO B (sem vídeo base), em que não existe base para pôr ao lado.
Usa os planos de seedance/filme.json (o vídeo tem de ser a montagem ou uma prévia que começa no primeiro plano).
Medidas do vida.py, em % da largura por quadro: câmera, movimento próprio (com a câmera descontada) e % de quadros parados."""
import json, sys, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
B = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(Path(__file__).resolve().parent)); import vida as V

# Medidos em 24/12/2026 nos dois vídeos entregues do exemplo (ia22), mesmas janelas de plano (133 planos), os dois com legenda.
REF = {"v7 aprovado": dict(cam=(.062, .122, .230), proprio=(.087, .174, .321), calmos=21, parados=19),
       "v6 reprovado (agitado)": dict(cam=(.119, .219, .343), proprio=(.161, .345, .653), calmos=6, parados=6)}

def um(x):
    f, a, b, n = x; A = V.medir(f, a, b)
    if len(A) < 6: return None
    r = V.resumo(A); return n, r["cam"], r["proprio"], r["parado"]

if __name__ == "__main__":
    f = Path(sys.argv[1]); FA = json.loads((B/"seedance/filme.json").read_text(encoding="utf-8")); t0 = FA[0]["planos"][0]["t"]
    W = [(f, p["t"]-t0+.08, p["t"]-t0+p["quadros"]/24-.08, p["n"]) for r in FA for p in r["planos"] if p["quadros"] >= 14]
    with ProcessPoolExecutor(5) as ex: R = np.array([x for x in ex.map(um, W) if x])
    q = lambda k: tuple(np.nanpercentile(R[:, k], [25, 50, 75])); calmos = 100*np.nanmean(R[:, 2] < .08); parados = 100*np.mean(R[:, 3] >= 30)
    L = lambda nome, c, p, ca, pa: print(f"{nome:<24} câmera {c[0]:.3f} / {c[1]:.3f} / {c[2]:.3f}   movimento próprio {p[0]:.3f} / {p[1]:.3f} / {p[2]:.3f}   planos calmos {ca:.0f}%   planos com 30% ou mais de quadros parados {pa:.0f}%")
    print(f"{len(R)} planos medidos (quartil de baixo / mediana / quartil de cima)")
    L(f.name[-24:], q(1), q(2), calmos, parados)
    for k, v in REF.items(): L(k, v["cam"], v["proprio"], v["calmos"], v["parados"])
    m = q(2)[1]
    if m > .26 or calmos < 12: print("-> AGITADO: movimento próprio perto do v6. Tire gestos dos prompts e deixe mais planos quietos (escuta, reação, objeto).")
    elif m < .09 and parados > 45: print("-> PARADO: quase nenhum plano com ação. Dê movimento a quem a cena pede (andar, pegar, virar), sem agitar os planos de escuta.")
    else: print("-> dentro da faixa do v7. O número não vê tudo: olhe as folhas dos takes.")
    for n, c, p, s in sorted(R.tolist(), key=lambda x: -x[2])[:8]: print(f"   mais agitado: plano {n:g}  próprio {p:.2f}  câmera {c:.2f}")
