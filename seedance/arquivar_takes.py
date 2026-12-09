"""Prepara takes para serem REFEITOS: move o mp4 (e a conferência) para takes/<pasta>/ e tira o nó do estado.json, para o
`dreamina.py preparar` criar um nó novo (assim o gerar_web nunca reaproveita a geração antiga do nó).
    python seedance/arquivar_takes.py <plano.json> b02_t2,b04_t1 [--pasta _v3] [--modelo seedance_2.5_draft]
O nó antigo fica anotado em estado["arquivados"]. Um take sem mp4 atual (ainda na versão arquivada) só perde o nó.
"""
import json, shutil, sys
from pathlib import Path

plano_p = Path(sys.argv[1]).resolve()
ids = sys.argv[2].split(",")
pasta = sys.argv[sys.argv.index("--pasta") + 1] if "--pasta" in sys.argv else "_v3"
mod = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "seedance_2.5_draft"
d = plano_p.parent
est_p = d / "estado.json"
est = json.loads(est_p.read_text(encoding="utf-8"))
for sid in ids:
    for sub in ("takes", "conferencia"):
        arq = d / sub / f"{sid}_{mod}.{'mp4' if sub == 'takes' else 'json'}"
        if arq.exists():
            (d / sub / pasta).mkdir(parents=True, exist_ok=True)
            shutil.move(str(arq), str(d / sub / pasta / arq.name))
            print(f"{sid}: {sub} -> {sub}/{pasta}/")
    no = est["nos"].pop(f"{sid}@{mod}", None)
    if no:
        est.setdefault("arquivados", {}).setdefault(f"{sid}@{mod}", []).append({**no, "pasta": pasta})
        print(f"{sid}: nó {no['nodeId']} arquivado")
est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
