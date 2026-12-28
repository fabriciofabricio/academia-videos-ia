"""Troca os marcadores [[MOV:Nome]] do prompt de um nó de vídeo pelo Camera motion oficial do Dreamina (seletor do site),
no ponto exato do texto (um movimento por plano; até 5 por geração). Não gera nada.
    python seedance/movimentos_web.py <plano.json> t01,t01p [--porta 9333] [--paleta "ia11 Frescor da Mata"]
--paleta: aplica também a Palette salva na conta (criada antes no site: Palette > Create palette > From image).
Nome = rótulo do seletor (Handheld, Rack Focus, Dolly Zoom...). Confere no fim recarregando o site (o CLI não mostra o prompt): os chips
dos movimentos têm de estar lá e nenhum [[MOV: sobrando. Regras: receitas/seedance-estilo-camera.md
"""
import json, os, random, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import humano as H  # 06/12: modo humano (mouse em curva, seleção arrastando, pausas)

EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
plano_p = Path(sys.argv[1]).resolve()
ids = sys.argv[2].split(",")
PORTA = sys.argv[sys.argv.index("--porta") + 1] if "--porta" in sys.argv else "9333"
PALETA = sys.argv[sys.argv.index("--paleta") + 1] if "--paleta" in sys.argv else None
plano = json.loads(plano_p.read_text(encoding="utf-8"))
est = json.loads((plano_p.parent / "estado.json").read_text(encoding="utf-8"))

SELECIONA = """(alvo) => {
  const ed = document.querySelector('.ProseMirror[contenteditable="true"]');
  const w = document.createTreeWalker(ed, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const i = n.data.indexOf(alvo); if (i >= 0) {
      ed.focus(); const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + alvo.length);
      const s = getSelection(); s.removeAllRanges(); s.addRange(r); return true; } }
  return false; }"""


with sync_playwright() as p:
    nav = p.chromium.connect_over_cdp(f"http://127.0.0.1:{PORTA}")
    ctx = nav.contexts[0]
    url = f"https://dreamina.capcut.com/ai-tool/ai-canvas/{plano['projeto']}"
    pg = H.aba_propria(nav, url, plano["projeto"])  # 06/12: janela própria se a aba estiver lenta
    for sid in ids:
        # "t01p@seedance_2.5_draft" = exato; só "t01p" = o nó do modelo_padrao do plano
        chave = sid if "@" in sid else f"{sid}@{plano['modelo_padrao']}"
        no = est["nos"][chave]["nodeId"]
        pg.goto(url)
        H.ocioso(pg, random.uniform(8, 11))
        H.clicar(pg, pg.locator(f'[data-testid="rf__node-{no}"], [data-id="{no}"]').first)
        H.ocioso(pg, random.uniform(3, 5))
        ed = pg.locator('.ProseMirror[contenteditable="true"]')
        marcas = re.findall(r"\[\[MOV:([^\]]+)\]\]", ed.inner_text())
        print(sid, "marcadores:", marcas, flush=True)
        for nome in marcas:
            alvo = f"[[MOV:{nome}]]"
            if not H.selecionar_texto(pg, alvo, SELECIONA):  # arrasta o mouse; se não pegar exato, seleção por Range
                raise SystemExit(f"{sid}: não achei {alvo} no editor")
            H.pausa(0.3, 0.8)
            H.clicar(pg, pg.get_by_role("button", name="Camera motion"))
            H.pausa(1.2, 2.2)
            H.clicar(pg, pg.get_by_role("button", name=nome, exact=True).last)
            H.pausa(0.5, 1.2)
            H.clicar(pg, pg.get_by_role("button", name="Confirm").last)
            H.pausa(1.5, 2.5)
            if alvo in ed.inner_text():  # o chip entrou ao lado do texto selecionado: apaga o marcador
                H.selecionar_texto(pg, alvo, SELECIONA)
                H.tecla(pg, "Delete")
                H.pausa(0.6, 1.0)
            print(f"  {nome}: ok", flush=True)
        H.tecla(pg, "Escape")  # tira o foco do editor: o rascunho é salvo (clicar no canto caía na barra do topo)
        pg.wait_for_timeout(3000)
        if PALETA and not pg.get_by_role("button", name=PALETA, exact=True).count():
            H.clicar(pg, pg.get_by_role("button", name="Palette", exact=True).first)
            H.pausa(2.0, 3.0)
            dlg = pg.locator("[role=dialog]").last
            H.clicar(pg, dlg.get_by_role("button", name=PALETA, exact=True))
            H.pausa(0.6, 1.2)
            H.clicar(pg, dlg.get_by_role("button", name="Confirm"))
            H.pausa(2.0, 3.0)
            H.tecla(pg, "Escape")
        pg.wait_for_timeout(3000)
        # o CLI não mostra o prompt: confere recarregando o site (os chips de movimento sobrevivem ao reload = salvo)
        pg.reload()
        H.ocioso(pg, random.uniform(8, 11))
        H.clicar(pg, pg.locator(f'[data-testid="rf__node-{no}"], [data-id="{no}"]').first)
        H.ocioso(pg, random.uniform(3, 5))
        chips = pg.locator('[data-testid^="composer-chip-generation-extension"]').evaluate_all("e=>e.map(x=>x.innerText.trim())")
        def igual(chip, nome):  # o site encurta rótulos longos no chip: "Rapid…ly In"
            a, _, b = chip.partition("…")
            return chip == nome or (_ and nome.startswith(a) and nome.endswith(b))
        achados = [n for c in chips for n in marcas if igual(c, n)]
        sobra = "[[MOV:" in pg.locator('.ProseMirror[contenteditable="true"]').inner_text()
        pal_ok = not PALETA or pg.get_by_role("button", name=PALETA, exact=True).count() > 0
        ok = achados == marcas and not sobra and pal_ok
        print(f"{sid}: {'OK' if ok else 'ERRO'} - movimentos salvos {achados} (esperado {marcas})"
              f"{' - SOBROU MARCADOR' if sobra else ''}" + (f" | paleta {PALETA}: {'ok' if pal_ok else 'FALTANDO'}" if PALETA else ""),
              flush=True)
