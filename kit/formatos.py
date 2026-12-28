"""Os formatos de vídeo do curso: de qual molde cada um parte, qual receita seguir e as etapas do checklist.

Usado por kit/novo.py (criar o projeto) e kit/estado.py (o checklist do /continuar).
"""

FORMATOS = {
    "seedance": {
        "nome": "Diálogo no Seedance 2.5 (anime, realista, outros estilos; estilo Pixar: use o formato pixar)",
        "molde": "seedance", "receita": "receitas/seedance.md", "aula": "Trilha 7 e t8-a1",
    },
    "pixar": {
        "nome": "Animação 3D estilo Pixar no Seedance 2.5 (padrão desde 24/12/2026; com ou sem vídeo base)",
        "molde": "pixar", "receita": "receitas/animacao-pixar.md", "aula": "Trilha 7",
    },
    "narracao": {
        "nome": "Anúncio com narração e apresentador (Colab)",
        "molde": "colab-base", "cenas": "cenas-narracao.json", "receita": "receitas/narracao.md", "aula": "t8-a4",
    },
    "realista": {
        "nome": "Diálogo fotorrealista com lip-sync no LTX-2.5 (Colab)",
        "molde": "colab-realista", "receita": "receitas/realista.md", "aula": "t8-a2",
    },
    "ps2": {
        "nome": "Diálogo em cutscene de PS2 com lip-sync (Colab)",
        "molde": "colab-realista", "exemplos": "colab-ps2", "receita": "receitas/ps2.md", "aula": "t8-a3",
    },
    "cantado": {
        "nome": "História cantada (Suno) com animação 3D (Colab)",
        "molde": "colab-base", "cenas": "cenas-cantado.json", "receita": "receitas/cantado.md", "aula": "t8-a5",
    },
    "recriacao": {
        "nome": "Recriar uma referência só com música (Colab)",
        "molde": "colab-base", "cenas": "cenas-recriacao.json", "receita": "receitas/recriacao.md", "aula": "t8-a6",
    },
    "cinematico": {
        "nome": "Filme cinematográfico ou VSL longa (Colab, LTX-2.5)",
        "molde": "colab-base", "cenas": "cenas-narracao.json", "receita": "receitas/cinematico.md", "aula": "t8-a7",
    },
    "animacao3d": {
        "nome": "Animação 3D no computador (modelos grátis da Kenney + Remotion, sem GPU alugada)",
        "molde": "animacao-3d", "receita": "receitas/animacao-3d.md", "aula": "t6-a1",
        "etapas": "ETAPAS_3D",
    },
}

# Etapas do checklist (iguais em todo formato; o "como" de cada uma muda na receita). (titulo, pede aprovação?, skill)
ETAPAS = [
    ("Ficha do filme preenchida (objetivo, público, duração, tom, referência, o que não pode)", True, "/novo-video"),
    ("Roteiro com falas curtas, lista de takes e teste de lógica de cada take", True, "/roteiro"),
    ("Vozes criadas no Voice Design e medidas (ruído <= -70 dB, banda >= 12,5 kHz)", True, "/vozes"),
    ("Falas gravadas e conferidas pela transcrição", False, "/vozes"),
    ("Fichas dos personagens (3 painéis) aprovadas", True, "/imagens"),
    ("Cenários, produto e efeitos gerados e auditados take a take", True, "/imagens"),
    ("Plano de geração pronto (Seedance: trilha-guia + takes; Colab: modelo por cena + lote)", False, "/seedance ou /colab"),
    ("Take 1 (ou lote de teste) aprovado", True, "/seedance ou /colab"),
    ("Todos os takes gerados e conferidos", False, "/seedance ou /colab"),
    ("Música e efeitos da montagem", False, "/vozes"),
    ("Montagem v1 (voz, fundo, música, legenda, cartela, -14 LUFS)", True, "/montar"),
    ("Revisão das notas e entrega do MP4", True, "/revisar"),
]

# A animação 3D não gera imagem nem vídeo com IA: o cenário são modelos 3D grátis e a câmera é código.
ETAPAS_3D = [
    ("Ficha do filme preenchida (objetivo, público, duração, tom, referência, o que não pode)", True, "/novo-video"),
    ("Roteiro com as falas e as batidas da ação (o que acontece em cada segundo)", True, "/roteiro"),
    ("Kits 3D baixados da Kenney e importados (assets/3d/CATALOGO.md)", False, "/animacao-3d"),
    ("Vozes criadas e falas gravadas (tempos.json)", True, "/vozes"),
    ("Cenário, personagem e câmera no story.ts + world.ts; stills aprovados", True, "/animacao-3d"),
    ("Render do vídeo sem som (rascunho e final)", True, "/animacao-3d"),
    ("Efeitos e trilha (audio/sons.json e audio/trilha/)", False, "/vozes"),
    ("Montagem v1 (voz, efeitos, trilha, legenda, -14 LUFS)", True, "/animacao-3d"),
    ("Revisão das notas e entrega do MP4", True, "/revisar"),
]


def etapas_do(formato):
    """As etapas do checklist de um formato (a maioria usa as 12 padrão)."""
    nome = FORMATOS.get(formato, {}).get("etapas")
    return globals()[nome] if nome else ETAPAS
