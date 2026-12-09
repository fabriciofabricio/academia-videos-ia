"""Checklist de cada vídeo: em que etapa o projeto está e o que vem depois. É o que a skill /continuar lê.

  python kit/estado.py ver NOME                  mostra as etapas, a próxima e as notas
  python kit/estado.py feita NOME N "resumo"     marca a etapa N como feita (com uma linha do que ficou decidido)
  python kit/estado.py desfazer NOME N           desmarca a etapa N (uma nota pediu para refazer)
  python kit/estado.py nota NOME "texto"         guarda uma decisão ou um aviso (ex.: "voz do Caio: stability 0.4")
  python kit/estado.py todos                     lista os projetos e a etapa de cada um

O arquivo é projetos/NOME/ESTADO.md: texto simples, dá para ler e editar à mão.
"""
import re, sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from kit.config import pasta_projeto, projeto, PROJETOS  # noqa: E402
from kit.formatos import FORMATOS, etapas_do  # noqa: E402

RX = re.compile(r"^- \[( |x)\] (\d+)\. (.+?)(?:  ✓ (.*))?$")


def criar(pasta, formato, titulo):
    f = FORMATOS[formato]
    linhas = [f"# {titulo or pasta.name}", "",
              f"- **Formato:** {f['nome']} (`{formato}`)",
              f"- **Receita:** `{f['receita']}` · **Aula:** {f['aula']}",
              f"- **Criado em:** {date.today().isoformat()}", "",
              "## Etapas (⏸ = pare e peça aprovação antes de seguir)", ""]
    for n, (t, aprova, skill) in enumerate(etapas_do(formato), 1):
        linhas.append(f"- [ ] {n}. {t}{' ⏸' if aprova else ''} ({skill})")
    linhas += ["", "## Notas", ""]
    (pasta / "ESTADO.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def ler(nome):
    pasta = pasta_projeto(nome)
    arq = pasta / "ESTADO.md"
    if not arq.exists():
        raise SystemExit(f"{arq} não existe (projeto criado sem kit/novo.py?)")
    return pasta, arq, arq.read_text(encoding="utf-8").splitlines()


def etapas(linhas):
    return [(i, m) for i, l in enumerate(linhas) if (m := RX.match(l))]


def ver(nome):
    _, _, linhas = ler(nome)
    print("\n".join(linhas))
    pend = [m for _, m in etapas(linhas) if m.group(1) == " "]
    print(f"\n➡ Próxima: etapa {pend[0].group(2)}. {pend[0].group(3)}" if pend else "\n✅ Todas as etapas feitas.")


def marcar(nome, n, feito, resumo=""):
    _, arq, linhas = ler(nome)
    for i, m in etapas(linhas):
        if m.group(2) == str(n):
            linhas[i] = f"- [{'x' if feito else ' '}] {n}. {m.group(3)}" + (f"  ✓ {resumo}" if feito and resumo else "")
            arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
            print(("feita" if feito else "reaberta") + f": etapa {n}")
            return
    raise SystemExit(f"etapa {n} não existe")


def nota(nome, texto):
    _, arq, linhas = ler(nome)
    linhas.append(f"- {date.today().isoformat()}: {texto}")
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("nota guardada")


def todos():
    achou = False
    for p in sorted(PROJETOS.iterdir()) if PROJETOS.exists() else []:
        if (p / "ESTADO.md").exists() and not p.name.startswith("_"):
            achou = True
            _, dados = projeto(p)
            ets = etapas((p / "ESTADO.md").read_text(encoding="utf-8").splitlines())
            feitas = sum(m.group(1) == "x" for _, m in ets)
            prox = next((m.group(3) for _, m in ets if m.group(1) == " "), "pronto")
            print(f"{p.name:24s} {dados.get('formato', '?'):11s} {feitas}/{len(ets)}  próxima: {prox[:60]}")
    if not achou:
        print("nenhum projeto ainda: python kit/novo.py NOME --formato ...")


def main():
    a = sys.argv[1:]
    if a and a[0] == "ver":
        ver(a[1])
    elif a and a[0] == "feita":
        marcar(a[1], a[2], True, a[3] if len(a) > 3 else "")
    elif a and a[0] == "desfazer":
        marcar(a[1], a[2], False)
    elif a and a[0] == "nota":
        nota(a[1], a[2])
    elif a and a[0] == "todos":
        todos()
    else:
        print(__doc__)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
