"""Ponte Python -> Dreamina CLI (dreamina-canvas) para os vídeos Seedance.

Uso típico (ver seedance/LEIA-ME.md):
    python seedance/dreamina.py preparar  cr01/seedance/sequencias.json            # sobe, cria elementos e salva nós (grátis)
    python seedance/dreamina.py orcar     cr01/seedance/sequencias.json [--ids S4]  # cotação (grátis)
    python seedance/dreamina.py gerar     cr01/seedance/sequencias.json --ids S4 --teto 2100   # GASTA (só com ok do usuário)
    python seedance/dreamina.py baixar    cr01/seedance/sequencias.json --ids S4
    python seedance/dreamina.py organizar cr01/seedance/sequencias.json [--ver]  # board no padrão (ver board.py)
    python seedance/dreamina.py saldo

Board: todo preparar termina organizando o canvas no padrão (seedance/board.py): fichas principais à esquerda,
cada cena numa linha horizontal, figurantes à direita, takes regerados guardados embaixo (nunca apagados).

Conta: chave "perfil" no json do plano (ex. "principal") ou variável DREAMINA_PROFILE; sem nada = perfil default.
Estado (IDs de upload, elementos, nós, submits) fica em <pasta do json>/estado.json.
Todo gasto vai para seedance/gastos.csv (saldo antes/depois medido em `auth account`).
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do repositório
from kit.config import env_para_ambiente  # noqa: E402
env_para_ambiente("DREAMINA_")  # DREAMINA_PROFILE e DREAMINA_WEB_PORTA do .env

EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
RAIZ = Path(__file__).resolve().parent
GASTOS = RAIZ / "gastos.csv"


# ---------------------------------------------------------------- CLI
def cli(*args: str, ok_codes=(0,)) -> dict:
    perfil = os.environ.get("DREAMINA_PROFILE")  # perfil cadastrado na CLI (ex.: "principal")
    extra = ["--profile", perfil] if perfil else []
    p = subprocess.run([EXE, "--format", "json", *extra, *args], capture_output=True, text=True, encoding="utf-8")
    out = (p.stdout or "").strip() or (p.stderr or "").strip()
    try:
        d = json.loads(out)
    except Exception:
        raise SystemExit(f"[dreamina] saída não-JSON (exit {p.returncode}): {out[:800]}")
    d["_exit"] = p.returncode
    if p.returncode not in ok_codes:
        raise SystemExit(f"[dreamina] {' '.join(args[:3])} falhou (exit {p.returncode}): {json.dumps(d, ensure_ascii=False)[:1500]}")
    return d


def saldo() -> int:
    d = cli("auth", "account")
    return int(d["data"]["credits"]["available"])


# ---------------------------------------------------------------- estado
class Estado:
    def __init__(self, plano_path: Path):
        self.path = plano_path.parent / "estado.json"
        self.d = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        self.d.setdefault("uploads", {})
        self.d.setdefault("elementos", {})
        self.d.setdefault("nos", {})

    def salvar(self):
        self.path.write_text(json.dumps(self.d, ensure_ascii=False, indent=1), encoding="utf-8")


def sha(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:16]


def upload(est: Estado, proj: str, path: Path, nome: str) -> str:
    chave = f"{path.name}:{sha(path)}"
    conta = os.environ.get("DREAMINA_PROFILE") or ""
    if conta not in ("", "default", "principal"):  # outra conta (canvas copiado): uploads dela, sem reaproveitar IDs de outra conta
        chave = f"{conta}|{chave}"
    if chave in est.d["uploads"]:
        return est.d["uploads"][chave]
    tipo = {"jpg": "image", "jpeg": "image", "png": "image", "webp": "image",
            "mp3": "audio", "wav": "audio", "m4a": "audio", "mp4": "video", "mov": "video"}[path.suffix.lower()[1:]]
    rid = str(uuid.uuid4())
    d = cli("resource", "upload", "--project-id", proj, "--file", str(path), "--type", tipo,
            "--name", nome, "--import-kind", "local_upload", "--resource-id", rid)
    rid = d["data"]["resourceId"]
    est.d["uploads"][chave] = rid
    est.salvar()
    print(f"  upload {path.name} -> {rid}")
    return rid


def duracao(path: Path) -> float:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(p.stdout.strip() or 0)


def midia(plano_path: Path, spec, tipo: str) -> Path:
    """spec = "caminho" ou {"arquivo": ..., "de": s, "ate": s}. Com de/ate, recorta (vídeo reencodado, áudio wav) em
    <pasta do plano>/refs/ e devolve o recorte. Limites do Seedance 2.5: cada mídia de 1,8 a 30,2 s."""
    if isinstance(spec, str):
        return resolver(plano_path, spec)
    src = resolver(plano_path, spec["arquivo"])
    de, ate = float(spec.get("de", 0)), spec.get("ate")
    if not ate and not de:
        return src
    ate = float(ate) if ate else duracao(src)
    ext = ".mp4" if tipo == "video" else ".wav"
    out = plano_path.parent / "refs" / f"{src.stem}_{de:.1f}-{ate:.1f}{ext}"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:  # take refeito: recorte novo (04/12)
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{de}", "-to", f"{ate}", "-i", str(src)]
        cmd += (["-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
                if tipo == "video" else ["-ar", "48000"])
        subprocess.run(cmd + [str(out)], check=True)
    return out


# ---------------------------------------------------------------- plano
def carregar(plano_path: Path) -> dict:
    return json.loads(plano_path.read_text(encoding="utf-8"))


def resolver(plano_path: Path, rel: str) -> Path:
    p = (plano_path.parent / rel).resolve()
    if not p.exists():
        p = (RAIZ.parent / rel).resolve()
    if not p.exists():
        raise SystemExit(f"arquivo não encontrado: {rel}")
    return p


def montar_prompt(plano: dict, seq: dict, refs: dict) -> str:
    """Troca {EL:VE}, {IMG:N13}, {VID:CAM1}, {AUD:TRILHA} e {AUD} (falas) pelos placeholders do Dreamina."""
    txt = "\n".join(seq["prompt"]) if isinstance(seq["prompt"], list) else seq["prompt"]
    # "estilo" na sequência troca o estilo_global (ex.: flashback interno, à noite); "{GLOBAL}" dentro dele reaproveita o global
    estilo = seq.get("estilo", plano.get("estilo_global", "")).replace("{GLOBAL}", plano.get("estilo_global", ""))
    txt = (estilo + "\n" + txt) if estilo else txt
    for k, v in refs.items():
        txt = txt.replace("{" + k + "}", v)
    if "{" in txt.replace("{{", "").replace("}}", ""):
        import re
        sobra = re.findall(r"\{(EL|IMG|VID|AUD)[^}]*\}", txt)
        if sobra:
            raise SystemExit(f"{seq['id']}: placeholders sem referência: {sobra}")
    return txt


def montar_audio(plano_path: Path, plano: dict, seq: dict) -> str:
    """Cola as falas da sequência no tempo certo (seq['falas'] = [[ID, segundo], ...]) sobre silêncio da duração da
    sequência. Arquivos em <falas_dir>/<ID>.wav. Grava <pasta do plano>/audio/<seq>.wav e devolve o caminho relativo."""
    pasta = (plano_path.parent / plano.get("falas_dir", "audio/falas")).resolve()
    saida = plano_path.parent / "audio" / f"{seq['id']}.wav"
    saida.parent.mkdir(parents=True, exist_ok=True)
    args, filt = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", str(seq["duracao"]), "-i", "anullsrc=r=48000:cl=mono"], []
    for i, (fid, t) in enumerate(seq["falas"], 1):
        args += ["-i", str(pasta / f"{fid}.wav")]
        ms = int(round(float(t) * 1000))
        filt.append(f"[{i}]adelay={ms}|{ms}[d{i}]")
    mix = "[0]" + "".join(f"[d{i}]" for i in range(1, len(seq["falas"]) + 1))
    filt.append(f"{mix}amix=inputs={len(seq['falas']) + 1}:duration=first:normalize=0[o]")
    subprocess.run(args + ["-filter_complex", ";".join(filt), "-map", "[o]", "-ar", "48000", "-ac", "1", str(saida)], check=True)
    return os.path.relpath(saida, plano_path.parent)


def preparar(plano_path: Path, ids=None, modelo=None):
    plano = carregar(plano_path)
    est = Estado(plano_path)
    proj = plano["projeto"]
    # elementos (personagens)
    for cod, el in plano["elementos"].items():
        if cod in est.d["elementos"]:
            continue
        main = upload(est, proj, resolver(plano_path, el["imagem"]), f"Ficha {el['nome']}")
        aux = [upload(est, proj, resolver(plano_path, a), f"Ficha {el['nome']} aux") for a in el.get("auxiliares", [])]
        args = ["node", "create", "element", "--project-id", proj, "--title", el["nome"],
                "--description", el["descricao"], "--main", main]
        for a in aux:
            args += ["--auxiliary", a]
        d = cli(*args)
        est.d["elementos"][cod] = d["data"]["node"]["nodeId"]
        est.salvar()
        print(f"  elemento {cod} -> {est.d['elementos'][cod]}")
    # sequências
    for seq in plano["sequencias"]:
        if ids and seq["id"] not in ids:
            continue
        m = modelo or seq.get("modelo") or plano["modelo_padrao"]
        res = plano["resolucoes"][m]
        refs, ordem = {}, []
        for cod in seq.get("elementos", []):
            nid = est.d["elementos"][cod]
            refs["EL:" + cod] = "{{node:" + nid + "}}"
            ordem.append("node:" + nid)
        for img in seq.get("imagens", []):
            rid = upload(est, proj, resolver(plano_path, plano["imagens"][img]), img)
            refs["IMG:" + img] = "{{res:" + rid + "}}"
            ordem.append("res:" + rid)
        dur_v = dur_a = 0.0
        for vid in seq.get("videos", []):
            # "TAKE:B1" = take já gerado de outro bloco (nó do canvas, sem upload); senão, plano["videos"][id]
            if vid.startswith("TAKE:"):
                alvo = next((v for k, v in est.d["nos"].items() if k.split("@")[0] == vid[5:]), None)
                if not alvo:
                    raise SystemExit(f"{seq['id']}: {vid} ainda não tem nó gerado")
                refs["VID:" + vid] = "{{node:" + alvo["nodeId"] + "}}"
                ordem.append("node:" + alvo["nodeId"])
                dur_v += float(alvo.get("duracao", 0))
                continue
            arq = midia(plano_path, plano["videos"][vid], "video")
            dur_v += duracao(arq)
            rid = upload(est, proj, arq, f"ref video {vid}")
            refs["VID:" + vid] = "{{res:" + rid + "}}"
            ordem.append("res:" + rid)
        for aud in seq.get("audios", []):
            arq = midia(plano_path, plano["audios"][aud], "audio")
            dur_a += duracao(arq)
            rid = upload(est, proj, arq, f"ref audio {aud}")
            refs["AUD:" + aud] = "{{res:" + rid + "}}"
            ordem.append("res:" + rid)
        if seq.get("falas") and not seq.get("audio"):
            seq["audio"] = montar_audio(plano_path, plano, seq)
        if seq.get("audio"):
            rid = upload(est, proj, resolver(plano_path, seq["audio"]), f"{seq['id']} falas")
            refs["AUD"] = "{{res:" + rid + "}}"
            ordem.append("res:" + rid)
        if seq.get("audio"):
            dur_a += duracao(resolver(plano_path, seq["audio"]))
        n_img = len(seq.get("elementos", [])) + len(seq.get("imagens", []))
        n_vid, n_aud = len(seq.get("videos", [])), len(seq.get("audios", [])) + (1 if seq.get("audio") else 0)
        erros = []
        if n_img > 30: erros.append(f"{n_img} imagens/elementos (máx. 30)")
        if n_vid > 10: erros.append(f"{n_vid} vídeos (máx. 10)")
        if n_aud > 10: erros.append(f"{n_aud} áudios (máx. 10)")
        if n_img + n_vid + n_aud > 50: erros.append("mais de 50 referências")
        if dur_v > 30.2: erros.append(f"vídeos somam {dur_v:.1f} s (máx. 30,2)")
        if dur_a > 30.2: erros.append(f"áudios somam {dur_a:.1f} s (máx. 30,2)")
        if erros:
            raise SystemExit(f"{seq['id']}: fora dos limites do Seedance 2.5: " + "; ".join(erros))
        prompt = montar_prompt(plano, seq, refs)
        chave = f"{seq['id']}@{m}"
        no = est.d["nos"].get(chave, {})
        args = ["node", "create" if not no else "edit", "video", "--project-id", proj,
                "--mode", "m2v", "--model", m, "--ratio", plano.get("proporcao", "9:16"),
                "--resolution", res, "--duration", str(seq["duracao"]), "--prompt", prompt]
        if not no:
            args += ["--title", f"{seq['id']} {seq.get('titulo', '')} [{m}]"]
        else:
            args += ["--node-id", no["nodeId"]]
        for r in ordem:
            args += ["--ref", r]
        d = cli(*args)
        nid = d["data"]["node"]["nodeId"]
        est.d["nos"][chave] = {**no, "nodeId": nid, "modelo": m, "duracao": seq["duracao"], "resolucao": res}
        est.salvar()
        print(f"  {chave}: nó {nid} salvo ({seq['duracao']} s, {res})")
    if not os.environ.get("DREAMINA_SEM_ORGANIZAR"):
        import board
        board.organizar(sys.modules[__name__], plano_path)


def chaves(est: Estado, ids, modelo):
    out = []
    for k, v in est.d["nos"].items():
        sid, m = k.split("@")
        if (not ids or sid in ids) and (not modelo or m == modelo):
            out.append((k, v))
    return out


def orcar(plano_path: Path, ids=None, modelo=None):
    plano = carregar(plano_path)
    est = Estado(plano_path)
    sel = chaves(est, ids, modelo)
    args = ["node", "quote", "--project-id", plano["projeto"]]
    for _, v in sel:
        args += ["--node-id", v["nodeId"]]
    d = cli(*args)
    por_no = {i["nodeId"]: i.get("maxCredits") for i in d["data"]["items"]}
    total = 0
    for k, v in sel:
        c = por_no.get(v["nodeId"])
        v["orcamento"] = c
        total += c or 0
        print(f"  {k:28s} {v['duracao']:>3} s  {v['resolucao']:>5}  {c} créditos")
    est.salvar()
    print(f"  TOTAL: {total} créditos (saldo {saldo()})")
    return total


def registrar(linha: dict):
    novo = not GASTOS.exists()
    with GASTOS.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["data", "projeto", "item", "plataforma", "modelo", "modo", "resolucao",
                                          "duracao_s", "orcado", "saldo_antes", "saldo_depois", "gasto_medido",
                                          "status", "obs"])
        if novo:
            w.writeheader()
        w.writerow(linha)


def gerar(plano_path: Path, ids, modelo, teto: int):
    plano = carregar(plano_path)
    est = Estado(plano_path)
    sel = [(k, v) for k, v in chaves(est, ids, modelo) if not v.get("submitId")]
    if not sel:
        print("nada a gerar (já submetido ou não salvo)")
        return
    proj = plano["projeto"]
    antes = saldo()
    for k, v in sel:  # submit IDs congelados ANTES do envio
        v["submitId"] = str(uuid.uuid4())
    est.salvar()
    args = ["node", "confirm", "--project-id", proj, "--credit-ceiling", str(teto)]
    for _, v in sel:
        args += ["--node-id", v["nodeId"]]
    tok = cli(*args)["data"]
    token = tok.get("creditConfirmationToken") or tok.get("token")
    args = ["node", "run", "--project-id", proj, "--credit-token", token]
    for _, v in sel:
        args += ["--node-id", v["nodeId"]]
    for _, v in sel:
        args += ["--submit-id", v["submitId"]]
    d = cli(*args, ok_codes=(0, 20))
    print(json.dumps(d.get("data", d), ensure_ascii=False)[:1200])
    for k, v in sel:
        v["enviado_em"] = dt.datetime.now().isoformat(timespec="seconds")
    est.salvar()
    esperar(plano_path, ids, modelo, antes)


def esperar(plano_path: Path, ids, modelo, antes=None):
    plano = carregar(plano_path)
    est = Estado(plano_path)
    proj = plano["projeto"]
    sel = [(k, v) for k, v in chaves(est, ids, modelo) if v.get("submitId") and not v.get("resourceId")]
    for k, v in sel:
        print(f"  aguardando {k} ...")
        d = cli("operation", "wait", v["submitId"], "--project-id", proj, "--timeout", "40m", "--interval", "15s",
                ok_codes=(0, 1, 20))
        data = d.get("data") or {}
        recs = data.get("resources") or []
        okr = [r for r in recs if str(r.get("state", "")).lower() in ("succeeded", "success", "completed")]
        v["estado"] = data.get("state") or d.get("error", {}).get("message")
        if okr:
            v["resourceId"] = okr[0].get("resourceId") or okr[0].get("id")
        est.salvar()
        print(f"  {k}: {v['estado']} {v.get('resourceId', '')}")
    depois = saldo()
    gasto_total = (antes - depois) if antes is not None else ""
    for i, (k, v) in enumerate(sel):
        sid, m = k.split("@")
        registrar({"data": dt.datetime.now().isoformat(timespec="seconds"), "projeto": plano.get("nome", ""),
                   "item": sid, "plataforma": "Dreamina", "modelo": m, "modo": "m2v", "resolucao": v["resolucao"],
                   "duracao_s": v["duracao"], "orcado": v.get("orcamento", ""),
                   "saldo_antes": antes if i == 0 else "", "saldo_depois": depois if i == len(sel) - 1 else "",
                   "gasto_medido": gasto_total if i == len(sel) - 1 else "",
                   "status": v.get("estado", ""), "obs": f"lote de {len(sel)}" if len(sel) > 1 else ""})
    print(f"  saldo {antes} -> {depois}  (gasto medido no lote: {gasto_total})")


def baixar(plano_path: Path, ids=None, modelo=None):
    plano = carregar(plano_path)
    est = Estado(plano_path)
    pasta = plano_path.parent / "takes"
    pasta.mkdir(exist_ok=True)
    for k, v in chaves(est, ids, modelo):
        if not v.get("resourceId"):
            continue
        destino = pasta / (k.replace("@", "_") + ".mp4")
        if destino.exists():
            continue
        d = cli("resource", "get", v["resourceId"], "--project-id", plano["projeto"])
        url = None

        def acha(o):
            nonlocal url
            if isinstance(o, dict):
                for kk, vv in o.items():
                    if isinstance(vv, str) and vv.startswith("http") and ("mp4" in vv or "video" in kk.lower() or kk.lower() in ("url", "downloadurl")):
                        url = url or vv
                    else:
                        acha(vv)
            elif isinstance(o, list):
                for x in o:
                    acha(x)
        acha(d.get("data"))
        if not url:
            print(f"  {k}: sem URL em resource get; tente `resource download`")
            cli("resource", "download", v["resourceId"], "--project-id", plano["projeto"], "--output", str(destino), ok_codes=(0, 1, 2))
        else:
            urllib.request.urlretrieve(url, destino)
        print(f"  {k} -> {destino if destino.exists() else 'FALHOU'}")


# ---------------------------------------------------------------- main
def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    cmd = a[0]
    if cmd == "saldo":
        print(saldo())
        return
    plano_path = Path(a[1]).resolve()
    perfil = json.loads(plano_path.read_text(encoding="utf-8")).get("perfil")
    if perfil and not os.environ.get("DREAMINA_PROFILE"):
        os.environ["DREAMINA_PROFILE"] = perfil

    def opt(nome, padrao=None):
        return a[a.index(nome) + 1] if nome in a else padrao
    ids = opt("--ids")
    ids = ids.split(",") if ids else None
    modelo = opt("--modelo")
    if cmd == "preparar":
        preparar(plano_path, ids, modelo)
    elif cmd == "orcar":
        orcar(plano_path, ids, modelo)
    elif cmd == "gerar":
        teto = opt("--teto")
        if not teto:
            raise SystemExit("--teto <créditos> é obrigatório (o usuário aprova esse valor)")
        gerar(plano_path, ids, modelo, int(teto))
    elif cmd == "esperar":
        esperar(plano_path, ids, modelo)
    elif cmd == "organizar":
        import board
        board.organizar(sys.modules[__name__], plano_path, ver="--ver" in a)
    elif cmd == "baixar":
        baixar(plano_path, ids, modelo)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
