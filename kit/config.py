"""Configuração central do repositório: raiz, .env, projetos, marca ativa e contas.

Uso em qualquer script (um vídeo mora em <raiz>/projetos/<nome>/, as ferramentas dele em projetos/<nome>/ferramentas/):
    import sys; from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))   # ferramentas -> <nome> -> projetos -> raiz
    from kit.config import env, exigir, projeto, marca, pronunciar

Ordem da marca: <projeto>/marca/marca.json (copiada na criação do projeto) -> marcas/<MARCA do .env>/marca.json.
"""
import json, os, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROJETOS = RAIZ / "projetos"
FONTES = RAIZ / "fontes"
_ENV = None


def pasta_projeto(nome_ou_caminho):
    """Aceita 'meu-video', 'projetos/meu-video' ou um caminho absoluto. Devolve a pasta (Path) do projeto."""
    p = Path(nome_ou_caminho)
    for c in (p, RAIZ / p, PROJETOS / p):
        if (c / "projeto.json").exists():
            return c.resolve()
    raise SystemExit(f"projeto não encontrado: {nome_ou_caminho} (crie com a skill /novo-video ou  python kit/novo.py NOME --formato ...)")


def projeto(nome_ou_caminho):
    """Lê projetos/<nome>/projeto.json (a ficha do vídeo: formato, vozes, pronúncia, claims) e devolve (pasta, dados)."""
    pasta = pasta_projeto(nome_ou_caminho)
    return pasta, json.loads((pasta / "projeto.json").read_text(encoding="utf-8"))


def salvar_projeto(pasta, dados):
    (Path(pasta) / "projeto.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def env(chave, padrao=None):
    """Lê uma variável do ambiente ou do .env da raiz (nunca imprime o valor)."""
    if chave in os.environ and os.environ[chave]:
        return os.environ[chave]
    return _carregar().get(chave) or padrao


def _carregar():
    """Lê o .env da raiz uma vez só (cache)."""
    global _ENV
    if _ENV is None:
        _ENV = {}
        f = RAIZ / ".env"
        if f.exists():
            for linha in f.read_text(encoding="utf-8-sig").splitlines():
                linha = linha.strip()
                if linha and not linha.startswith("#") and "=" in linha:
                    k, v = linha.split("=", 1)
                    _ENV[k.strip()] = v.strip().strip('"').strip("'")
    return _ENV


def exigir(chave, dica=""):
    v = env(chave)
    if not v:
        raise SystemExit(f"falta {chave} no .env da raiz do repositório (a skill /configurar preenche com você). {dica}".strip())
    return v


def pasta_marca(projeto=None):
    if projeto:
        p = Path(projeto) / "marca"
        if (p / "marca.json").exists():
            return p
    slug = env("MARCA")
    if not slug:
        raise SystemExit("nenhuma marca ativa: rode a skill /nova-marca ou ponha MARCA=<pasta> no .env")
    p = RAIZ / "marcas" / slug
    if not (p / "marca.json").exists():
        raise SystemExit(f"marcas/{slug}/marca.json não existe (rode /nova-marca)")
    return p


def marca(projeto=None):
    """Dicionário da marca + caminhos absolutos dos logos."""
    p = pasta_marca(projeto)
    m = json.loads((p / "marca.json").read_text(encoding="utf-8"))
    m["_pasta"] = str(p)
    for k in ("logo", "logo_branco", "logo_escuro"):
        arq = (m.get("arquivos") or {}).get(k)
        m[f"_{k}"] = str(p / arq) if arq else None
    return m


def produto(projeto=None, id=None):
    """Bloco do produto em marca.json > produtos. Ordem: id pedido -> produto_ativo do projeto -> produto_principal -> o único."""
    m = marca(projeto)
    lista = [p for p in (m.get("produtos") or []) if p.get("id") and not p["id"].startswith("id-do-produto")]
    if not lista:
        return None
    alvo = id or m.get("produto_ativo") or m.get("produto_principal")
    for p in lista:
        if p["id"] == alvo:
            return p
    if len(lista) == 1:
        return lista[0]
    raise SystemExit(f"a marca tem {len(lista)} produtos ({', '.join(p['id'] for p in lista)}): diga qual (--produto ID)")


def pronunciar(texto, pasta_proj=None):
    """Troca a grafia escrita pela grafia falada antes de mandar ao ElevenLabs (a legenda continua com a grafia certa).
    Regras: marca.json > pronuncia ([padrão, falado]) e projeto.json > pronuncia ({"Faciality": "Faciáliti"})."""
    regras = []
    try:
        regras += [tuple(r) for r in (marca(pasta_proj).get("pronuncia") or [])]
    except SystemExit:
        pass
    if pasta_proj and (Path(pasta_proj) / "projeto.json").exists():
        pj = json.loads((Path(pasta_proj) / "projeto.json").read_text(encoding="utf-8"))
        regras += [(rf"{re.escape(a)}", b) for a, b in sorted((pj.get("pronuncia") or {}).items(), key=lambda x: -len(x[0]))]
    for padrao, falado in regras:
        texto = re.sub(padrao, falado, texto, flags=re.I)
    return texto


def conta_google():
    """Nome da conta (perfil do Chrome em ~/.gemini-lote/perfis/NOME) que tem o Colab Pro."""
    return exigir("CONTA_GOOGLE", "Ex.: CONTA_GOOGLE=principal (o nome que você usou em gemini.py conta login NOME).")


def email_google():
    return env("EMAIL_GOOGLE")


def modelo_rosto():
    """Modelo do MediaPipe (face_landmarker.task). Baixado pelo doutor.py --instalar."""
    p = Path(env("MEDIAPIPE_FACE", str(RAIZ / "modelos" / "mediapipe" / "face_landmarker.task")))
    if not p.exists():
        raise SystemExit(f"falta {p}: rode  python doutor.py --instalar")
    return str(p)


def env_para_ambiente(prefixo):
    """Copia do .env para os.environ as variáveis que começam com `prefixo` e ainda não estão no ambiente
    (os scripts do Seedance leem DREAMINA_* do ambiente e passam para os processos filhos)."""
    for k, v in _carregar().items():
        if k.startswith(prefixo) and v and not os.environ.get(k):
            os.environ[k] = v
