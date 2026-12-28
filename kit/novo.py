"""Cria a pasta de um vídeo novo a partir do molde do formato.

  python kit/novo.py NOME --formato FORMATO ["Título do vídeo"] [--marca PASTA]
  python kit/novo.py --formatos              lista os formatos

Cria projetos/NOME/ com:
  projeto.json   a ficha do filme (objetivo, público, duração, tom, referência, o que não pode), vozes e pronúncia
  roteiro.json   as falas ({"falas": [{"id", "papel", "texto", "take"}]}), preenchido na etapa do roteiro
  ESTADO.md      o checklist das 12 etapas (python kit/estado.py ver NOME)
  ferramentas/   cópia do molde do formato: exemplo PREENCHIDO de um vídeo aprovado, que o Claude adapta ao seu roteiro
  imagens/ audio/ entregas/ (e as pastas do motor: seedance/ ou colab/, saida/, render/)
O molde nunca é editado: cada vídeo tem a sua cópia.
"""
import json, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from kit.config import PROJETOS, env, salvar_projeto  # noqa: E402
from kit.estado import criar as criar_estado  # noqa: E402
from kit.formatos import FORMATOS  # noqa: E402

MOLDES = RAIZ / "moldes"
IGNORAR = shutil.ignore_patterns("__pycache__", "*.pyc")


def ficha(nome, titulo, formato):
    return {
        "nome": titulo or nome,
        "formato": formato,
        "modo": env("MODO", "economico"),
        "ficha": {
            "objetivo": "", "publico": "", "duracao_s": 60, "tom": "", "referencia": "",
            "nao_pode": [], "produto": "", "site_do_produto": "", "claims_do_site": [], "lido_em": "",
        },
        "personagens": {},
        "vozes": {},
        "ajustes_voz": {},
        "pronuncia": {},
    }


def copiar_molde(dest, formato):
    f = FORMATOS[formato]
    molde = MOLDES / f["molde"]
    if f["molde"] == "animacao-3d":
        # o código da cena mora dentro do app (animacao-3d/src/videos/NOME); o projeto guarda áudio, revisão e entregas
        app = RAIZ / "animacao-3d"
        cena = app / "src" / "videos" / dest.name
        if cena.exists():
            raise SystemExit(f"{cena} já existe")
        shutil.copytree(app / "src" / "modelo", cena, ignore=IGNORAR)
        for arq in cena.glob("*.ts*"):
            arq.write_text(arq.read_text(encoding="utf-8").replace("__NOME__", dest.name), encoding="utf-8", newline="\n")
        (app / "public" / "videos" / dest.name).mkdir(parents=True, exist_ok=True)
        (dest / "revisao").mkdir()
        (dest / "audio" / "sons.json").write_text("[]\n", encoding="utf-8")
        import subprocess
        subprocess.run([sys.executable, str(app / "ferramentas" / "registrar.py")], check=False)
        print(f"  cena: animacao-3d/src/videos/{dest.name}/ (story.ts = tempo e câmera; world.ts = cenário)")
        print(f"  imagem do personagem (opcional): animacao-3d/public/videos/{dest.name}/personagem.png")
        return
    if f["molde"] == "pixar":
        shutil.copytree(molde, dest / "ferramentas", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "fontes"))
        shutil.copytree(molde / "fontes", dest / "fontes")
        for d in ("seedance/imagens", "seedance/takes", "seedance/guias", "fontes/ref", "render"):
            (dest / d).mkdir(parents=True, exist_ok=True)
        print(f"  os dados do vídeo ficam em projetos/{dest.name}/ferramentas/filme.py (vem com 3 planos de exemplo)")
        return
    if f["molde"] == "seedance":
        (dest / "ferramentas").mkdir()
        for py in molde.glob("*.py"):
            shutil.copy2(py, dest / "ferramentas" / py.name)
        shutil.copy2(molde / "LEIA-ME.md", dest / "ferramentas" / "LEIA-ME.md")
        for d in ("seedance/takes", "seedance/folhas"):
            (dest / d).mkdir(parents=True)
        return
    shutil.copytree(molde / "ferramentas", dest / "ferramentas", ignore=IGNORAR)
    shutil.copytree(molde / "colab", dest / "colab", ignore=IGNORAR)
    for d in ("saida/cenas", "revisao/folhas", "render"):
        (dest / d).mkdir(parents=True)
    if f.get("cenas"):
        shutil.copy2(molde / f["cenas"], dest / "cenas.json")
    if (molde / "lote-gemini.json").exists():
        shutil.copy2(molde / "lote-gemini.json", dest / "lote-imagens.json")
    exemplos = MOLDES / f.get("exemplos", f["molde"]) / "modelos"   # JSONs preenchidos de um vídeo aprovado
    for js in exemplos.glob("*.json") if exemplos.exists() else []:
        alvo = "roteiro-exemplo.json" if js.name == "roteiro.json" else js.name
        shutil.copy2(js, dest / alvo)


def main():
    a = sys.argv[1:]
    if not a or "--formatos" in a or "--formato" not in a:
        print(__doc__)
        print("Formatos:")
        for k, f in FORMATOS.items():
            print(f"  {k:11s} {f['nome']}  (receita {f['receita']}, aula {f['aula']})")
        return
    i = a.index("--formato"); formato = a[i + 1]; del a[i:i + 2]
    marca = None
    if "--marca" in a:
        i = a.index("--marca"); marca = a[i + 1]; del a[i:i + 2]
    if formato not in FORMATOS:
        raise SystemExit(f"formato '{formato}' não existe. Opções: {', '.join(FORMATOS)}")
    nome, titulo = a[0], (a[1] if len(a) > 1 else "")
    if not nome.replace("-", "").replace("_", "").isalnum():
        raise SystemExit("use só letras, números e hífen no NOME (ex.: frescor-da-mata-01)")
    dest = PROJETOS / nome
    if dest.exists():
        raise SystemExit(f"{dest} já existe")
    dest.mkdir(parents=True)
    for d in ("imagens/fichas", "imagens/cenarios", "imagens/produto", "imagens/efeitos", "referencia",
              "audio/vozes", "audio/falas", "audio/sfx", "audio/trilha", "audio/guia", "entregas"):
        (dest / d).mkdir(parents=True)
    copiar_molde(dest, formato)
    salvar_projeto(dest, ficha(nome, titulo, formato))
    (dest / "roteiro.json").write_text(json.dumps({"falas": []}, ensure_ascii=False, indent=1), encoding="utf-8")
    m = RAIZ / "marcas" / (marca or env("MARCA") or "")
    if (marca or env("MARCA")) and (m / "marca.json").exists():
        shutil.copytree(m, dest / "marca", ignore=IGNORAR)
    criar_estado(dest, formato, titulo)
    f = FORMATOS[formato]
    print(f"criado projetos/{nome} ({f['nome']})")
    print(f"  receita: {f['receita']}   aula: {f['aula']}")
    print(f"  próximo passo: preencher a ficha do filme em projetos/{nome}/projeto.json (skill /novo-video)")


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
