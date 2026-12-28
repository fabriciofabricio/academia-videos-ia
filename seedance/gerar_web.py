"""Dispara pelo SITE a geração de nós já preparados pela CLI (útil quando a conta gera pelo navegador do canvas).
Usa o Chrome aberto por `seedance/dreamina_web.py abrir` (porta 9333, já logado).
    python seedance/gerar_web.py <plano.json> b02,b03 [--modelo seedance_2.5_draft] [--res 480P]
Para cada id: seleciona o nó "<id> <TITULO> [<modelo>]" no canvas, confere a resolução no painel, clica Generate, registra
o saldo antes/depois e grava o submitId (lido do `node show`) no estado.json. Depois, `seedance/esperar_no.py` espera e baixa.
"""
import os, json, random, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import humano as H  # 06/12: modo humano (mouse em curva, pausas); --sem-humano volta ao clique direto

EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
plano_p = Path(sys.argv[1]).resolve()
ids = sys.argv[2].split(",")
modelo = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "seedance_2.5"
res = sys.argv[sys.argv.index("--res") + 1] if "--res" in sys.argv else "720P"
plano = json.loads(plano_p.read_text(encoding="utf-8"))
est_p = plano_p.parent / "estado.json"
PARAR = Path(__file__).with_name("PARAR_GERACAO")  # existe = nenhuma geração nova (rodar_cadeias também respeita)
HUMANO = "--sem-humano" not in sys.argv


def clicar(pg, loc):
    H.clicar(pg, loc) if HUMANO else loc.click()


def esperar(pg, s):
    H.ocioso(pg, s) if HUMANO else pg.wait_for_timeout(int(s * 1000))


fim = modelo[-5:]  # o rótulo do nó no canvas é truncado: "b02 B02...ce_2.5]", "..._draft]"


def recursos(no):
    p = subprocess.run([EXE, "--format", "json", "--profile", plano.get("perfil", "default"), "node", "show", "--project-id",
                        plano["projeto"], "--node-id", no], capture_output=True, text=True, encoding="utf-8")
    return sorted([r for r in json.loads(p.stdout)["data"]["nodes"][0]["node"].get("resources") or [] if r.get("type") == "video"],
                  key=lambda r: int(r.get("createdAt") or 0))  # a API lista do mais novo ao mais velho


def saldo_tela(pg):
    m = re.search(r"\n(\d{4,7})\n", pg.inner_text("body"))
    return int(m.group(1)) if m else None


with sync_playwright() as p:
    nav = p.chromium.connect_over_cdp(f"http://127.0.0.1:{os.environ.get('DREAMINA_WEB_PORTA', '9333')}")
    # 06/12: a aba do canvas DESTE plano (com várias abas abertas, a 1ª do Dreamina podia ser de outro vídeo)
    # 06/12: sem aba deste projeto, ABRE uma nova; nunca usar a aba de outro projeto (b10c_t1 caiu na aba do ia11)
    # 06/12: canvas numa janela própria se a aba estiver lenta (aba de trás = 2 quadros/s, o mouse humano travava)
    pg = H.aba_propria(nav, f"https://dreamina.capcut.com/ai-tool/ai-canvas/{plano['projeto']}", plano["projeto"])
    ja_gerou = False
    for sid in ids:
        est = json.loads(est_p.read_text(encoding="utf-8"))
        chave = f"{sid}@{modelo}"
        no = est["nos"][chave]["nodeId"]
        if PARAR.exists():
            print(sid, "PARAR_GERACAO existe - não gerei:", PARAR.read_text(encoding="utf-8"), flush=True)
            break
        if est["nos"][chave].get("submitId"):
            print(sid, "já enviado, pulando")
            continue
        ja = recursos(no)
        antes_recs = len(ja)
        if ja and "--forcar" not in sys.argv:  # nó já gerou: registrar e NÃO clicar (cobrança dupla do b07_t1 em 03/12)
            est = json.loads(est_p.read_text(encoding="utf-8"))
            est["nos"][chave].update({"submitId": ja[-1]["submitId"], "via": "site (já existia)"})
            est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{sid}: enviado (já existia no nó: {ja[-1]['status']}); não cliquei", flush=True)
            continue
        if ja_gerou and HUMANO:  # 06/12: intervalo de gente entre um take e outro (fila em sequência chama a atenção)
            intervalo = random.uniform(90, 240)
            print(sid, f"intervalo humano de {intervalo:.0f} s antes do próximo", flush=True)
            esperar(pg, intervalo)
        pg.reload()
        esperar(pg, random.uniform(6, 9))
        # o nó do React Flow tem data-testid="rf__node-<nodeId>" (o rótulo de texto some com o zoom afastado)
        clicar(pg, pg.locator(f'[data-testid="rf__node-{no}"], [data-id="{no}"]').first)
        esperar(pg, random.uniform(3, 5))
        corpo = pg.inner_text("body")
        if "9:16" not in corpo or res.lower() not in corpo.lower():  # "9:16 720P" ou "9:16" + "480p draft"
            print(sid, f"PAINEL SEM '9:16 {res}' - não gerei")
            continue
        s0 = saldo_tela(pg)
        botao = pg.get_by_role("button", name=re.compile(r"^\s*(Generate|Gerar|Hasilkan)\s*$")).last
        for _ in range(30):  # logo depois do reload o botão às vezes ainda está desabilitado (b07_t1, 03/12)
            if botao.is_enabled():
                break
            pg.wait_for_timeout(2000)
        else:
            print(sid, "BOTAO GENERATE DESABILITADO - não gerei")
            continue
        rede = []  # diagnóstico (04/12): respostas do servidor ao clique

        def _resp(r):
            try:
                if r.request.method == "POST":
                    rede.append(f"{r.status} {r.url[:160]}\n{r.text()[:1500]}")
            except Exception:
                pass
        pg.on("response", _resp)
        print(sid, "CLIQUEI-GENERATE", flush=True)  # a partir daqui pode ter cobrado: nunca reenviar sem conferir o nó
        clicar(pg, botao)
        ja_gerou = True
        # o recurso novo pode levar bem mais que 8 s para aparecer; concluir "não gerou" cedo demais levou a cliques
        # repetidos (2 cobranças) em 03/12. Espera até 2 min antes de desistir.
        for _ in range(24):
            esperar(pg, 5)
            recs = recursos(no)
            if len(recs) > antes_recs:
                break
        s1 = saldo_tela(pg)
        if len(recs) <= antes_recs:
            try:  # diagnóstico (04/12): o site recusa sem nada gerando na conta
                Path(__file__).with_name("ultimo_nao_gerou.txt").write_text(pg.inner_text("body"), encoding="utf-8")
                Path(__file__).with_name("ultimo_nao_gerou_rede.txt").write_text("\n\n".join(rede), encoding="utf-8")
            except Exception:
                pass
            if any('"ret":"20046"' in x for x in rede):  # trava anti-abuso do Dreamina (04/12): insistir agrava
                PARAR.write_text(f"{sid}: Dreamina recusou com 20046 (atividade incomum na conta) - esperar horas", encoding="utf-8")
                print(sid, "NÃO GEROU: TRAVA 20046 (atividade incomum na conta) - parei tudo", flush=True)
                continue
            print(sid, "NÃO GEROU (sem recurso novo). Texto novo:",
                  [l for l in pg.inner_text("body").splitlines() if l.strip() and l not in corpo.splitlines()][:10])
            continue
        cr = str(recs[-1].get("creditsAmount", "?"))
        est = json.loads(est_p.read_text(encoding="utf-8"))
        est["nos"][chave].update({"submitId": recs[-1]["submitId"], "via": "site", "creditos": cr, "saldo_antes_site": s0, "saldo_depois_site": s1})
        est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{sid}: enviado ({recs[-1]['status']}), saldo {s0} -> {s1}", flush=True)
