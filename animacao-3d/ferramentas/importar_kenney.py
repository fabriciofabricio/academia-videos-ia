"""Importa kits de modelos 3D (Kenney, kenney.nl/assets) para a animação.

  python animacao-3d/ferramentas/importar_kenney.py              importa tudo o que estiver em assets/3d/ (zips e pastas)
  python animacao-3d/ferramentas/importar_kenney.py CAMINHO      importa um kit (o .zip baixado ou a pasta descompactada)
  python animacao-3d/ferramentas/importar_kenney.py --lista      só mostra o catálogo

Como baixar: abra https://kenney.nl/assets, escolha o kit (filtro "3D"), clique em Download (o valor é opcional:
"Continue without donating") e salve o .zip em assets/3d/. Os kits da Kenney são CC0 (domínio público).

Para cada kit, copia os .glb (e a pasta Textures, quando o kit tem) para animacao-3d/public/assets/<kit>/ e escreve:
  animacao-3d/public/assets/catalogo.json   {kit: [modelos]}
  assets/3d/CATALOGO.md                      a lista de modelos, para você e o Claude Code escolherem o cenário
Nas cenas, cada modelo se chama "kit/modelo", ex.: "nature-kit/tree_oak".
Funciona com qualquer pacote de .glb (outros sites também), mas confira a licença de quem não for CC0.
"""
import json, re, shutil, sys, zipfile
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
RAIZ = APP.parent
BAIXADOS = RAIZ / "assets" / "3d"
DESTINO = APP / "public" / "assets"

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass


def slug(nome):
    """kenney_nature-kit_2.1 -> nature-kit ; kenney_fantasy-town-kit_2.0 -> fantasy-town-kit"""
    s = re.sub(r"^kenney[_ -]*", "", nome.lower())
    s = re.sub(r"[_ -]*v?\d+(\.\d+)*$", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "kit"


def descompactar(zp):
    pasta = zp.with_suffix("")
    if not pasta.exists():
        with zipfile.ZipFile(zp) as z:
            z.extractall(pasta)
        print(f"  descompactado: {pasta.relative_to(RAIZ)}")
    return pasta


def pasta_glb(raiz):
    """A pasta com os .glb do kit (a Kenney põe em 'Models/GLB format' ou 'Models/GLTF format')."""
    cands = {}
    for g in raiz.rglob("*.glb"):
        cands.setdefault(g.parent, 0)
        cands[g.parent] += 1
    if not cands:
        return None
    pref = [p for p in cands if re.search(r"gl(b|tf)", p.name, re.I)]
    return max(pref or cands, key=lambda p: cands[p])


def importar(caminho):
    caminho = Path(caminho)
    raiz = descompactar(caminho) if caminho.suffix.lower() == ".zip" else caminho
    nome = caminho.stem if caminho.suffix.lower() == ".zip" else caminho.name
    # o zip da Kenney às vezes tem uma pasta só dentro: use o nome dela
    filhos = [d for d in raiz.iterdir() if d.is_dir()] if raiz.is_dir() else []
    if len(filhos) == 1 and not any(raiz.glob("*.glb")) and filhos[0].name.lower().startswith("kenney"):
        nome = filhos[0].name
    glb = pasta_glb(raiz)
    if not glb:
        print(f"  {caminho.name}: nenhum .glb encontrado (este kit é 2D ou só tem outros formatos); pulado")
        return None
    kit = slug(nome)
    dest = DESTINO / kit
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    n = 0
    for g in sorted(glb.glob("*.glb")):
        shutil.copy2(g, dest / g.name)
        n += 1
    tex = glb / "Textures"
    if tex.is_dir():
        shutil.copytree(tex, dest / "Textures")
    lic = next(iter(sorted(raiz.rglob("License.txt"))), None)
    if lic:
        shutil.copy2(lic, dest / "License.txt")
    print(f"  {kit}: {n} modelos -> animacao-3d/public/assets/{kit}/" + ("" if lic else "  (sem License.txt: confira a licença)"))
    return kit


def catalogo():
    cat = {}
    for d in sorted(p for p in DESTINO.iterdir() if p.is_dir()) if DESTINO.exists() else []:
        cat[d.name] = sorted(g.stem for g in d.glob("*.glb"))
    DESTINO.mkdir(parents=True, exist_ok=True)
    (DESTINO / "catalogo.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    BAIXADOS.mkdir(parents=True, exist_ok=True)
    linhas = ["# Catálogo dos modelos 3D importados", "",
              "Gerado por `python animacao-3d/ferramentas/importar_kenney.py`. Nas cenas, use \"kit/modelo\" "
              "(ex.: `nature-kit/tree_oak`). As imagens de cada modelo estão na pasta `Previews/` do kit descompactado "
              "aqui em `assets/3d/` (quando o kit tem).", ""]
    for kit, mods in cat.items():
        linhas += [f"## {kit} ({len(mods)} modelos)", "", ", ".join(f"`{m}`" for m in mods), ""]
    (BAIXADOS / "CATALOGO.md").write_text("\n".join(linhas), encoding="utf-8")
    return cat


def main():
    a = sys.argv[1:]
    if "--lista" not in a:
        alvos = [Path(x) for x in a] if a else sorted(
            [p for p in BAIXADOS.glob("*.zip")] + [p for p in BAIXADOS.iterdir() if p.is_dir() and not p.with_suffix(".zip").exists()]
            if BAIXADOS.exists() else [])
        if not alvos:
            print(__doc__)
            raise SystemExit("nada para importar: salve os .zip da Kenney em assets/3d/")
        for p in alvos:
            importar(p)
    cat = catalogo()
    print(f"catálogo: {sum(map(len, cat.values()))} modelos em {len(cat)} kit(s): {', '.join(cat) or '-'}  -> assets/3d/CATALOGO.md")


if __name__ == "__main__":
    main()
