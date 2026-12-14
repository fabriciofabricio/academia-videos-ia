"""Baixa do canvas os vídeos já gerados dos takes que a montagem usa (pelo site ou pela CLI).

    python seedance/baixar_aprovados.py projetos/<nome>/seedance/takes.json [ids separados por vírgula]

Sem ids: pega os takes do mapa TAKE do projetos/<nome>/ferramentas/montar.py. Salva em <pasta do json>/takes/<id>_<modelo>.mp4.
Quando o nó tem mais de uma versão gerada (o "2 ∨" do canvas), salva todas: a MAIS NOVA com o nome normal e as mais
velhas com _r2, _r3... no fim (a API lista da mais nova para a mais velha). Escolha a melhor e renomeie para o nome normal. Não apaga nada e não sobrescreve arquivo existente.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
import dreamina as D  # noqa: E402
from nova_versao import mostrar, todos_videos  # noqa: E402

MOD = "seedance_2.5_draft"


def ids_da_montagem(plano_p: Path):
    montar = plano_p.parent.parent / "ferramentas" / "montar.py"
    s = montar.read_text(encoding="utf-8")
    bloco = re.search(r"TAKE = \{(.*?)\n\}", s, re.S).group(1)
    return [v for _, v in re.findall(r'"(\w+)":\s*"(\w+)"', bloco) if v != "cta"]


def main():
    plano_p = Path(sys.argv[1]).resolve()
    ids = sys.argv[2].split(",") if len(sys.argv) > 2 else ids_da_montagem(plano_p)
    plano = D.carregar(plano_p)
    proj = plano["projeto"]
    est = D.Estado(plano_p)
    pasta = plano_p.parent / "takes"
    pasta.mkdir(exist_ok=True)
    nos = todos_videos(proj)
    faltam = []
    for tid in ids:
        no = est.d["nos"].get(f"{tid}@{MOD}")
        destino = pasta / f"{tid}_{MOD}.mp4"
        if destino.exists():
            print(f"{tid}: já está na pasta")
            continue
        if not no:
            faltam.append(f"{tid} (sem nó no estado.json)")
            continue
        try:
            n = nos.get(no["nodeId"]) or mostrar(proj, [no["nodeId"]]).get(no["nodeId"], {})
        except Exception:  # nó apagado ou de outro canvas
            faltam.append(f"{tid} (nó {no['nodeId']} não existe mais no canvas)")
            continue
        ok = [r for r in n.get("resources", []) if r.get("status") == "success" and r.get("type") == "video"]
        if not ok:
            faltam.append(f"{tid} (ainda não gerado: {n.get('status')})")
            continue
        for k, r in enumerate(ok):
            alvo = destino if k == 0 else pasta / f"{tid}_{MOD}_r{k + 1}.mp4"
            if not alvo.exists():
                D.cli("resource", "download", r["resourceId"], "--project-id", proj, "--output", str(alvo))
            print(f"{tid}: {alvo.name}")
    if faltam:
        print("\nNão baixados:\n  " + "\n  ".join(faltam))


if __name__ == "__main__":
    main()
