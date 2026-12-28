"""Modo humano para as automações do Dreamina pelo site (gerar_web.py, movimentos_web.py).

Em vez do clique "teleportado" do Playwright (cursor salta e clica em 0 ms), o mouse percorre uma curva de Bézier com leve
tremor, acelera e desacelera (lei de Fitts), às vezes passa um pouco do alvo e corrige, para sobre o botão antes de clicar e
segura o botão por 60-140 ms. Seleção de texto é feita ARRASTANDO o mouse; digitação tem ritmo irregular; as esperas longas
têm pequenos movimentos de mão parada.

Os eventos vão pelo protocolo do Chrome (Input.dispatchMouseEvent): são eventos reais da página (isTrusted), mas NÃO mexem
o cursor do Windows, então o usuário pode usar o PC ao mesmo tempo.

Não substitui as regras da conta: 1 geração por vez, trava 20046 = parar e esperar horas (PARAR_GERACAO).
"""
import math, random, time

_pos = {}  # posição atual do "mouse" por página


def pausa(a=0.4, b=1.2):
    """Pausa de 'pensar' com distribuição puxada para o início (a maioria curta, algumas longas)."""
    time.sleep(a + (b - a) * random.random() ** 1.7)


def _onde(pg):
    if id(pg) not in _pos:
        v = pg.viewport_size or {"width": 1400, "height": 850}
        _pos[id(pg)] = (random.uniform(0.3, 0.7) * v["width"], random.uniform(0.3, 0.7) * v["height"])
    return _pos[id(pg)]


def _bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def mover(pg, x, y, largura_alvo=40):
    """Leva o mouse até (x, y) por uma curva natural."""
    x0, y0 = _onde(pg)
    d = math.hypot(x - x0, y - y0)
    if d < 2:
        return
    # pontos de controle deslocados para um lado da reta (a mão faz arco)
    nx, ny = -(y - y0) / d, (x - x0) / d
    arco = random.uniform(-0.25, 0.25) * d
    c1 = (x0 + (x - x0) * random.uniform(0.2, 0.4) + nx * arco, y0 + (y - y0) * random.uniform(0.2, 0.4) + ny * arco)
    c2 = (x0 + (x - x0) * random.uniform(0.6, 0.85) + nx * arco * 0.5, y0 + (y - y0) * random.uniform(0.6, 0.85) + ny * arco * 0.5)
    duracao = (0.18 + 0.11 * math.log2(1 + d / max(largura_alvo, 8))) * random.uniform(0.85, 1.25)  # Fitts
    passos = int(max(12, min(70, d / 9)))
    inicio = time.time()
    for i in range(1, passos + 1):
        t = i / passos
        t = t * t * (3 - 2 * t)  # acelera e desacelera
        px, py = _bezier((x0, y0), c1, c2, (x, y), t)
        if i < passos:
            px += random.gauss(0, 0.6)
            py += random.gauss(0, 0.6)
        pg.mouse.move(px, py)
        if i == 3 and time.time() - inicio > 0.6:  # aba lenta (Chrome segura a página escondida): termina direto no alvo
            pg.mouse.move(x, y)
            break
        time.sleep(duracao / passos * random.uniform(0.6, 1.4))
    _pos[id(pg)] = (x, y)


def _ponto(caixa):
    """Ponto de clique perto do centro (gaussiano), nunca na borda."""
    cx, cy = caixa["x"] + caixa["width"] / 2, caixa["y"] + caixa["height"] / 2
    x = cx + max(-caixa["width"] * 0.3, min(caixa["width"] * 0.3, random.gauss(0, caixa["width"] / 8)))
    y = cy + max(-caixa["height"] * 0.3, min(caixa["height"] * 0.3, random.gauss(0, caixa["height"] / 8)))
    return x, y


_VAZIO = """() => { const W = innerWidth, H = innerHeight;
  for (const [fx, fy] of [[0.06, 0.5], [0.06, 0.3], [0.06, 0.7], [0.94, 0.5], [0.5, 0.94], [0.3, 0.9], [0.94, 0.8]]) {
    const x = W * fx, y = H * fy, e = document.elementFromPoint(x, y);
    if (e && e.closest('.react-flow, .infinite-flow') && !e.closest('.react-flow__node') && !e.closest('button,[role=dialog],input,textarea'))
      return [x, y]; }
  return null; }"""


def _trazer_para_tela(pg, loc):
    """Alvo fora da tela dentro do canvas (o scroll_into_view não move o React Flow; Generate em y=1192 numa tela de 826,
    06/12): leva o mouse a um ponto vazio do canvas e gira a rodinha, como uma pessoa, até o alvo aparecer."""
    for _ in range(20):
        caixa = loc.bounding_box()
        W, Ht = pg.evaluate("[innerWidth, innerHeight]")
        if not caixa:
            return
        cy, cx = caixa["y"] + caixa["height"] / 2, caixa["x"] + caixa["width"] / 2
        dy = cy - Ht * random.uniform(0.5, 0.65) if (caixa["y"] < 8 or caixa["y"] + caixa["height"] > Ht - 8) else 0
        dx = cx - W * random.uniform(0.45, 0.6) if (caixa["x"] < 8 or caixa["x"] + caixa["width"] > W - 8) else 0
        if not dx and not dy:
            return
        ponto = pg.evaluate(_VAZIO)
        if not ponto:  # 06/12 (u03): painel/aviso cobrindo os pontos testados na hora; esperar e tentar de novo, não desistir
            time.sleep(random.uniform(0.8, 1.4))
            continue
        mover(pg, ponto[0] + random.uniform(-10, 10), ponto[1] + random.uniform(-10, 10), 200)
        for _ in range(random.randint(2, 4)):
            pg.mouse.wheel(max(-150, min(150, dx)) * random.uniform(0.8, 1.0), max(-150, min(150, dy)) * random.uniform(0.8, 1.0))
            time.sleep(random.uniform(0.08, 0.2))
        time.sleep(random.uniform(0.4, 0.8))


def clicar(pg, loc, timeout=30000):
    """Clique humano num locator do Playwright: rola até ele, leva o mouse em curva, pausa, aperta e solta."""
    # 22/12: o canvas novo (.infinite-flow) só conta como "visível" o nó que está na tela; rolar antes de exigir visível
    loc.wait_for(state="attached", timeout=timeout)
    if loc.bounding_box():
        _trazer_para_tela(pg, loc)
    loc.wait_for(state="visible", timeout=timeout)
    loc.scroll_into_view_if_needed(timeout=timeout)
    _trazer_para_tela(pg, loc)
    caixa = loc.bounding_box()
    if not caixa:
        raise RuntimeError("elemento sem caixa na tela")
    W, Ht = pg.evaluate("[innerWidth, innerHeight]")
    fora = lambda c: c["y"] + c["height"] / 2 > Ht or c["y"] + c["height"] / 2 < 0 or c["x"] + c["width"] / 2 > W
    if fora(caixa):  # 2ª chance (painel ainda montando)
        time.sleep(random.uniform(1.5, 2.5))
        _trazer_para_tela(pg, loc)
        caixa = loc.bounding_box() or caixa
    if fora(caixa):
        raise RuntimeError(f"alvo continua fora da tela {caixa} (tela {W}x{Ht}): não cliquei")
    x, y = _ponto(caixa)
    if random.random() < 0.18 and caixa["width"] > 20:  # passa um pouco do alvo e corrige
        x0, y0 = _onde(pg)
        ang = math.atan2(y - y0, x - x0)
        ext = random.uniform(4, 10)
        mover(pg, x + math.cos(ang) * ext, y + math.sin(ang) * ext, caixa["width"])
        time.sleep(random.uniform(0.05, 0.14))
    mover(pg, x, y, caixa["width"])
    time.sleep(random.uniform(0.08, 0.28))  # olha o botão antes de clicar
    pg.mouse.down()
    time.sleep(random.uniform(0.06, 0.14))
    pg.mouse.up()
    time.sleep(random.uniform(0.15, 0.4))


def tecla(pg, nome):
    time.sleep(random.uniform(0.15, 0.45))
    pg.keyboard.press(nome, delay=random.randint(50, 120))
    time.sleep(random.uniform(0.1, 0.3))


def digitar(pg, texto):
    """Digitação com ritmo irregular (mais lenta depois de espaço e pontuação, às vezes uma pausa maior)."""
    for ch in texto:
        pg.keyboard.type(ch)
        base = random.uniform(0.045, 0.16)
        if ch in " ,.;:":
            base += random.uniform(0.05, 0.2)
        if random.random() < 0.03:
            base += random.uniform(0.3, 0.9)
        time.sleep(base)


_RECT = """(alvo) => {
  const ed = document.querySelector('.ProseMirror[contenteditable="true"]');
  if (!ed) return null;
  const w = document.createTreeWalker(ed, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const i = n.data.indexOf(alvo); if (i >= 0) {
      const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + alvo.length);
      n.parentElement.scrollIntoView({block: 'center'});
      const rs = [...r.getClientRects()].filter(q => q.width > 0);
      if (!rs.length) return null;
      const a = rs[0], b = rs[rs.length - 1];
      const r0 = {x1: a.left + 1, y1: a.top + a.height / 2, x2: b.right - 1, y2: b.top + b.height / 2};
      // 06/12: o editor do nó pode passar da tela e ficar atrás de outra camada do canvas; clicar ali fecha o painel.
      // Só arrasta se as duas pontas estão visíveis E são do próprio editor.
      const dentro = (x, y) => { const e = document.elementFromPoint(x, y); return !!(e && ed.contains(e)); };
      r0.livre = dentro(r0.x1 + 1, r0.y1) && dentro(r0.x2 - 1, r0.y2);
      return r0; } }
  return null; }"""


def selecionar_texto(pg, alvo, plano_b=None):
    """Seleciona `alvo` no editor do prompt ARRASTANDO o mouse do começo ao fim. Confere a seleção; se o arrasto não pegar
    exatamente o texto (quebra de linha, chip no meio), usa `plano_b` (função JS de seleção por Range) e devolve o resultado."""
    r = pg.evaluate(_RECT, alvo)
    if r and r.get("livre"):
        time.sleep(random.uniform(0.3, 0.7))  # rolou: lê o texto antes de selecionar
        mover(pg, r["x1"] - random.uniform(1, 3), r["y1"], 10)
        time.sleep(random.uniform(0.08, 0.2))
        pg.mouse.down()
        time.sleep(random.uniform(0.05, 0.12))
        passos = random.randint(8, 16)
        x0, y0 = r["x1"], r["y1"]
        for i in range(1, passos + 1):
            t = i / passos
            pg.mouse.move(x0 + (r["x2"] + 1 - x0) * t, y0 + (r["y2"] - y0) * t + random.gauss(0, 0.4))
            time.sleep(random.uniform(0.012, 0.04))
        _pos[id(pg)] = (r["x2"], r["y2"])
        time.sleep(random.uniform(0.05, 0.15))
        pg.mouse.up()
        time.sleep(random.uniform(0.2, 0.4))
        if pg.evaluate("() => getSelection().toString()") == alvo:
            return True
    return bool(plano_b and pg.evaluate(plano_b, alvo))


def ocioso(pg, segundos):
    """Espera `segundos` como alguém olhando a tela: pequenos movimentos de mão de vez em quando."""
    fim = time.time() + segundos
    v = pg.viewport_size or {"width": 1400, "height": 850}
    while time.time() < fim:
        resta = fim - time.time()
        time.sleep(min(resta, random.uniform(1.5, 5.0)))
        if time.time() >= fim:
            break
        if random.random() < 0.45:
            x, y = _onde(pg)
            nx = min(max(x + random.gauss(0, 60), 20), v["width"] - 20)
            ny = min(max(y + random.gauss(0, 40), 20), v["height"] - 20)
            try:
                mover(pg, nx, ny, 200)
            except Exception:
                pass


_FPS = "()=>new Promise(r=>{let n=0;const t=performance.now();(function f(){n++;performance.now()-t<1500?requestAnimationFrame(f):r(n/1.5)})()})"


def aba_propria(nav, url, chave):
    """Página do canvas (`chave` no endereço) rodando liso. Uma aba atrás de outra na mesma janela fica a ~2 quadros/s e cada
    evento de mouse espera um quadro (55 s para um clique humano, 06/12). Se estiver lenta, abre o canvas numa JANELA
    PRÓPRIA (fica a 60 quadros/s) e fecha a aba lenta. Janela minimizada ou toda coberta também fica lenta: só avisa."""
    pgs = [x for c in nav.contexts for x in c.pages if chave in x.url]
    for pg in list(pgs):  # 22/12: o site trocou .react-flow por .infinite-flow (nós seguem .react-flow__node). 06/12 (u01b): aba com o canvas caído ("Canvas closed unexpectedly", sem .react-flow): fechar, nunca usar
        try:
            if not pg.evaluate("!!document.querySelector('.react-flow, .infinite-flow')") or "closed unexpectedly" in pg.inner_text("body"):
                pg.close()
                pgs.remove(pg)
        except Exception:
            pass
    for pg in pgs:
        try:
            pg.bring_to_front()  # 06/12: a aba do canvas atrás da do ia10 ficava a 2 quadros/s; na frente da janela vai a 60
            time.sleep(1)
            if pg.evaluate(_FPS) >= 10:  # amostra de 1,5 s oscila (18 numa janela boa): só aba de trás real (~2) conta como lenta
                return pg
        except Exception:
            pass
    bs = nav.new_browser_cdp_session()
    bs.send("Target.createTarget", {"url": url, "newWindow": True})
    novo = None
    for _ in range(30):
        time.sleep(1)
        novo = next((x for c in nav.contexts for x in c.pages if chave in x.url and x not in pgs), None)
        if novo:
            break
    if not novo:  # o Playwright às vezes não enxerga a janela nova nesta conexão: segue na aba que existe
        print("aviso: não peguei a janela nova; seguindo na aba existente (lenta)", flush=True)
        return pgs[0] if pgs else nav.contexts[0].new_page()
    time.sleep(8)
    for pg in pgs:
        try:
            pg.close()
        except Exception:
            pass
    try:
        fps = novo.evaluate(_FPS)
        if fps < 20:
            print(f"aviso: canvas a {fps:.0f} quadros/s (janela minimizada ou coberta?): o mouse humano fica mais curto", flush=True)
    except Exception:
        pass
    return novo
