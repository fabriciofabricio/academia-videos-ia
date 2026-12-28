"""Textos aprovados do padrão de animação estilo Pixar (vídeo ia22 v7, aprovado em 24/12/2026).
Receita: receitas/animacao-pixar.md. Troque só nomes, roupas e o que está entre <...>; o resto foi testado palavra por palavra.

python blocos_pixar.py   -> prova que as funções refazem, letra por letra, os dois prompts reais de exemplos/prompts-aprovados.json
"""
import re

# ---------------------------------------------------------------- 1. FICHA DE PERSONAGEM (imagem, ChatGPT) ----
# Última imagem anexada = um quadro do filme de referência (ou de um filme de animação) com a luz e o material que queremos.
LUZ_ALVO = ("The LAST attached image is the LIGHT AND MATERIAL target only: copy its exposure, softness, contrast, skin rendering, hair rendering and focus. "
            "Its person is somebody else: do not copy that identity. ")
ROSTO_NATURAL = (
    "NATURAL FILM LIGHT AND MATERIALS, copied from the LIGHT image: ONE big soft lamp slightly above and to one side; the face turns gently from light into shadow "
    "toward the jaw, the temples and the neck, so half of the modelling is soft shadow. Skin is matte satin of ONE even natural hue, medium-dark exposure, nose and ears "
    "the same colour as the cheeks, blush barely perceptible and blended into the shading. Hair is one soft dark mass: strands and curls are only suggested, low contrast, "
    "its outer edge melts softly into the background. Eyebrows are soft brown-black with feathered ends. The upper eyelids rest naturally over the irises, eye whites are "
    "greyish and shaded by the lids, irises dark olive-brown with ONE small catchlight, fine soft lashes. Lips matte mauve-brown with one faint sheen. Blacks are lifted and "
    "milky, overall contrast is low, highlights are few and small, colours slightly muted. Shallow depth of field: only the eyes and mouth are truly sharp; hair ends, "
    "shoulders and props fall softly out of focus, with the gentle softness of a compressed film frame. ")
ASSIMETRIA = "Expression relaxed with small natural asymmetry between both sides of the face. "

def ficha(descricao, fundo="soft blurred neutral grey"):
    """Pedido da ficha. descricao = quem é, cabelo, barba, roupa e expressão. Anexos: (ficha anterior do mesmo personagem, se houver) + quadro de luz por último."""
    return (f"CHARACTER SHEET, waist up, whole head with headroom, facing camera with a slight turn, background: {fundo}. "
            f"Polished modern 3D animated feature film character. {descricao} {ASSIMETRIA}{LUZ_ALVO}{ROSTO_NATURAL}No text, no logos. Vertical 4:5.")

# Mesma pessoa, outra roupa: SEMPRE edição da ficha aprovada (anexo 1), nunca do zero.
MESMA_PESSOA = "Image 1 is {nome}: keep the SAME person, face, hair, beard and skin identical. Change ONLY the outfit: {roupa}. {expressao}"

# Reprovado em ficha (cada item já custou uma rodada): olhos enormes e cabeça grande (caricato), cachos loiros grossos "pipoca",
# poros e fios nítidos (cara de foto/IA), pele brilhante, contorno de luz aceso no cabelo, sorriso largo de catálogo.

# ---------------------------------------------------------------- 2. ESTILO GLOBAL DO VÍDEO (Seedance) ----
ESTILO_COM_GUIA = (
    "Modern 3D animated feature film, vertical 9:16, 24 fps, lit and photographed like a real movie. Mature animated-feature character design with believable human "
    "proportions: normal-size eyes, brows of normal thickness, natural noses, real jaws, hair made of many small fine strands and curls, soft satin skin with gentle "
    "light-to-shadow falloff. RESTRAINED, NATURAL ACTING at real-life speed: every person holds ONE clear emotion and lives inside it with small true movements only, a slow "
    "blink, a tiny shift of the eyes, a breath; bodies keep their weight and their pose; no mugging, no grins, no nodding, no constant gesturing. Background people appear "
    "ONLY where the motion clip shows them, an empty place stays empty; they behave like ordinary spectators and move at a natural unhurried pace. The camera is calm and "
    "motivated. Natural motion blur, shallow depth of field, light, colours and brightness of every background exactly as in the motion clip.")
# Sem vídeo-guia: o mesmo texto aprovado, trocando só as duas frases que citam o clipe (figurantes e luz passam a seguir o que o plano descreve).
# O único plano gerado sem clipe (exemplo P0900p) usou o ESTILO_COM_GUIA literal; esta variação ainda não foi gerada.
ESTILO_SEM_GUIA = (ESTILO_COM_GUIA
                   .replace("ONLY where the motion clip shows them", "ONLY where the shot describes them")
                   .replace("light, colours and brightness of every background exactly as in the motion clip", "light, colours and brightness of every place exactly as the shot describes"))
assert "motion clip" not in ESTILO_SEM_GUIA

# Tela (celular, TV, telão) que vai receber arte por código na montagem. Uso: TELA_VERDE % "phone in his hand"
TELA_VERDE = "The screen of the %s is one flat, evenly lit pure CHROMA GREEN rectangle with nothing drawn on it, fully visible, edges sharp"
FECHO = "The performance is quiet and true: only what the clip shows, nothing added. Faces and hands keep correct anatomy. No letters, brands or emblems anywhere."
FECHO_SEM_GUIA = ("The performance is quiet and true: small eye, brow and head movements, no waving hands, no big gestures, nobody leans over. "
                  "Faces and hands keep correct anatomy. No letters, brands or emblems anywhere.")

# ---------------------------------------------------------------- 3. PROMPT DE UMA FATIA COM VÍDEO-GUIA ----
def _limpa(x): return re.sub(r"[^\w\s-]", "", x).lower()      # fala sem pontuação: pontuação vira pausa e atrasa a boca

def _som(falas):
    fl = " ".join(f'From second {a:.1f} to second {b:.1f} {q} says the line of {{AUD}} in Brazilian Portuguese, in ONE breath, no pause anywhere: "{_limpa(t)}" ({tom}).'
                  for a, b, q, t, tom in falas)
    if not fl: return "The film is completely SILENT: no voice, no music, no sound effects."      # som inventado = recusa 20107
    return ("{AUD} is the FINISHED voice track of this film, already in place: it plays unchanged from 0.0 s, same voice, same rhythm; never re-record, delay or stretch it; "
            "no other voice, no music. " + fl
            + (" The track is SILENT before second %.1f and nobody speaks until then; the line is said only ONCE." % falas[0][0] if falas[0][0] > .6 else " The line is said only ONCE.")
            + " The lips follow every syllable of {AUD}. Nobody else speaks.")

def prompt_fatia(vid, elenco, planos, quem_e_quem, muda="", falas=()):
    """Prompt de uma geração do Seedance que recria um trecho do vídeo base com o nosso elenco.
    vid          código do vídeo-guia (o trecho da base, limpo, com a MESMA duração da geração)
    elenco       [(código do elemento, "NOME (idade, traços, cabelo, roupa)")]: só quem aparece no trecho
    planos       [(início s, fim s, "enquadramento + ação, já com os nossos nomes e objetos")]: no máximo 3
    quem_e_quem  "kneeling man = LEO, woman = DUDA": como reconhecer cada pessoa do clipe
    muda         o que troca de propósito (produto, marca, letreiro, roupa); "" se nada
    falas        [(início s, fim s, "QUEM", "texto", "tom")], com os tempos DENTRO do guia; exige o áudio-guia em {AUD}
    Devolve a lista de parágrafos (campo "prompt" do takes.json)."""
    cast = "CAST: " + " ".join("{EL:%s} = %s." % (k, n) for k, n in elenco) if elenco else "No people in this film."
    cortes = "; ".join(f"cut at {a:.1f} s" for a, _, _ in planos[1:])
    n = f"{len(planos)} shots, {cortes}, no other shot and no other cut" if cortes else "ONE continuous shot, no cut"
    return [cast, _som(falas),
            "MOTION SOURCE: {VID:%s}. Recreate that clip SHOT FOR SHOT with OUR cast: exactly %s, the same camera, lens, framing and distance (nobody larger or closer to the edge "
            "than in the clip), the same places, light and colours, the same poses, and frame by frame the same facial expression (same eye opening, same brows, same mouth, open "
            "where it is open, frightened where it is frightened, smiling only where it smiles) and the same small eye, head, hand and body movements at the same speed, the same "
            "background people and their movements, the same motion-blurred camera moves." % (vid, n),
            "\n".join(f"[{a:.1f}-{b:.1f}s] {d}." for a, b, d in planos),
            "RECAST: " + quem_e_quem + ". Faces, hair and clothes come only from the character sheets, never from the video.",
            *(["CHANGED ON PURPOSE: " + muda + "."] if muda else []), FECHO]


# ---------------------------------------------------------------- 4. PROMPT DE UMA GERAÇÃO SEM VÍDEO-GUIA ----
def prompt_sem_guia(elenco, planos, falas=(), reforcos=()):
    """Prompt de uma geração SEM vídeo-guia: o quadro, a câmera e a ação vão escritos.
    elenco    [(código do elemento, "NOME (idade, traços, cabelo, roupa)")]
    planos    [(quadro, câmera, [(início s, fim s, "ação pequena")...])]
              quadro = lugar + o que ocupa cada terço da imagem + onde está cada pessoa e o tamanho do rosto + a luz
              câmera = de onde filma e o pouco que faz
              ações  = trechos de 1,5 a 2,5 s, UMA ação pequena por pessoa em cada um
    falas     [(início s, fim s, "QUEM", "texto", "tom")]; exige o áudio-guia em {AUD}
    reforcos  [("NOME", código da imagem, "traços que não podem mudar")]: rosto difícil de um coadjuvante, em {IMG}; mulher: 4º valor "f"
    UM plano por geração é o caso gerado e aprovado (exemplo P0900p). Com 2 ou 3 planos o texto abaixo segue a mesma lógica do modo com guia,
    mas AINDA NÃO FOI GERADO: testar em um take antes."""
    cast = ("CAST: " + " ".join("{EL:%s} = %s." % (k, n) for k, n in elenco) if elenco else "No people in this film.") \
        + "".join(" %s is exactly the %s of {IMG:%s}: %s." % (n, "man" if s == "m" else "woman" if s == "f" else "person", i, t) for n, i, t, *x in reforcos for s in [x[0] if x else "m"])
    if len(planos) == 1:
        q, c, ac = planos[0]
        corpo = ["One single continuous shot, no cut, " + q + ".", "CAMERA: " + c + ".", "\n".join(f"[{a:.1f}-{b:.1f}s] {d}." for a, b, d in ac)]
    else:
        cortes = "; ".join(f"cut at {ac[0][0]:.1f} s" for _, _, ac in planos[1:])
        corpo = [f"Exactly {len(planos)} shots, {cortes}, no other shot and no other cut.",
                 "\n".join(f"SHOT {k} [{ac[0][0]:.1f}-{ac[-1][1]:.1f}s]. FRAME: {q}. CAMERA: {c}.\n" + "\n".join(f"[{a:.1f}-{b:.1f}s] {d}." for a, b, d in ac)
                           for k, (q, c, ac) in enumerate(planos, 1))]
    return [cast, _som(falas), *corpo, FECHO_SEM_GUIA]


if __name__ == "__main__":
    import json
    from pathlib import Path
    aqui = Path(__file__).resolve().parent
    X = json.loads((aqui / "exemplos/prompts-aprovados.json").read_text(encoding="utf-8"))
    for x in X:
        e = x["entrada"]
        p = prompt_fatia(**e) if x["modo"] == "A" else prompt_sem_guia(**e)
        print(x["id"], "idêntico ao aprovado" if p == x["prompt"] else "DIFERENTE do aprovado")
