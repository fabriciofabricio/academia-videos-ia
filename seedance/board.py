"""Organização PADRÃO do board (canvas) do Dreamina, igual à do ia12 (regra do usuário, 14/12/2026). Vale para todo projeto.

    ESQUERDA  fichas (elementos) dos personagens importantes da história: 2 colunas (x = 0 e 528), uma ficha a cada
              480 px para baixo, na ordem do plano (todas as roupas de um personagem juntas).
    MEIO      takes ATIVOS (a versão que está no plano): cada CENA numa linha horizontal (x = 1120, 1600, ... de 480 em
              480; linhas de 720 em 720 a partir de y = 0), na ordem do filme. Cena com mais de 14 takes continua na
              linha de baixo.
    DIREITA   fichas dos FIGURANTES (código com _FIG_, imagem F_FIG_* ou "figurante": true no elemento): 4 colunas a
              partir de x = 7856, de 480 em 480 para baixo.
    EMBAIXO   arquivo: todo take regerado (versão antiga), na primeira vaga livre a partir de y = 3800 (ou abaixo da
              última linha de cena), colunas de 480 a partir de x = 1120. NUNCA se apaga nó de take.

A cena de um take: campo "cena" da sequência no plano; sem ele, a 1ª letra do id (h = hook, t = história, v = virada,
c/r = CTA). Nó de vídeo do canvas que não é versão ativa do plano vai para o arquivo. Nó gerando (running) não é movido.

    python seedance/dreamina.py organizar <plano.json> [--ver]     # --ver só mostra o que mudaria
"""
from __future__ import annotations

from pathlib import Path

EL_X = (0, 528)               # fichas principais
EL_PASSO_Y = 480
TAKE_X0, TAKE_PASSO_X, TAKE_COLS = 1120, 480, 14
TAKE_Y0, TAKE_PASSO_Y = 0, 720
FIG_X0, FIG_PASSO_X, FIG_COLS = 7856, 528, 4
ARQ_Y0_MIN, ARQ_PASSO_Y = 3800, 760
PREFIXO_CENA = {"h": "HOOK", "t": "HISTORIA", "v": "VIRADA", "c": "CTA", "r": "CTA"}


def figurante(cod: str, el: dict) -> bool:
    return bool(el.get("figurante")) or "_FIG_" in cod.upper() or Path(el.get("imagem", "")).name.upper().startswith("F_FIG_")


def cena(seq: dict) -> str:
    return seq.get("cena") or PREFIXO_CENA.get(seq["id"][:1].lower(), seq["id"][:1].upper())


def grade_takes(plano: dict):
    """{seq_id: (x, y)} das versões ativas, e o y onde começa o arquivo."""
    linhas, ordem = {}, []
    for s in plano["sequencias"]:
        c = cena(s)
        if c not in linhas:
            linhas[c] = []
            ordem.append(c)
        linhas[c].append(s["id"])
    pos, fila = {}, 0
    for c in ordem:
        ids = linhas[c]
        for k, sid in enumerate(ids):
            pos[sid] = (TAKE_X0 + (k % TAKE_COLS) * TAKE_PASSO_X, TAKE_Y0 + (fila + k // TAKE_COLS) * TAKE_PASSO_Y)
        fila += (len(ids) - 1) // TAKE_COLS + 1
    arq_y0 = max(ARQ_Y0_MIN, TAKE_Y0 + fila * TAKE_PASSO_Y + 200)
    return pos, arq_y0


def grade_elementos(plano: dict):
    pos, i_p, i_f = {}, 0, 0
    for cod, el in plano["elementos"].items():
        if figurante(cod, el):
            pos[cod] = (FIG_X0 + (i_f % FIG_COLS) * FIG_PASSO_X, (i_f // FIG_COLS) * EL_PASSO_Y)
            i_f += 1
        else:
            pos[cod] = (EL_X[i_p % len(EL_X)], (i_p // len(EL_X)) * EL_PASSO_Y)
            i_p += 1
    return pos


def vaga_arquivo(ocupados, arq_y0):
    for r in range(200):
        for c in range(TAKE_COLS):
            x, y = TAKE_X0 + c * TAKE_PASSO_X, arq_y0 + r * ARQ_PASSO_Y
            if not any(abs(x - ox) < 200 and abs(y - oy) < 400 for ox, oy in ocupados):
                return x, y
    raise SystemExit("sem vaga na área de arquivo")


def nos_do_canvas(D, proj: str) -> dict:
    itens, off = [], 0
    while True:
        d = D.cli("node", "find", "--project-id", proj, "--type", "video", "--type", "element",
                  "--limit", "50", "--offset", str(off))["data"]
        itens += d["items"]
        off += len(d["items"])
        if not d.get("hasMore") or not d["items"]:
            break
    ids, out = [x["nodeId"] for x in itens], {}
    for k in range(0, len(ids), 20):
        args = ["node", "show", "--project-id", proj]
        for i in ids[k:k + 20]:
            args += ["--node-id", i]
        for n in D.cli(*args)["data"]["nodes"]:
            out[n["node"]["nodeId"]] = n["node"]
    return out


def mover(D, proj: str, no: dict, x: float, y: float):
    D.cli("node", "edit", no["type"], "--project-id", proj, "--node-id", no["nodeId"], "--x", str(x), "--y", str(y),
          "--yes", "--non-interactive")


def organizar(D, plano_path: Path, ver: bool = False) -> int:
    plano = D.carregar(plano_path)
    est = D.Estado(plano_path)
    proj = plano["projeto"]
    nos = nos_do_canvas(D, proj)
    alvo = {}  # nodeId -> (x, y)
    pos_el = grade_elementos(plano)
    for cod, nid in est.d["elementos"].items():
        if cod in pos_el and nid in nos:
            alvo[nid] = pos_el[cod]
    pos_t, arq_y0 = grade_takes(plano)
    ativos = {}
    for chave, no in est.d["nos"].items():
        sid = chave.split("@")[0]
        if sid in pos_t and no["nodeId"] in nos:
            ativos[no["nodeId"]] = sid
            alvo[no["nodeId"]] = pos_t[sid]
    # tudo o mais que é vídeo = versão antiga -> arquivo (fica onde está se já estiver lá)
    ocupados = list(alvo.values())
    antigos = []
    for nid, n in nos.items():
        if n["type"] != "video" or nid in alvo:
            continue
        L = n.get("layout") or {}
        na_grade = (abs((L.get("x", 0.5) - TAKE_X0) / TAKE_PASSO_X % 1) < 0.01
                    and abs((L.get("y", 0.5) - arq_y0) / ARQ_PASSO_Y % 1) < 0.01)
        if L.get("y", -1e9) >= arq_y0 - 1 and L.get("x", 0) >= TAKE_X0 - 1 and na_grade:
            ocupados.append((L["x"], L["y"]))
        else:
            antigos.append(nid)
    for nid in sorted(antigos, key=lambda i: (nos[i].get("title") or "")):
        alvo[nid] = vaga_arquivo(ocupados, arq_y0)
        ocupados.append(alvo[nid])
    movidos = 0
    for nid, (x, y) in alvo.items():
        n = nos[nid]
        L = n.get("layout") or {}
        if abs(L.get("x", 1e9) - x) < 1 and abs(L.get("y", 1e9) - y) < 1:
            continue
        if n.get("status") == "running":
            print(f"  {n.get('title', nid)[:40]}: gerando agora, não movo")
            continue
        quem = ativos.get(nid) or n.get("title", nid)[:40]
        print(f"  {quem}: ({L.get('x', 0):.0f}, {L.get('y', 0):.0f}) -> ({x}, {y})")
        if not ver:
            mover(D, proj, n, x, y)
        movidos += 1
    print(f"board {'(só vendo) ' if ver else ''}organizado: {movidos} nós {'a mover' if ver else 'movidos'}; "
          f"arquivo a partir de y={arq_y0}")
    return movidos
