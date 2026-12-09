"""PADRÃO (método do ia11): gera os takes de um plano UM POR VEZ pelo site (modo humano):
gerar_web -> esperar_no -> conferir_take -> pausa de gente.
    python projetos/<nome>/ferramentas/fila.py projetos/<nome>/seedance/takes.json u01 u02 ...   [perfil DREAMINA_PROFILE do .env, porta 9333]
    (DREAMINA_WEB_PORTA e DREAMINA_PROFILE no ambiente trocam a conta)
Para tudo no 1º problema (envio não confirmado, 20046, falha do nó) e não tenta de novo sozinho.
Log: projetos/<nome>/seedance/fila_up.log
"""
import os, random, subprocess, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]  # projetos/<nome>/ferramentas -> raiz
sys.path.insert(0, str(RAIZ))
from kit.config import env_para_ambiente  # noqa: E402
env_para_ambiente("DREAMINA_")
PLANO = sys.argv[1]
LOG = (RAIZ / PLANO).parent / "fila.log"
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
ENV.setdefault("DREAMINA_WEB_PORTA", "9333")


def log(msg):
    linha = f"{time.strftime('%H:%M:%S')} {msg}"
    print(linha, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")


def rodar(args, timeout):
    try:
        r = subprocess.run([sys.executable, *args], cwd=RAIZ, env=ENV, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:  # gerar_web às vezes trava no fechamento DEPOIS de enviar: guardar a saída
        txt = lambda b: b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
        return txt(e.stdout) + txt(e.stderr) + "\nTIMEOUT"


def main():
    ids = sys.argv[2:]
    for k, tid in enumerate(ids):
        if k:
            p = random.randint(60, 150)
            log(f"pausa de {p} s")
            time.sleep(p)
        log(f"{tid}: enviando")
        out = rodar(["seedance/gerar_web.py", PLANO, tid, "--modelo", "seedance_2.5_draft", "--res", "480P"], 900)
        envio = [l for l in out.splitlines() if l.startswith(tid)]
        for l in envio:
            log("   " + l)
        if "20046" in out or not any("enviado" in l for l in envio):
            log(f"{tid}: envio NÃO confirmado; parando a fila. Fim da saída:\n" + "\n".join(out.splitlines()[-15:]))
            return 1
        out = rodar(["seedance/esperar_no.py", PLANO, f"{tid}@seedance_2.5_draft"], 1800)
        fim = out.strip().splitlines()[-1] if out.strip() else "?"
        log(f"   {fim}")
        if "success" not in out:
            log(f"{tid}: o nó não terminou bem; parando a fila.\n" + "\n".join(out.splitlines()[-8:]))
            return 1
        out = rodar(["seedance/conferir_take.py", PLANO, tid, "seedance_2.5_draft"], 600)
        for l in out.strip().splitlines()[-3:]:
            log("   " + l)
    log("fila concluída")
    return 0


if __name__ == "__main__":
    sys.exit(main())
