"""Gera takes do Seedance em CADEIAS: dentro da cadeia, em ordem (o take seguinte usa a ponte do anterior); cadeias diferentes
em paralelo. Para cada take: preparar -> orcar (confere o teto) -> gerar pelo site (gerar_web.py) -> esperar -> baixar.
    python seedance/rodar_cadeias.py <plano.json> "b01_t1@seedance_2.5,b01_t2;b02_t1,b02_t2" [--modelo seedance_2.5_draft] [--res 480P]
"id@modelo" gera aquele take em outro modelo (resolução: seedance_2.5 = 720P, draft = 480P).
                                     [--teto-take 2000] [--paralelo 3]
Take já baixado (takes/<id>_<modelo>.mp4) é pulado. Tudo que grava o estado.json ou mexe no navegador passa por um cadeado
(um de cada vez); só a espera roda em paralelo. Log: <pasta do plano>/rodar_cadeias.log
"""
import json, re, subprocess, sys, threading, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import os
os.environ["PYTHONIOENCODING"] = "utf-8"  # os scripts filhos imprimem acento sem quebrar a leitura
EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
plano_p = Path(sys.argv[1]).resolve()
cadeias = [c.split(",") for c in sys.argv[2].split(";") if c]


def opt(n, p):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else p


MOD, RES = opt("--modelo", "seedance_2.5_draft"), opt("--res", "480P")
TETO, PAR = int(opt("--teto-take", "2000")), int(opt("--paralelo", "3"))
ESPERA_MAX = int(opt("--espera-max", "240"))  # minutos por take
plano = json.loads(plano_p.read_text(encoding="utf-8"))
TAKES = plano_p.parent / "takes"
LOG = plano_p.parent / "rodar_cadeias.log"
trava, trava_log = threading.Lock(), threading.Lock()


def log(msg):
    linha = f"{time.strftime('%H:%M:%S')} {msg}"
    with trava_log:
        print(linha, flush=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(linha + "\n")


def py(*args):
    p = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (p.stdout or "") + (p.stderr or "")
    return p.returncode, "\n".join(l for l in out.splitlines() if "eprecat" not in l)  # sem o aviso do Node


def no_de(sid, mod):
    return json.loads((plano_p.parent / "estado.json").read_text(encoding="utf-8"))["nos"].get(f"{sid}@{mod}", {})


def status(no):
    try:
        return _status(no)
    except Exception as e:  # CLI falhou uma vez (resposta vazia/rede): tenta de novo no próximo ciclo (03/12)
        log(f"aviso: status do nó {no} ilegível ({type(e).__name__}), tento de novo")
        return "ilegível"


def _status(no):
    p = subprocess.run([EXE, "--format", "json", "--profile", plano.get("perfil", "default"), "node", "show", "--project-id",
                        plano["projeto"], "--node-id", no], capture_output=True, text=True, encoding="utf-8")
    v = sorted([r for r in json.loads(p.stdout)["data"]["nodes"][0]["node"].get("resources") or [] if r.get("type") == "video"],
               key=lambda r: int(r.get("createdAt") or 0))
    return v[-1]["status"] if v else "sem recurso"


RES_MOD = {"seedance_2.5": "720P", "seedance_2.5_draft": "480P"}


def ocupando():
    """Gerações em andamento no canvas da conta (quando --paralelo 1 espera uma vaga por vez)."""
    def cli(*a):
        p = subprocess.run([EXE, "--format", "json", "--profile", plano.get("perfil", "default"), *a],
                           capture_output=True, text=True, encoding="utf-8")
        return json.loads(p.stdout)["data"]
    try:
        telas = cli("canvas", "ls")
        telas = telas.get("canvases") or telas.get("items") or []
        rodando = []
        for c in telas[:8]:
            for it in cli("node", "find", "--project-id", c["projectId"], "--status", "running").get("items") or []:
                try:  # 05/12: geração fantasma (b07_t2 de 04/12 21:46 "running" há 22 h) não ocupa a vaga
                    recs = cli("node", "show", "--project-id", c["projectId"], "--node-id", it["nodeId"])["nodes"][0]["node"].get("resources") or []
                    ts = max(int(r.get("createdAt") or 0) for r in recs if r.get("status") == "running")
                    ts = ts / 1000 if ts > 1e11 else ts
                    if time.time() - ts > 3 * 3600:
                        continue
                except Exception:
                    pass
                rodando.append(f"{c.get('name')}/{it.get('title')}")
        return rodando
    except Exception:
        return []


def esperar_vaga(sid):
    avisado, t0 = None, time.time()
    while time.time() - t0 < 8 * 3600:
        r = ocupando()
        if not r:
            return True
        if r != avisado:
            log(f"{sid}: vaga ocupada por {', '.join(r)} - espero a vaga")
            avisado = r
        time.sleep(20)
    log(f"{sid}: fila ocupada por 8 h - parei")
    return False


SALDO_MIN = int(opt("--saldo-min", "0"))  # --cli: não envia se o saldo da conta estiver abaixo disto


def enviar_cli(sid, mod, cred):
    """Envio pago pela CLI (node confirm com teto + node run). Grava o submitId; em falha, tira e trava a fila."""
    import uuid
    est_p = plano_p.parent / "estado.json"
    perfil, proj = plano.get("perfil", "default"), plano["projeto"]

    def cli(*a):
        p = subprocess.run([EXE, "--format", "json", "--profile", perfil, *a], capture_output=True, text=True, encoding="utf-8")
        try:
            return json.loads(p.stdout)
        except Exception:
            return {"ok": False, "erro": (p.stdout + p.stderr)[-400:]}
    conta = cli("auth", "account")
    saldo0 = int(float(conta.get("data", {}).get("availableCredits", 0)))
    if saldo0 - cred < SALDO_MIN:
        log(f"{sid}: saldo {saldo0} - {cred} ficaria abaixo do mínimo {SALDO_MIN} - parei")
        (RAIZ / "PARAR_GERACAO").write_text(f"{sid}: saldo mínimo da conta {perfil} atingido", encoding="utf-8")
        return False
    no = no_de(sid, mod)["nodeId"]
    for k in range(4):  # 05/12: nó recém-criado às vezes dá "request could not be completed" no confirm; segundos depois funciona
        tok = cli("node", "confirm", "--project-id", proj, "--credit-ceiling", str(cred), "--node-id", no)
        token = (tok.get("data") or {}).get("creditConfirmationToken") or (tok.get("data") or {}).get("token")
        if token:
            break
        time.sleep(20)
    if not token:
        log(f"{sid}: confirm sem token: {json.dumps(tok, ensure_ascii=False)[:300]}")
        return False
    sub = str(uuid.uuid4())
    est = json.loads(est_p.read_text(encoding="utf-8"))
    est["nos"][f"{sid}@{mod}"].update({"submitId": sub, "via": f"cli {perfil}", "creditos": str(cred), "saldo_antes": saldo0})
    est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
    r = cli("node", "run", "--project-id", proj, "--credit-token", token, "--node-id", no, "--submit-id", sub)
    if not r.get("ok"):
        txt = json.dumps(r, ensure_ascii=False)[:400]
        est = json.loads(est_p.read_text(encoding="utf-8"))
        est["nos"][f"{sid}@{mod}"].pop("submitId", None)
        est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"{sid}: node run recusou: {txt}")
        (RAIZ / "PARAR_GERACAO").write_text(f"{sid}: node run recusou na conta {perfil}: {txt[:200]}", encoding="utf-8")
        return False
    return True


PEDIDO = RAIZ / "PEDIDO_CLIQUE.json"   # --brave: o Claude clica Gerar no Brave do usuário (Claude in Chrome)
FALHOU = RAIZ / "CLIQUE_FALHOU.txt"    # o Claude escreve aqui se o clique não gerou (ex. 20046)


def _videos(no):
    p = subprocess.run([EXE, "--format", "json", "--profile", plano.get("perfil", "default"), "node", "show", "--project-id",
                        plano["projeto"], "--node-id", no], capture_output=True, text=True, encoding="utf-8")
    return sorted([r for r in json.loads(p.stdout)["data"]["nodes"][0]["node"].get("resources") or [] if r.get("type") == "video"],
                  key=lambda r: int(r.get("createdAt") or 0))


def enviar_brave(sid, mod):
    """05/12: pede o clique (PEDIDO_CLIQUE.json + linha no log), espera aparecer o recurso novo no nó, confere custo 0."""
    chave = f"{sid}@{mod}"
    no = no_de(sid, mod)["nodeId"]
    antes = len(_videos(no))
    FALHOU.unlink(missing_ok=True)
    PEDIDO.write_text(json.dumps({"sid": sid, "node": no, "titulo": f"{sid}", "antes": antes, "hora": time.strftime("%H:%M")}), encoding="utf-8")
    log(f"PEDIDO_CLIQUE {sid} {no}")
    t0 = time.time()
    while time.time() - t0 < 3 * 3600:
        time.sleep(15)
        if FALHOU.exists():
            motivo = FALHOU.read_text(encoding="utf-8").strip()
            PEDIDO.unlink(missing_ok=True)
            if "20046" in motivo:
                (RAIZ / "PARAR_GERACAO").write_text(f"{sid}: Dreamina recusou com 20046 no Brave - esperar horas", encoding="utf-8")
            log(f"{sid}: clique no Brave não gerou: {motivo}")
            return False
        try:
            v = _videos(no)
        except Exception:
            continue
        if len(v) > antes:
            r = v[-1]
            cr = str(r.get("creditsAmount", "?"))
            est_p = plano_p.parent / "estado.json"
            est = json.loads(est_p.read_text(encoding="utf-8"))
            est["nos"][chave].update({"submitId": r["submitId"], "via": "brave", "creditos": cr})
            est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
            PEDIDO.unlink(missing_ok=True)
            if cr not in ("0", "0.0"):
                (RAIZ / "PARAR_GERACAO").write_text(f"{sid}: creditsAmount {cr} no Brave", encoding="utf-8")
                log(f"{sid}: COBROU {cr} créditos - parei tudo")
                return False
            log(f"{sid}: enviado pelo Brave ({r.get('status')}), créditos {cr}")
            return True
    PEDIDO.unlink(missing_ok=True)
    log(f"{sid}: 3 h sem o clique no Brave - parei")
    return False


def take(item):
    sid, _, mod = item.partition("@")
    mod = mod or MOD
    res = RES_MOD.get(mod, RES)
    if (TAKES / f"{sid}_{mod}.mp4").exists():
        log(f"{sid}: já baixado, pulando")
        return True
    with trava:
        if (RAIZ / "PARAR_GERACAO").exists():
            log(f"{sid}: PARAR_GERACAO existe ({(RAIZ / 'PARAR_GERACAO').read_text(encoding='utf-8')}) - parei a cadeia")
            return False
        if not no_de(sid, mod).get("submitId"):
            rc, out = py(str(RAIZ / "dreamina.py"), "preparar", str(plano_p), "--ids", sid, "--modelo", mod)
            if rc:
                log(f"{sid}: ERRO no preparar: {out[-400:]}")
                return False
            rc, out = py(str(RAIZ / "dreamina.py"), "orcar", str(plano_p), "--ids", sid, "--modelo", mod)
            m = re.search(rf"{re.escape(sid)}@\S+\s+\d+ s\s+\S+\s+(\d+) cr", out)
            cred = int(m.group(1)) if m else None
            if cred is None or cred > TETO:
                log(f"{sid}: orçamento {cred} acima do teto {TETO} (ou ilegível) - parei a cadeia")
                return False
            if "--cli" in sys.argv:  # envio pago direto pela CLI (node confirm + node run)
                if not enviar_cli(sid, mod, cred):
                    return False
                via_cli = True
            else:
                via_cli = False
            if not via_cli and PAR == 1 and not esperar_vaga(sid):
                return False
            out = "enviado (cli)" if via_cli else py(str(RAIZ / "gerar_web.py"), str(plano_p), sid, "--modelo", mod, "--res", res)[1]
            # reenvio SÓ se o gerar_web não chegou a clicar em Generate (cobrança dupla veio de reenviar após clique)
            if not via_cli and "enviado" not in out and "CLIQUEI-GENERATE" not in out:
                time.sleep(20)
                rc, out = py(str(RAIZ / "gerar_web.py"), str(plano_p), sid, "--modelo", mod, "--res", res)
            for k in range(40):
                if via_cli or "enviado" in out or "NÃO GEROU" not in out or (RAIZ / "PARAR_GERACAO").exists() or no_de(sid, mod).get("submitId"):
                    break
                log(f"{sid}: vaga ainda ocupada (sem recurso novo), tento de novo em 1,5 min ({k + 1}/40)")
                time.sleep(90)
                if PAR == 1 and not esperar_vaga(sid):
                    return False
                rc, out = py(str(RAIZ / "gerar_web.py"), str(plano_p), sid, "--modelo", mod, "--res", res)
            if "enviado" not in out:
                log(f"{sid}: NÃO enviado: {out.strip()[-300:]}")
                return False
            log(f"{sid}: enviado, {cred} créditos. {out.strip().splitlines()[-1]}")
    no, t0 = no_de(sid, mod)["nodeId"], time.time()
    while True:
        st = status(no)
        if st in ("success", "failed", "canceled"):
            break
        if time.time() - t0 > ESPERA_MAX * 60:
            log(f"{sid}: passou de {ESPERA_MAX} min, parei a cadeia")
            return False
        time.sleep(30)
    if st != "success":
        log(f"{sid}: terminou como {st} - parei a cadeia")
        return False
    with trava:
        rc, out = py(str(RAIZ / "esperar_no.py"), str(plano_p), f"{sid}@{mod}", "--max-min", "2")
    ok = (TAKES / f"{sid}_{mod}.mp4").exists()
    log(f"{sid}: {'baixado' if ok else 'FALHA ao baixar'} ({(time.time() - t0) / 60:.1f} min)")
    return ok


def cadeia(c):
    for sid in c:
        try:
            ok = take(sid)
        except Exception as e:  # nunca deixar o thread morrer calado (03/12: b13_t1 sumiu e a fila andou)
            log(f"{sid}: ERRO inesperado {type(e).__name__}: {e}")
            ok = False
        if not ok:
            log(f"cadeia {c[0]}...: interrompida em {sid}")
            if PAR == 1 and not (RAIZ / "PARAR_GERACAO").exists():  # fila única: parar tudo se o take anterior falhou
                (RAIZ / "PARAR_GERACAO").write_text(f"{sid}: cadeia interrompida (ver log)", encoding="utf-8")
            return


fila = list(cadeias)
trabs = []
while fila or trabs:
    trabs = [t for t in trabs if t.is_alive()]
    while fila and len(trabs) < PAR:
        t = threading.Thread(target=cadeia, args=(fila.pop(0),))
        t.start()
        trabs.append(t)
        time.sleep(5)
    time.sleep(5)
log("fim")
