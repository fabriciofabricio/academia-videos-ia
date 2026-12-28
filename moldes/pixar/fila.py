"""Gera e baixa os takes pela CLI do Dreamina, até 3 ao mesmo tempo. GASTA CRÉDITO: só com o ok do aluno e com teto.
  python fila.py --teto 5000 [P0010 P0030]     --teto = máximo de créditos de cada lote de 3 (veja antes: seedance/dreamina.py orcar)
Pula o que já foi baixado, espera o guia de cada geração e para se existir seedance/PARAR_GERACAO na raiz. Uma fila por vez no computador.
Conta com Ilimitado: suba com  seedance/dreamina.py preparar  e gere pelo seu Chrome com  seedance/fila_uia.py."""
import json, os, re, subprocess, sys
from comum import B, RAIZ, gravar, ler, take
from kit.config import env_para_ambiente
env_para_ambiente("DREAMINA_")
sys.path.insert(0, str(RAIZ / "seedance")); import dreamina as D  # noqa: E402
PARAR = RAIZ / "seedance/PARAR_GERACAO"; ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "DREAMINA_SEM_ORGANIZAR": "1"}


def ponte(*a):
    r = subprocess.run([sys.executable, "seedance/dreamina.py", *a], cwd=RAIZ, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace"); t = r.stdout + r.stderr
    print("\n".join([l for l in t.splitlines() if l.strip() and not l.startswith("{")][-8:]), flush=True)
    if "20046" in t: PARAR.touch(); raise SystemExit("20046: trava da conta. Parei tudo; espere horas antes de apagar seedance/PARAR_GERACAO")
    return r.returncode


def libera(ids, projeto):
    """lê o código de cada falha. Só a 20107 (som recusado, sem cobrança) é enviada de novo; o resto fica parado. -> ids que podem seguir"""
    d = ler("seedance/estado.json", {}); fora = set(); m = False
    for k, v in d.get("nos", {}).items():
        t = k.split("@")[0]
        if t not in ids or v.get("estado") != "failed" or not v.get("submitId"): continue
        r = json.dumps(D.cli("operation", "wait", v["submitId"], "--project-id", projeto, "--timeout", "1m", "--interval", "15s", ok_codes=(0, 1, 20)))
        c = re.search(r'"serviceCode":\s*"?(\d+)', r); c = c[1] if c else "sem código"
        if c == "20107": [v.pop(x, None) for x in ("submitId", "estado", "resourceId")]; m = True; continue
        if c == "20046": PARAR.touch(); raise SystemExit("20046: trava da conta. Parei tudo; espere horas antes de apagar seedance/PARAR_GERACAO")
        fora.add(t); print(f"{t}: falhou com {c}. " + ("A moderação recusou o vídeo-guia: não reenvie nem altere o clipe; use um take já aceito ou faça o plano pelo modo B" if c == "20104" else "Procure o código em receitas/seedance-erros.md"))
    if m: gravar("seedance/estado.json", d)
    return [i for i in ids if i not in fora]


def main():
    a = sys.argv[1:]
    if "--teto" not in a: raise SystemExit(__doc__)
    i = a.index("--teto"); teto = a[i + 1]; so = a[:i] + a[i + 2:]
    for j in ("takes_a", "takes_b"):
        plano = B / f"seedance/{j}.json"
        if not plano.exists(): continue
        J = ler(f"seedance/{j}.json"); ids = [s["id"] for s in J["sequencias"] if not so or s["id"][:-1] in so or s["id"] in so]
        for passada in range(2):
            falta = libera([i for i in ids if not take(i).exists()], J["projeto"])
            for k in range(0, len(falta), 3):
                if PARAR.exists(): raise SystemExit("PARAR_GERACAO")
                L = falta[k:k + 3]; sem = [i for i in L if not (B / f"render/guia/{i[:-1]}.ok").exists()]
                if sem: raise SystemExit(f"sem guia: {sem}. Rode  python fatias.py guias")
                print("==", *L, flush=True); s = ",".join(L); p = plano.relative_to(RAIZ).as_posix()
                if ponte("preparar", p, "--ids", s): raise SystemExit("o preparar falhou; nada foi gerado neste lote")
                ponte("gerar", p, "--ids", s, "--teto", teto); ponte("baixar", p, "--ids", s)
        print(j, "baixados", sum(take(i).exists() for i in ids), "de", len(ids))


if __name__ == "__main__": main()
