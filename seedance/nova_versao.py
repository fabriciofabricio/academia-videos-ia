"""REGRA DO USUÁRIO (10/12/2026): versão nova de um take = o take já gerado vai para baixo, guardado e organizado, e a
versão nova fica NO LUGAR dele no canvas, preparada (sem gerar). Quem clica em gerar é o usuário.

    python seedance/nova_versao.py <plano.json> t06=t06c t07=t07c [t08] [--modelo seedance_2.5_draft]

"antigo=novo": o nó do antigo desce para a área de arquivo, embaixo da grade principal (padrão do board em
seedance/board.py: fileiras a partir de y=3800, colunas de 480 px a partir de x=1120, na primeira vaga livre). O vídeo dele fica salvo em takes/_arquivo/ (baixado do
canvas se ainda não estiver no PC). O nó do novo é criado pelo `dreamina.py preparar` e o board.organizar o põe na linha da cena, no lugar do antigo.
"antigo@modelo=novo": o antigo é de outro modelo (ex.: t04@seedance_2.5_draft=t04c --modelo seedance_2.5).
"id" sozinho: o nó ainda não gerado é só atualizado no mesmo lugar, com o prompt novo (não tem o que arquivar).
O plano (takes.json) precisa já ter as sequências novas (rode antes o plano_takes.py do projeto).
Não gera nada e não gasta créditos. O Chrome não precisa estar aberto (só CLI).
"""
import shutil, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
import dreamina as D  # noqa: E402
import board as B  # noqa: E402



def mostrar(proj, ids):
    out = {}
    for k in range(0, len(ids), 20):
        args = ["node", "show", "--project-id", proj]
        for i in ids[k:k + 20]:
            args += ["--node-id", i]
        for n in D.cli(*args)["data"]["nodes"]:
            out[n["node"]["nodeId"]] = n["node"]
    return out


def todos_videos(proj):
    itens, off = [], 0
    while True:
        d = D.cli("node", "find", "--project-id", proj, "--type", "video", "--limit", "50", "--offset", str(off))["data"]
        itens += d["items"]
        off += len(d["items"])
        if not d.get("hasMore") or not d["items"]:
            break
    return mostrar(proj, [x["nodeId"] for x in itens if x["type"] == "video"])


def main():
    plano_p = Path(sys.argv[1]).resolve()
    mod = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "seedance_2.5_draft"
    pares = [a for a in sys.argv[2:] if not a.startswith("--") and a != mod]
    plano = D.carregar(plano_p)
    proj = plano["projeto"]
    takes = plano_p.parent / "takes"
    (takes / "_arquivo").mkdir(parents=True, exist_ok=True)
    nos = todos_videos(proj)

    for par in pares:
        antigo, novo = par.split("=") if "=" in par else (None, par)
        mod_a = mod  # 12/12: "antigo@modelo=novo" arquiva um nó de outro modelo (ex.: draft 480p -> novo em 720p)
        if antigo and "@" in antigo:
            antigo, mod_a = antigo.split("@", 1)
        est = D.Estado(plano_p)
        if not antigo:  # só atualizar o nó (ainda sem vídeo) no lugar
            no = est.d["nos"].get(f"{novo}@{mod}")
            if no and nos.get(no["nodeId"], {}).get("status") == "success":
                raise SystemExit(f"{novo}: esse nó já tem vídeo gerado; use {novo}={novo}b para arquivar e criar outro")
            subprocess.run([sys.executable, str(RAIZ / "dreamina.py"), "preparar", str(plano_p), "--ids", novo,
                            "--modelo", mod], check=True)
            print(f"{novo}: nó atualizado no mesmo lugar, pronto para você gerar")
            continue

        no_a = est.d["nos"].get(f"{antigo}@{mod_a}")
        if not no_a:
            raise SystemExit(f"{antigo}: sem nó no estado.json")
        n_a = nos.get(no_a["nodeId"]) or mostrar(proj, [no_a["nodeId"]])[no_a["nodeId"]]

        # 1. guardar o vídeo gerado
        mp4 = f"{antigo}_{mod_a}.mp4"
        if (takes / mp4).exists():
            shutil.move(str(takes / mp4), str(takes / "_arquivo" / mp4))
        elif not (takes / "_arquivo" / mp4).exists() and n_a.get("status") == "success":
            ok = [r for r in n_a.get("resources", []) if r.get("status") == "success" and r.get("type") == "video"]
            if ok:
                D.cli("resource", "download", ok[0]["resourceId"], "--project-id", proj,
                      "--output", str(takes / "_arquivo" / mp4))
        conf = plano_p.parent / "conferencia" / f"{antigo}_{mod_a}.json"
        if conf.exists():
            (conf.parent / "_arquivo").mkdir(exist_ok=True)
            shutil.move(str(conf), str(conf.parent / "_arquivo" / conf.name))

        # 2. o nó antigo sai do plano ativo: o board.organizar (no preparar abaixo) leva ele para o arquivo, embaixo
        est.d["nos"].pop(f"{antigo}@{mod_a}")
        est.d.setdefault("arquivados", {}).setdefault(f"{antigo}@{mod_a}", []).append({**no_a, "pasta": "_arquivo"})
        est.salvar()

        # 3. a versão nova, preparada, no lugar do antigo
        subprocess.run([sys.executable, str(RAIZ / "dreamina.py"), "preparar", str(plano_p), "--ids", novo,
                        "--modelo", mod], check=True)
        no_n = D.Estado(plano_p).d["nos"][f"{novo}@{mod}"]
        print(f"{antigo}: nó {no_a['nodeId']} guardado no arquivo (embaixo); {novo}: nó {no_n['nodeId']} na linha da cena, "
              f"pronto para você gerar")


if __name__ == "__main__":
    main()
