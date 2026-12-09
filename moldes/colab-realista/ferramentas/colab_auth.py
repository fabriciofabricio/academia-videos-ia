"""Autoriza a Colab CLI (colab.exe) na sua conta Google (CONTA_GOOGLE no .env) sem intervenção: roda `colab usage`, abre o link de OAuth no
Chrome do perfil da conta, aprova a tela de consentimento e devolve o código para a CLI. O token fica no keyring.
Uso: python <projeto>/ferramentas/colab_auth.py
"""
import asyncio, os, re, subprocess, sys, threading, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]          # projetos/<nome>/ferramentas -> raiz
sys.path.insert(0, str(RAIZ / "chatgpt"))
sys.path.insert(0, str(RAIZ))
from kit.config import env
import chatgpt as C

import shutil
COLAB = shutil.which("colab") or str(Path(os.environ.get("APPDATA", "")) / "Python" / "Python314" / "Scripts" / "colab.exe")
CONTA = env("CONTA_GOOGLE") or sys.exit("preencha CONTA_GOOGLE no .env (nome do perfil do Chrome da sua conta Google)")
PERFIL = Path.home() / ".gemini-lote" / "perfis" / CONTA
EMAIL = env("EMAIL_GOOGLE") or ""
PRINTS = Path(os.environ.get("TEMP", ".")) / "colab_auth"
PRINTS.mkdir(exist_ok=True)


def main():
    proc = subprocess.Popen([str(COLAB), "usage"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    saida, url = [], None
    while True:
        linha = proc.stdout.readline()
        if not linha:
            break
        saida.append(linha)
        m = re.search(r"(https://accounts\.google\.com/\S+)", linha)
        if m:
            url = m.group(1)
        if "authorization code" in linha.lower() and url:
            break
        if url is None and len(saida) > 50:
            break
    if not url:
        print("".join(saida)); print("(já autorizada? nenhum link de OAuth apareceu)")
        proc.wait(); return
    print("link de OAuth recebido; aprovando no Chrome da conta...", flush=True)
    codigo = asyncio.run(aprovar(url))
    if not codigo:
        proc.kill(); sys.exit("não consegui o código de autorização (veja os prints em %TEMP%\\colab_auth)")
    proc.stdin.write(codigo + "\n"); proc.stdin.flush()
    resto = proc.stdout.read()
    proc.wait()
    print(resto)


async def aprovar(url):
    async def acao(br, ctx, proc):
        pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
        await pg.goto(url)
        for passo in range(25):
            await asyncio.sleep(3)
            atual = pg.url
            if "applicationdefaultauthcode" in atual or "sdk.cloud.google.com" in atual:
                q = urllib.parse.parse_qs(urllib.parse.urlparse(atual).query)
                if q.get("code"):
                    return q["code"][0]
                txt = await pg.inner_text("body")
                m = re.search(r"(4/[0-9A-Za-z_\-]{20,})", txt)
                if m:
                    return m.group(1)
            await pg.screenshot(path=str(PRINTS / f"passo{passo:02d}.png"))
            # conta
            for sel in [f"[data-identifier='{EMAIL}']", f"text={EMAIL}"]:
                el = pg.locator(sel).first
                if await el.count() and await el.is_visible():
                    await el.click(); break
            else:
                # marcar "selecionar tudo" se houver checkboxes de escopo
                for txt in ["Select all", "Selecionar tudo"]:
                    el = pg.get_by_text(txt, exact=False).first
                    if await el.count() and await el.is_visible():
                        try:
                            await el.click()
                        except Exception:
                            pass
                for nome in ["Continue", "Continuar", "Allow", "Permitir", "Next", "Próxima", "Avançar"]:
                    b = pg.get_by_role("button", name=nome, exact=True)
                    if await b.count():
                        try:
                            await b.last.click(); break
                        except Exception:
                            pass
        return None
    return await C.com_chrome(PERFIL, ["about:blank"], True, acao, extra=["--window-size=1100,900"])


if __name__ == "__main__":
    main()
