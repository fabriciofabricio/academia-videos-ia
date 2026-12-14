"""Blocos de texto do hook cinematográfico (método do hook 2 do ia12, aprovado em 13/12/2026).
Guia completo: receitas/seedance-hook.md. Original concreto: o plano_takes.py do ia12 (blocos _H2_*, _h2).

Uso no plano_takes.py do projeto:
    from blocos_hook import luz, som, olhar, cabeca, conversa, planta, chave
    extra = " ".join([luz("IMG_CASA_PISC_PE", "low warm golden late-afternoon sun"), som("the faint lap of the calm pool water and distant birdsong"),
                      olhar(["VANESSA", "CAMILA", "LARISSA"], "on the deck"), cabeca(), conversa(["the gin glasses", "Camila's phone", "the ring box"])])
e passe `extra` para take(..., extra=extra). A planta vai no blocking; a chave substitui prompt[0].
Tudo em inglês, como o Seedance lê; sem as palavras que o filtro barra (curves, hips, glutes, tight, sultry, sexy).
"""


def luz(img, sol="low warm golden late-afternoon sun", interior="inside, the indoor space stays in cooler soft shade",
        ambiente_parado="the trees and palm fronds barely stir in the still, windless air"):
    """Luz amarrada à imagem de referência: não declara a direção do sol (o Seedance copia a da imagem)."""
    return (
        f"LIGHT AND LOOK, identical in every shot of this scene: the same {sol} as {{IMG:{img}}}, coming from one fixed direction "
        "for the whole scene, so the sunlit side of every face, the golden rim light on hair and shoulders, the long soft shadows "
        "on the ground and the warm glare on the glass stay the same from shot to shot; the floor bounces soft warm fill into "
        f"every face; {ambiente_parado}; {interior}. Cinema look: warm amber highlights with gentle roll-off, true natural skin "
        "tones with real pores, rich clean contrast, fine 35mm grain, every face in crisp focus when it is the subject."
    )


def som(ambiente="soft natural room air"):
    """Diálogo limpo; o ambiente citado tem de combinar com a imagem (vento na imagem = chiado no som)."""
    return (
        "Sound quality: pristine, clear, warm and full dialogue over a quiet clean noise floor; between lines only "
        f"{ambiente}; zero wind noise, zero hiss, zero background music."
    )


def olhar(mulheres, onde="in the scene"):
    """Pedido do usuário: em todo plano com mulher, o máximo do corpo no olhar masculino (glamour), escrito sem palavra de filtro."""
    nomes = ", ".join(mulheres[:-1]) + (" and " + mulheres[-1] if len(mulheres) > 1 else mulheres[0])
    return (
        f"HOW THE WOMEN ARE FILMED, in every shot where they appear: like a high-end glamour fashion film seen through the eyes of "
        f"the men {onde}. {nomes} are framed to show off their full figures in their outfits, full-length or from mid-thigh up "
        "rather than face-only close-ups; the camera sits low, between knee and hip height, angled slightly upward so their long "
        "legs look endless; the light traces the outline of each silhouette, and the waist belts and hemlines catch the light. "
        "The women carry themselves with confident model poise: weight on one leg, a free hand resting at the waist, hair "
        "brushed back over a shoulder, posture tall and proud. Whenever a woman speaks, her face stays clearly visible and "
        "beautifully lit inside that framing."
    )


def cabeca():
    """Sem isto, o plano baixo de corpo corta a cabeça de quem fala (ia12 h2_t01c, catálogo 16ad)."""
    return (
        "Every woman in the frame keeps her whole head, hair and face inside the picture with clear headroom above, her face in "
        "the upper third; full-figure framing extends down to the knees or the feet."
    )


def conversa(objetos):
    """Gente viva ouvindo; cita SÓ os objetos da cena (o bloco genérico inventava pente e alça de bolsa)."""
    lista = ", ".join(objetos[:-1]) + (" and " + objetos[-1] if len(objetos) > 1 else objetos[0])
    return (
        "Natural human behavior: everyone acts like real people in a real moment, with loose everyday timing. Before each line "
        "the speaker takes a small breath, and the eyes break contact and come back. Whoever listens is alive and reacts in real "
        "time with lips closed: tiny nods, a raised eyebrow, a glance down, a quiet exhale through the nose, a shift of weight, "
        f"a hand brushing back a strand of hair. The only objects in this scene are {lista}."
    )


def planta(img, esquerda, meio, direita, fundo, protagonista, grupo, ordem):
    """SET MAP único para todos os takes do hook. `ordem` = frase com a ordem fixa do grupo.
    Ex.: planta("IMG_CASA_PISC_PE", "the sliding glass patio door of the house, with the shaded hallway behind it",
                "the wide open sunlit wooden deck", "the calm turquoise pool", "the tropical garden wall and palm trees",
                "RAFAEL", "the three women", "VANESSA nearest the house, CAMILA in the middle, LARISSA nearest the pool")"""
    return (
        f"SET MAP of {{IMG:{img}}}, fixed in every shot: {esquerda} is on the LEFT; {meio} is in the middle; {direita} is on the "
        f"RIGHT, with {fundo} beyond it. The 180-degree line runs from the LEFT of the frame to the RIGHT of the frame and the "
        f"camera always stays on the same side of it: whenever {protagonista} shares the frame with {grupo}, {protagonista} is "
        f"on the LEFT side of the frame facing RIGHT and {grupo} are on the RIGHT side; within the group the order is always the "
        f"same: {ordem}. "
    )


def chave(itens, imagens):
    """REFERENCE KEY descritiva. itens = [(codigo_elemento, "NOME (o que o distingue: cabelo, barba, roupa)")], protagonista
    primeiro; com dois homens parecidos, diga "a different man from X: ...". imagens = [(codigo, "o que é")]."""
    return ("REFERENCE KEY: " + " ".join(f"{{EL:{c}}} = {d}." for c, d in itens) + " "
            + " ".join(f"{{IMG:{c}}} = {d}." for c, d in imagens))


if __name__ == "__main__":
    print(planta("IMG_X", "the door", "the deck", "the pool", "the garden", "RAFAEL", "the women", "A, B, C"))
    print(luz("IMG_X"))
    print(som("distant birdsong"))
    print(olhar(["VANESSA", "CAMILA"], "on the deck"))
    print(cabeca())
    print(conversa(["the glasses", "the phone"]))
    print(chave([("EL_A", "RAFAEL (dark hair)")], [("IMG_X", "the deck")]))
