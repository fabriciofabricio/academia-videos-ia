"""Fila dinâmica para o gerar_uia.py (14/12, ia13): lê os ids de um arquivo a cada volta, então dá para pôr refações
(ex.: h01b) na fila sem parar a geração.
    python seedance/fila_uia.py <plano.json> <fila.txt>
fila.txt: um id por linha (linha com # é ignorada). Feito = <pasta do plano>/fila_feitos.txt.
Antes de gerar um id, se o nó já tem uma geração rodando (ou pronta e não baixada), espera/baixa em vez de gerar de novo.
Para quando a fila acaba ou quando existe seedance/PARAR_GERACAO.
"""
import sys, time
from pathlib import Path

plano, fila = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
LIMPAR = "--limpar-parar" in sys.argv
sys.argv = [sys.argv[0], str(plano), "x"]
import gerar_uia as G  # noqa: E402

FEITOS = plano.parent / "fila_feitos.txt"


def feitos():
    return set(FEITOS.read_text(encoding="utf-8").split()) if FEITOS.exists() else set()


def proximo():
    for l in fila.read_text(encoding="utf-8").splitlines():
        l = l.strip()
        if l and not l.startswith("#") and l not in feitos():
            return l
    return None


def adotar(tid):
    """Nó com geração rodando ou pronta sem arquivo: espera e baixa. Devolve True se cuidou do id."""
    nid = G.no_id(tid)
    v = G.videos(nid)
    if not v:
        return False
    ult = v[-1]
    baixados = list(G.TAKES.glob(f"{tid}_seedance_2.5*.mp4"))
    if ult.get("status") == "running":
        G.log(f"{tid}: já estava gerando - espero e baixo")
    elif ult.get("status") == "success" and len(baixados) < sum(1 for r in v if r.get("status") == "success"):
        G.log(f"{tid}: pronto e não baixado - baixo")
    else:
        return False
    rid, t1 = ult["resourceId"], time.time()
    while True:
        r = [x for x in G.videos(nid) if x["resourceId"] == rid]
        st = r[0]["status"] if r else "sumiu"
        if st in ("success", "failed", "canceled", "sumiu"):
            break
        time.sleep(45)
    if st == "success":
        alvo = G.destino(tid)
        for k in range(5):
            G.cli("resource", "download", rid, "--project-id", G.PROJ, "--output", str(alvo))
            if alvo.exists() and alvo.stat().st_size > 10000:
                break
            time.sleep(15 + 15 * k)
        G.log(f"{tid}: baixado -> {alvo.name if alvo.exists() else 'FALHA AO BAIXAR'}")
    else:
        G.log(f"{tid}: terminou como {st} (erro {r[0].get('errorCode') if r else '?'})")
    return True


def main():
    G.PARAR.unlink(missing_ok=True) if LIMPAR else None
    while True:
        tid = proximo()
        if tid is None:
            G.log("fila vazia - fim"); return
        if not adotar(tid):
            if not G.gerar(tid):
                G.log("fim (parado)"); return
        with FEITOS.open("a", encoding="utf-8") as f:
            f.write(tid + "\n")
        try:  # board no padrão (seedance/board.py): o take que acabou de gerar volta para a linha da cena dele
            import board, dreamina
            board.organizar(dreamina, plano)
        except Exception as e:  # organizar nunca para a fila
            G.log(f"board: não organizei ({e})")
        G.pausa(60, 150)


if __name__ == "__main__":
    main()
