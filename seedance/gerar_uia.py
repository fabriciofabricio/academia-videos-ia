"""Gera takes no Unlimited pelo seu Chrome NORMAL, sem CDP/automação (12/12/2026). Só para conta com o interruptor
"Unlimited" no painel do nó (ele confere preço 0 antes de clicar); sem Ilimitado, use a fila.py do molde (rascunho 480p).
Abra o canvas do projeto numa janela do Chrome antes. Guia: receitas/seedance-cli-e-contas.md ("Gerar clicando no seu Chrome normal").

O Chrome aberto pelo script com --remote-debugging-port levou 20046 ("unusual activity") ao clicar em Generate; no Chrome
do próprio usuário o Dreamina gera. Aqui não há conexão de depuração: a página é lida pela acessibilidade do Windows (UIA,
pywinauto) e o clique é o mouse real do sistema.

    python seedance/gerar_uia.py <plano.json> h2_t02b,t04c,t09e [--versoes 1] [--repetir] [--estado-modelo seedance_2.5]

Para cada take (em ordem; --repetir volta ao início da lista sem fim, para fazer mais versões do mesmo nó):
  1. espera a conta não ter nenhuma geração rodando (CLI, todas as telas);
  2. foca o Chrome do usuário, clica no nó "Videos node: <id> ";
  3. confere no painel: o nó selecionado é o <id>, "720P", interruptor Unlimited LIGADO e "Current price 0";
  4. anota o saldo (CLI), clica Generate, confirma o recurso novo em até 2 min e o saldo igual;
  5. espera o vídeo e baixa em <pasta do plano>/takes/<id>_seedance_2.5.mp4 (versões seguintes: _v2, _v3...).
Para tudo (seedance/PARAR_GERACAO) se: 20046 na tela, saldo caiu, painel errado. Log: <pasta do plano>/gerar_uia.log
"""
import json, random, subprocess, sys, time
from pathlib import Path

from pywinauto import Desktop, keyboard, mouse

import os
RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ.parent))
from kit.config import env_para_ambiente  # noqa: E402
env_para_ambiente("DREAMINA_")  # DREAMINA_PROFILE do .env
EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
PARAR = RAIZ / "PARAR_GERACAO"
plano_p = Path(sys.argv[1]).resolve()
ids = sys.argv[2].split(",")
plano = json.loads(plano_p.read_text(encoding="utf-8"))
PERFIL, PROJ = os.environ.get("DREAMINA_PROFILE") or plano.get("perfil", "default"), plano["projeto"]
TAKES = plano_p.parent / "takes"
LOG = plano_p.parent / "gerar_uia.log"
REPETIR = "--repetir" in sys.argv
MOD = sys.argv[sys.argv.index("--estado-modelo") + 1] if "--estado-modelo" in sys.argv else "seedance_2.5"


def log(m):
    linha = f"{time.strftime('%H:%M:%S')} {m}"
    print(linha, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(linha + "\n")


def cli(*a):
    for k in range(4):
        p = subprocess.run([EXE, "--format", "json", "--profile", PERFIL, *a], capture_output=True, text=True, encoding="utf-8")
        try:
            return json.loads(p.stdout)
        except Exception:
            time.sleep(10)
    return {}


def saldo():
    return int(float((cli("auth", "account").get("data") or {}).get("availableCredits", -1)))


def no_id(tid):
    est = json.loads((plano_p.parent / "estado.json").read_text(encoding="utf-8"))["nos"]
    for chave in (f"{tid}@{MOD}", f"{tid}@seedance_2.5", f"{tid}@seedance_2.5_draft"):
        if chave in est:
            return est[chave]["nodeId"]
    raise SystemExit(f"{tid}: sem nó no estado.json")


def videos(nid):
    d = cli("node", "show", "--project-id", PROJ, "--node-id", nid)
    n = d["data"]["nodes"][0]["node"]
    return sorted([r for r in n.get("resources") or [] if r.get("type") == "video"], key=lambda r: int(r.get("createdAt") or 0))


def ocupado():
    rod = []
    telas = (cli("canvas", "ls").get("data") or {})
    telas = telas.get("canvases") or telas.get("items") or []
    for c in telas[:8]:
        for it in (cli("node", "find", "--project-id", c["projectId"], "--status", "running").get("data") or {}).get("items") or []:
            try:
                recs = cli("node", "show", "--project-id", c["projectId"], "--node-id", it["nodeId"])["data"]["nodes"][0]["node"].get("resources") or []
                rr = [int(r.get("createdAt") or 0) for r in recs if r.get("status") == "running"]
                if not rr:  # 12/12: nó recém-criado, sem geração nenhuma, aparece como "running" na busca (pov01)
                    continue
                ts = max(rr)
                ts = ts / 1000 if ts > 1e11 else ts
                if time.time() - ts > 3 * 3600:  # geração fantasma não ocupa a vaga
                    continue
            except Exception:
                pass
            rod.append(f"{c.get('name')}/{it.get('title')}")
    return rod


JANELA = os.environ.get("DREAMINA_JANELA", "")  # parte do título do canvas certo, quando há dois projetos abertos ao mesmo tempo


def _achar_janela():
    d = Desktop(backend="uia")
    for w in d.windows(class_name="Chrome_WidgetWin_1"):
        if "Dreamina" not in (w.window_text() or "") or (JANELA and JANELA not in (w.window_text() or "")):
            continue
        cmd = subprocess.run(["powershell", "-NoProfile", "-Command",
                              f"(Get-CimInstance Win32_Process -Filter 'ProcessId={w.process_id()}').CommandLine"],
                             capture_output=True, text=True).stdout
        if "remote-debugging" not in cmd:  # só o Chrome normal do usuário
            return w
    return None


def janela():
    w = _achar_janela()
    if w:
        return w
    # 14/12: a janela do canvas foi fechada com a fila rodando -> reabre no Chrome normal (minimizada) e espera carregar
    url = f"https://dreamina.capcut.com/ai-tool/ai-canvas/{PROJ}"
    log("a janela do canvas não estava aberta - reabri no Chrome")
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    f"Start-Process chrome.exe -ArgumentList '--new-window','{url}' -WindowStyle Minimized"])
    for _ in range(12):
        time.sleep(10)
        w = _achar_janela()
        if w:
            time.sleep(15)  # o canvas termina de montar os nós
            return w
    raise SystemExit("o Chrome do usuário com o canvas do Dreamina não está aberto (e não consegui reabrir)")


def coberto(w):
    """Nome da janela que cobre a área de trabalho do canvas (nó, painel e Generate), ou '' se está tudo à mostra."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.WindowFromPoint.argtypes = [wintypes.POINT]
    u.WindowFromPoint.restype = wintypes.HWND
    u.GetAncestor.restype = wintypes.HWND
    r = w.rectangle()
    # só a faixa onde o nó fica e o painel abre (os pontos exatos de clique são conferidos de novo com ponto_coberto)
    for fx in (0.3, 0.4, 0.5):
        for fy in (0.2, 0.3, 0.45):
            x, y = int(r.left + (r.right - r.left) * fx), int(r.top + (r.bottom - r.top) * fy)
            h = u.GetAncestor(u.WindowFromPoint(wintypes.POINT(x, y)), 2)
            # só janela SEMPRE POR CIMA (PiP, etc.) conta: as outras o set_focus resolve
            if h and h != w.handle and u.GetWindowLongW(h, -20) & 0x8:
                buf = ctypes.create_unicode_buffer(200)
                u.GetWindowTextW(h, buf, 200)
                return buf.value or f"hwnd {h}"
    return ""


def ponto_coberto(w, x, y):
    """True se uma janela sempre-por-cima (PiP) está no ponto (x, y)."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    u.WindowFromPoint.argtypes = [wintypes.POINT]
    u.WindowFromPoint.restype = wintypes.HWND
    u.GetAncestor.restype = wintypes.HWND
    h = u.GetAncestor(u.WindowFromPoint(wintypes.POINT(int(x), int(y))), 2)
    return bool(h and h != w.handle and u.GetWindowLongW(h, -20) & 0x8)


def textos(w):
    out = []
    for el in w.descendants():
        try:
            nome = el.window_text()
        except Exception:
            continue
        if nome and "connection" not in nome:
            out.append((el, el.element_info.control_type, nome))
    return out


def pausa(a, b):
    time.sleep(random.uniform(a, b))


def destino(tid):
    TAKES.mkdir(parents=True, exist_ok=True)  # 18/12: sem a pasta o download do CLI falhava calado
    alvo = TAKES / f"{tid}_seedance_2.5.mp4"
    if (TAKES / f"{tid}_seedance_2.5_draft.mp4").exists():  # take já aprovado (ex.: t06f): a nova geração não toma o lugar dele
        alvo = TAKES / f"{tid}_seedance_2.5_v2.mp4"
    k = 3 if alvo.name.endswith("_v2.mp4") else 2
    while alvo.exists():
        alvo = TAKES / f"{tid}_seedance_2.5_v{k}.mp4"
        k += 1
    return alvo


def gerar(tid):
    nid = no_id(tid)
    t0 = time.time()
    while True:
        if PARAR.exists():
            log(f"{tid}: PARAR_GERACAO existe - parei")
            return False
        r = ocupado()
        if not r:
            break
        if time.time() - t0 > 8 * 3600:
            log(f"{tid}: conta ocupada há 8 h - parei")
            return False
        log(f"{tid}: esperando a vaga ({', '.join(r)})") if int(time.time() - t0) % 600 < 31 else None
        time.sleep(30)
    antes = videos(nid)
    w = janela()
    w.set_focus()
    pausa(1.5, 3)
    # 14/12: o usuário usava o PC com um vídeo em picture-in-picture (janela sempre por cima) em cima do canvas; o clique
    # de mouse cairia nele. Espera a área do canvas ficar descoberta, sem mexer na janela do usuário.
    t_esp = time.time()
    def cob_estavel():  # 14/12: o PiP some por um instante quando o Chrome troca o foco; exige 2 leituras livres seguidas
        c = coberto(w)
        if c:
            return c
        time.sleep(5)
        return coberto(w)

    while (cob := cob_estavel()):
        if int(time.time() - t_esp) % 600 < 31:
            log(f"{tid}: canvas coberto por outra janela ({cob}) - espero ela sair para clicar")
        time.sleep(30)
    w.set_focus()
    pausa(1, 2)
    keyboard.send_keys("{ESC}")  # 14/12: fecha o painel do nó anterior (a roda do mouse em cima dele rola o painel, não o canvas)
    pausa(1, 2)
    # 18/12: o canvas reaberto veio com a barra lateral "Asset management" aberta; a roda do mouse rolava a lista de
    # assets e o nó nunca aparecia ("não achei") -> fecha a barra antes de procurar
    try:
        jr_ = w.rectangle()
        el = Desktop(backend="uia").from_point(jr_.left + 300, jr_.top + 700)
        if "assets-sidebar" in (el.element_info.class_name or ""):
            bt = [e for e in w.descendants(control_type="Button") if e.window_text() == "Asset management"]
            if bt:
                rb = bt[0].rectangle()
                mouse.click(coords=(rb.mid_point().x, rb.mid_point().y))
                log(f"{tid}: fechei a barra lateral de assets (ela tomava a rolagem do canvas)")
                pausa(2, 3)
    except Exception as e:
        log(f"{tid}: não consegui conferir a barra de assets ({e})")
    no = [e for e in w.descendants(control_type="Group") if (e.window_text() or "").startswith(f"Videos node: {tid} ")]
    # 14/12: o canvas só expõe na acessibilidade os nós perto da área visível (e com zoom de 12%, nenhum).
    # Nó não achado -> zoom ~29% pelo menu "Zoom options" (UIA, sem mouse) e rola o canvas procurando: desce, sobe, lados.
    def achar():
        return [e for e in w.descendants(control_type="Group") if (e.window_text() or "").startswith(f"Videos node: {tid} ")]

    def zoom(alvo):
        tx = textos(w)
        if not any(t == "MenuItem" and n == alvo for _, t, n in tx):
            try:
                next(e for e, t, n in tx if n.startswith("Zoom options")).expand()
            except Exception:
                return
            pausa(1, 2)
            tx = textos(w)
        item = [e for e, t, n in tx if t == "MenuItem" and n == alvo]
        if item:
            try:
                item[0].invoke()
            except Exception:  # 18/12: item do menu sem padrão Invoke (NULL COM) -> clica com o mouse; senão fecha o menu
                try:
                    item[0].click_input()
                except Exception:
                    keyboard.send_keys("{ESC}")
            pausa(2, 3)

    if not no:
        z = next((n for _, t, n in textos(w) if n.startswith("Zoom options")), "")
        pct = int(z.split(",")[-1].strip(" %") or 0) if z else 0
        if not 26 <= pct <= 32:
            zoom("Zoom to 50%")
            for _ in range(3):
                zoom("Zoom Out")
            pausa(2, 3)
            no = achar()
        jr0 = w.rectangle()
        livres = [(x, y) for x in (jr0.left + 300, jr0.left + 620, jr0.left + 900) for y in (jr0.top + 300, jr0.top + 600)
                  if not ponto_coberto(w, x, y)]
        plano_busca = [(-4, False)] * 6 + [(4, False)] * 12 + [(-4, False)] * 6 + [(4, True)] * 4 + [(-4, True)] * 8
        for dente, lado in plano_busca:
            if no or not livres:
                break
            pt = livres[0]
            mouse.move(coords=pt); pausa(0.3, 0.5)
            if lado:
                keyboard.send_keys("{VK_SHIFT down}")
            mouse.scroll(coords=pt, wheel_dist=dente)
            if lado:
                keyboard.send_keys("{VK_SHIFT up}")
            pausa(1.5, 2.5)
            no = achar()
        log(f"{tid}: procurei o nó rolando o canvas - {'achei' if no else 'não achei'}")
    if len(no) > 1:  # 12/12: o rascunho 480p arquivado tem o mesmo nome; fica o de 720p
        no = [e for e in no if "_draft]" not in (e.window_text() or "")]
    if len(no) != 1:
        log(f"{tid}: nó não achado na tela ({len(no)}) - parei (o canvas precisa mostrar o nó)")
        return False
    jr = w.rectangle()

    def visivel(r):
        # 14/12: o painel do nó abre ABAIXO dele e, com prompt longo, passava da borda da tela (Unlimited não ligava):
        # o nó tem de ficar na faixa de cima da janela
        return jr.left + 80 < r.mid_point().x < jr.right - 420 and jr.top + 170 < r.mid_point().y < jr.top + 360

    # 14/12: com zoom alto (100% + escala do Windows) o nó tem ~700 px de altura e nunca cabe na faixa de cima com o painel
    # embaixo -> reduz o zoom pelo menu (sem mouse) até o nó ficar baixo
    for _ in range(5):
        if no[0].rectangle().height() <= 420:
            break
        zoom("Zoom Out")
        no = [e for e in achar() if "_draft]" not in (e.window_text() or "")] or achar()
        if not no:
            log(f"{tid}: o nó sumiu ao reduzir o zoom - parei")
            return False
        log(f"{tid}: nó grande demais na tela - Zoom Out ({no[0].rectangle().height()} px)")

    # 12/12: nó fora da tela -> rola o canvas com a roda do mouse num ponto vazio (1 dente = ~125 px; Shift = lateral)
    for _ in range(14):
        r = no[0].rectangle()
        if visivel(r):
            break
        todos = [e.rectangle() for e in w.descendants(control_type="Group") if (e.window_text() or "").startswith("Videos node")]
        pt = next(((x, y) for x in range(jr.left + 620, jr.right - 450, 40) for y in range(jr.top + 220, jr.bottom - 100, 30)
                   if all(not (q.left - 30 < x < q.right + 30 and q.top - 30 < y < q.bottom + 30) for q in todos)
                   and not ponto_coberto(w, x, y)), None)
        if not pt:
            break
        cy, cx = jr.top + 265, (jr.left + jr.right - 400) // 2
        dy, dx = r.mid_point().y - cy, r.mid_point().x - cx
        mouse.move(coords=pt); pausa(0.3, 0.6)
        if abs(dy) > 90:
            mouse.scroll(coords=pt, wheel_dist=-max(1, min(6, abs(dy) // 125)) * (1 if dy > 0 else -1))
        elif abs(dx) > 150:
            keyboard.send_keys("{VK_SHIFT down}")
            mouse.scroll(coords=pt, wheel_dist=-max(1, min(6, abs(dx) // 125)) * (1 if dx > 0 else -1))
            keyboard.send_keys("{VK_SHIFT up}")
        pausa(1.2, 2)
        no = [e for e in w.descendants(control_type="Group") if (e.window_text() or "").startswith(f"Videos node: {tid} ")]
        no = [e for e in no if "_draft]" not in (e.window_text() or "")] if len(no) > 1 else no
    r = no[0].rectangle()
    if not visivel(r):
        log(f"{tid}: o nó está fora da área visível do canvas ({r}) - parei")
        return False
    # 12/12: o t13i não ficou selecionado com click_input() logo depois da rolagem -> clique de gente, até 3 vezes
    pausa(1.5, 2.5)
    for _ in range(3):
        r = no[0].rectangle()
        x, y = r.mid_point().x + random.randint(-20, 20), r.top + (r.bottom - r.top) // 3 + random.randint(-10, 10)
        while ponto_coberto(w, x, y):  # 14/12: PiP do usuário em cima do nó -> espera
            time.sleep(20)
        mouse.move(coords=(x - 30, y + 20)); pausa(0.15, 0.3)
        mouse.move(coords=(x, y)); pausa(0.3, 0.5)
        mouse.press(coords=(x, y)); pausa(0.08, 0.16)
        mouse.release(coords=(x, y))
        pausa(4, 7)
        tx = textos(w)
        nomes = [n for _, _, n in tx]
        sel = any(n.startswith(f"Rename {tid} ") for n in nomes)
        if sel:
            break
    tam = next((n for _, t, n in tx if t == "Button" and n.startswith("Video size options")), "")
    preco0 = any(n.startswith("Current price 0.") for n in nomes)
    sw = [e for e, t, n in tx if t == "Button" and n == "Unlimited"]
    if sw and sw[-1].iface_toggle.CurrentToggleState != 1:
        # 14/12: o retângulo do painel vem defasado depois de rolar o canvas (o clique caía na barra de tarefas);
        # o padrão Toggle da acessibilidade liga sem mouse e atualiza as posições do painel
        sw[-1].iface_toggle.Toggle()
        pausa(2.5, 4)
        tx = textos(w)
        nomes = [n for _, _, n in tx]
        preco0 = any(n.startswith("Current price 0.") for n in nomes)
        sw = [e for e, t, n in tx if t == "Button" and n == "Unlimited"]
    ligado = bool(sw) and sw[-1].iface_toggle.CurrentToggleState == 1
    if not (sel and "720P" in tam and ligado and preco0):
        log(f"{tid}: painel não confere (selecionado={sel}, tamanho='{tam[:60]}', unlimited={ligado}, preço0={preco0}) - não gerei")
        PARAR.write_text(f"{tid}: painel não confere (gerar_uia)", encoding="utf-8")
        return False
    s0 = saldo()
    bot = [e for e, t, n in tx if t == "Button" and n == "Generate"]
    if not bot:
        log(f"{tid}: sem botão Generate - não gerei")
        return False
    w.set_focus()
    novo = None
    # 12/12: click_input() (aperta e solta no mesmo instante) só deixou o mouse em cima do botão. Clique de gente: chega
    # devagar, para, aperta, segura ~0,1 s e solta. Se em 25 s não aparecer recurso novo, tenta UMA vez pelo Invoke da UIA.
    base_txt = {n for _, _, n in textos(w)}  # 18/12: textos novos que surgirem depois do clique (aviso/toast) vão para o log
    novos_txt = []
    for jeito in ("mouse", "invoke"):
        b0 = [e for e, t, n in textos(w) if t == "Button" and n == "Generate"]
        if not b0:
            break
        c = b0[-1].rectangle().mid_point()
        import ctypes
        alto = ctypes.windll.user32.GetSystemMetrics(1)
        if jeito == "mouse" and not (jr.top + 100 < c.y < alto - 60):  # botão fora da tela (ou atrás da barra): só o Invoke
            continue
        if jeito == "mouse" and ponto_coberto(w, c.x, c.y):  # 14/12: PiP do usuário em cima do botão -> só o Invoke
            continue
        if jeito == "mouse":
            x, y = c.x + random.randint(-6, 6), c.y + random.randint(-4, 4)
            mouse.move(coords=(x - 40, y + 25)); pausa(0.15, 0.3)
            mouse.move(coords=(x - 12, y + 6)); pausa(0.1, 0.2)
            mouse.move(coords=(x, y)); pausa(0.3, 0.6)
            mouse.press(coords=(x, y)); pausa(0.08, 0.16)
            mouse.release(coords=(x, y))
        else:
            b0[-1].invoke()
        log(f"{tid}: cliquei Generate pelo {jeito} (720P, Unlimited, preço 0, saldo {s0})")
        for _ in range(9 if jeito == "mouse" else 24):
            pausa(5, 5)
            v = videos(nid)
            if len(v) > len(antes):
                novo = v[-1]
                break
            tx_ = [n for _, _, n in textos(w)]
            novos_txt += [n[:160] for n in tx_ if n not in base_txt and n[:160] not in novos_txt]
            if any("unusual activity" in n.lower() for n in tx_):
                break
        if novo or any("unusual activity" in n.lower() for _, _, n in textos(w)):
            break
    if not novo:
        msg = [n for _, _, n in textos(w) if "unusual" in n.lower() or "try again" in n.lower()]
        PARAR.write_text(f"{tid}: não gerou pelo Chrome do usuário: {msg[:2]}", encoding="utf-8")
        log(f"{tid}: NÃO GEROU {msg[:2]} - parei tudo; textos novos na tela: {novos_txt[:12]}")
        return False
    s1 = saldo()
    if s0 >= 0 and s1 >= 0 and s1 < s0:
        PARAR.write_text(f"{tid}: saldo {s0} -> {s1}", encoding="utf-8")
        log(f"{tid}: GASTOU CRÉDITOS {s0} -> {s1} - parei tudo")
        return False
    log(f"{tid}: gerando ({novo.get('status')}), saldo {s0} -> {s1}")
    rid, t1 = novo["resourceId"], time.time()
    while True:
        time.sleep(45)
        v = [r for r in videos(nid) if r["resourceId"] == rid]
        st = v[0]["status"] if v else "sumiu"
        if st in ("success", "failed", "canceled", "sumiu"):
            break
        if time.time() - t1 > 4 * 3600:
            log(f"{tid}: mais de 4 h gerando - sigo para o próximo")
            return True
    if st != "success":
        log(f"{tid}: terminou como {st} (erro {v[0].get('errorCode') if v else '?'}) em {(time.time() - t1) / 60:.0f} min")
        return True
    alvo = destino(tid)
    for k in range(5):
        cli("resource", "download", rid, "--project-id", PROJ, "--output", str(alvo))
        if alvo.exists() and alvo.stat().st_size > 10000:
            break
        time.sleep(15 + 15 * k)
    log(f"{tid}: pronto em {(time.time() - t1) / 60:.0f} min -> {alvo.name if alvo.exists() else 'FALHA AO BAIXAR'}")
    return True


def main():
    PARAR.unlink(missing_ok=True) if "--limpar-parar" in sys.argv else None
    rodada = 0
    while True:
        rodada += 1
        for tid in ids:
            if not gerar(tid):
                log("fim (parado)")
                return
            pausa(60, 150)  # intervalo de gente entre um take e outro
        if not REPETIR:
            break
        log(f"rodada {rodada} completa; --repetir: de novo")
    log("fim")


if __name__ == "__main__":
    main()
