"""ia13 "A Cara de Todo Mundo" (Faciality, fotorrealista, público feminino, Seedance 2.5 720p).
Fonte única dos takes: planta do lugar (SET MAP) + CAMERA / IN FRAME / ACTION por plano, com os tempos calculados das falas
gravadas (audio/palavras.json). Gera:
  - ia13/seedance/takes.json  (prompts para o seedance/dreamina.py preparar)
  - ia13/ferramentas/filme_gerado.json (tempos de fala e efeitos por plano, para o trilhas_guia.py e a montagem)
    python ia13/ferramentas/takes_ia13.py
Regras: receitas/seedance-direcao.md, receitas/seedance-erros.md, receitas/seedance-hook.md.
Fala: plano com >=0,45 s antes e >=1 s depois (16ag); a fala inteira com o rosto de quem fala; nome de quem ouve no começo da
fala = rosto dele escondido (16s); ação grande em plano mudo.
"""
import json, math
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PAL = json.loads((BASE / "audio" / "palavras.json").read_text(encoding="utf-8"))
ROT = json.loads((BASE / "roteiro.json").read_text(encoding="utf-8"))
TXT = {f["id"]: f for f in ROT["falas"]}


def limpo(t):
    import re
    return re.sub(r"\[[^\]]*\]\s*", "", t).strip()


def emo(t):
    import re
    m = re.match(r"\[([^\]]*)\]", t)
    return m.group(1) if m else "natural"


# ------------------------------------------------------------------ elenco (fichas) e imagens
EL = {   # código -> (nome no prompt, ficha, descrição curta para a chave e para o elemento)
    "EL_CLA_FESTA": ("CLARA", "F_CLA_FESTA", "25, light-olive skin, long flat light-brown hair in a limp low ponytail, thick natural unshaped brows, tired face with no makeup, plain dusty-beige knit mini dress"),
    "EL_CLA_CASA": ("CLARA", "F_CLA_CASA", "25, light-olive skin, light-brown hair in a messy low bun, thick unshaped brows, tired face with no makeup, oversized faded grey sleep T-shirt"),
    "EL_CLA_DIA": ("CLARA", "F_CLA_DIA", "25, light-olive skin, long flat light-brown hair in a limp low ponytail, thick unshaped brows, tired face with no makeup, plain white T-shirt, light-blue denim mini skirt, canvas tote bag"),
    "EL_CLA_SALAO": ("CLARA", "F_CLA_SALAO", "25, after her change: new long face-framing layered light-brown haircut with soft wispy curtain bangs, groomed soft-arched brows, glowing rested skin, a black salon cape fastened snugly around her neck"),
    "EL_CLA_CASA2": ("CLARA", "F_CLA_CASA2", "25, after her change: long face-framing layered light-brown hair with soft curtain bangs, groomed soft-arched brows, glowing skin, rose-pink satin camisole pajama"),
    "EL_CLA_LIVRARIA": ("CLARA", "F_CLA_LIVRARIA", "25, after her change: glossy long face-framing layered light-brown hair with soft curtain bangs, groomed soft-arched brows, glowing skin, butter-yellow sundress mini, small straw bag"),
    "EL_CLA_NOIVADO": ("CLARA", "F_CLA_NOIVADO", "25, after her change: glossy long face-framing layered light-brown hair with soft curtain bangs, groomed soft-arched brows, glowing skin, emerald-green satin slip mini dress, gold drop earrings"),
    "EL_CLA_CTA": ("CLARA", "F_CLA_CTA", "25, after her change: glossy long face-framing layered light-brown hair with soft curtain bangs, groomed brows, glowing skin, white linen mini dress under an open cream blazer"),
    "EL_THA_FESTA": ("THAIS", "F_THA_FESTA", "25, the birthday girl: very long sleek platinum-blonde hair, the 'harmonized' face (over-filled glossy lips, puffy filled cheeks, pointed filled chin), hot-pink satin corset mini dress, silver birthday tiara, solitaire diamond ring on her left hand"),
    "EL_THA_NOIVADO": ("THAIS", "F_THA_NOIVADO", "25, the bride-to-be: very long sleek platinum-blonde hair, the 'harmonized' face (over-filled lips, puffy filled cheeks, pointed chin), white lace mini dress with sheer sleeves, solitaire ring"),
    "EL_PAL_FESTA": ("PALOMA", "F_PAL_FESTA", "24, fair skin, jet-black sleek high ponytail, the same 'harmonized' face, silver sequin mini dress"),
    "EL_PAL_NOIVADO": ("PALOMA", "F_PAL_NOIVADO", "24, fair skin, jet-black sleek high ponytail, the same 'harmonized' face, lilac satin halter mini dress"),
    "EL_REB_FESTA": ("REBECA", "F_REB_FESTA", "24, light skin, voluminous copper-red curls, the same 'harmonized' face, white satin corset top and black leather mini skirt"),
    "EL_REB_NOIVADO": ("REBECA", "F_REB_NOIVADO", "24, light skin, voluminous copper-red curls, the same 'harmonized' face, champagne-gold one-shoulder satin mini dress"),
    "EL_HEN_FESTA": ("HENRIQUE", "F_HEN_FESTA", "28, white man, slicked-back dark-blond hair, clean-shaven, smug, white linen shirt with rolled sleeves, beige trousers"),
    "EL_HEN_NOIVADO": ("HENRIQUE", "F_HEN_NOIVADO", "28, white man, slicked-back dark-blond hair, clean-shaven, light-grey slim suit with an open white shirt"),
    "EL_KEL_CLINICA": ("KELLY", "F_KEL_CLINICA", "25, the aesthetic doctor: honey-blonde balayage waves, the 'harmonized' face with a perfectly motionless smooth forehead, white lab coat open over a pink mini dress"),
    "EL_KEL_NOIVADO": ("KELLY", "F_KEL_NOIVADO", "25, the aesthetic doctor at the party: honey-blonde balayage waves, the 'harmonized' face with a motionless forehead, red satin mini dress"),
    "EL_LIV": ("LIVIA", "F_LIV", "25, Afro-Brazilian, deep brown skin with a natural matte-satin finish, voluminous natural dark curly hair, a gorgeous natural face, camel trench coat open over a white ribbed mini dress, tan bag"),
    "EL_JUN": ("JUNINHO", "F_FIG_JUNINHO", "32, the hairdresser: bleached platinum quiff, thin dark mustache, fitted black T-shirt, tool belt with combs"),
    "EL_ROD_LIVRARIA": ("RODRIGO", "F_ROD_LIVRARIA", "29, brown-skinned man, short dark curly hair, neat short black beard, dimples, light-blue oxford shirt with rolled sleeves, khaki chinos"),
    "EL_ROD_NOIVADO": ("RODRIGO", "F_ROD_NOIVADO", "29, brown-skinned man, short dark curly hair, neat short black beard, dimples, fitted navy-blue suit with an open white shirt"),
    "EL_FOTO": ("PHOTOGRAPHER", "F_FIG_FOTO", "35, shaggy dark hair, stubble, black T-shirt, a black DSLR camera with a flash on a strap"),
    "EL_BARMAN": ("BARTENDER", "F_FIG_BARMAN", "30, dark fade haircut, mustache, black bartender shirt and black apron"),
    "EL_CLONE1": ("PATIENT ONE", "F_FIG_CLONE1", "24, long dark-brown straight hair, the 'harmonized' template face, black mini dress"),
    "EL_CLONE2": ("PATIENT TWO", "F_FIG_CLONE2", "24, short golden-blonde bob, the exact same 'harmonized' template face, pastel-blue tweed mini skirt suit"),
    "EL_RECEP": ("RECEPTIONIST", "F_FIG_RECEP", "23, chestnut hair in a sleek low bun, the same 'harmonized' template face, rose-pink uniform mini dress"),
    "EL_BARISTA": ("BARISTA", "F_FIG_BARISTA", "23, dark wavy hair in a messy bun, cream shirt and sage-green apron"),
}
IMG = {
    "IMG_TERRACO": ("imagens/TERRACO_FESTA.jpg", "the rooftop lounge bar at night full of birthday guests (cream sofa facing the camera, marble table, bar counter behind with guests on the stools, brass elevator doors far left, fairy lights, wet deck, guests by the railing and the skyline on the right)"),
    "IMG_TERRACO_NOIVADO": ("imagens/TERRACO_NOIVADO_FESTA.jpg", "the same rooftop at night decorated for the engagement party and full of elegant guests (white rose arch, candles, champagne tower, guitarist, waiters)"),
    "IMG_DRINK": ("imagens/OBJ_DRINK.jpg", "the tall pink gin tonic with one lit golden sparkler candle in it"),
    "IMG_QUARTO_NOITE": ("imagens/QUARTO_NOITE.jpg", "Clara's small bedroom at 2 a.m."),
    "IMG_QUARTO_MANHA": ("imagens/QUARTO_MANHA.jpg", "the same bedroom in the morning sun"),
    "IMG_CLINICA_ESPERA": ("imagens/CLINICA_ESPERA.jpg", "the pink-and-white waiting room of the aesthetic clinic"),
    "IMG_CLINICA_CONSULT": ("imagens/CLINICA_CONSULT.jpg", "the doctor's consultation office with the white desk and striped sunlight"),
    "IMG_CAFE": ("imagens/CAFE_VIVO.jpg", "the cozy busy neighborhood cafe with the window table on the left"),
    "IMG_SALAO": ("imagens/SALAO_VIVO.jpg", "the busy hair salon seen from the mirror's place"),
    "IMG_BANHEIRO": ("imagens/BANHEIRO_MANHA.jpg", "the bathroom seen from the mirror's place in the morning"),
    "IMG_LIVRARIA": ("imagens/LIVRARIA_VIVO.jpg", "the bookstore aisle with golden sunbeams and a few readers far back"),
    "IMG_RUA": ("imagens/RUA_VIVO.jpg", "the lively tree-lined Jardins street at golden hour"),
}

ESTILO = (
    "Photorealistic Brazilian contemporary live-action romantic comedy-drama, shot on ARRI Alexa with 35mm, 50mm and 85mm prime "
    "cinema lenses wide open (f/1.4-f/1.8): very shallow depth of field, big creamy round bokeh of every light. Cinematography of a "
    "premium romance film: golden warm motivated practical light and backlight with glowing rim light on hair and shoulders, a soft "
    "atmospheric haze catching the light, warm amber-gold highlights against deep emerald-green and teal shadows, saturated jewel "
    "accents, foreground framing elements that build deep layers, and the early-2000s romantic-comedy warmth of 35mm Kodak Vision "
    "500T film with gentle Pro-Mist halation bloom around highlights and fine visible film grain. Real skin with visible pores and a "
    "subtle natural dewy sheen. Authentic human behavior at brisk true-to-life 24 fps speed: natural blinking, breathing, hands "
    "busy with real props, eyelines on scene partners and objects. The camera moves gently only in silent moments and settles "
    "rock-steady before every line; vertical 9:16 with faces in the upper third and clear headroom; locked left-right screen "
    "continuity; clean borderless picture, pure visual storytelling. Dry un-scored on-set boom-mic production audio only: raw "
    "dialogue and realistic physical foley, zero background music or musical score."
)

MULHERES = (
    "HOW THE WOMEN ARE FILMED, in every shot where they appear: like the heroines of a glossy romantic-comedy film, flattering "
    "framings that show their outfits and posture (full figure or from mid-thigh up in wide and medium shots), the camera a little "
    "low, golden light sculpting faces, hair and silhouettes, confident poise; whole head, hair and face inside the picture with "
    "clear headroom above, faces in the upper third. Whoever speaks keeps her face clearly visible and beautifully lit."
)
VIVO = (
    "Natural human behavior: everyone acts like real people in a real moment, with loose everyday timing. Before each line the "
    "speaker takes a small breath. Whoever listens is alive and reacts in real time with lips closed: tiny nods, a raised eyebrow, a "
    "glance down, a quiet exhale through the nose, a shift of weight, a hand brushing back a strand of hair."
)
SOM_LIMPO = ("Sound quality: pristine, clear, warm and full dialogue, every word complete and clearly articulated, over a quiet clean "
             "noise floor; zero wind noise, zero hiss, zero background music.")

LUZ = {
    "TERRACO": (
        "LIGHT AND LOOK, identical in every shot of this scene: the same warm night light as {IMG:IMG_TERRACO}: zig-zag strings of "
        "warm Edison fairy lights overhead, the amber backlit bottle shelves and soft pink glow of the bar behind the sofa, the two "
        "small candles on the birthday cake; golden rim light from the fairy lights on hair and shoulders; the wooden deck still wet "
        "from an earlier shower shines with long golden streaks of the lights; a faint haze in the air catches the light; deep "
        "emerald-teal night shadows and the twinkling skyline bokeh on the RIGHT. It is not raining. The air is still. "
        + SOM_LIMPO + " Between lines only a soft low murmur of the other party guests, faint laughter and glass clinks behind, and the distant city."),
    "TERRACO_NOIVADO": (
        "LIGHT AND LOOK, identical in every shot of this scene: the same warm night light as {IMG:IMG_TERRACO_NOIVADO}: warm fairy "
        "lights overhead, dozens of small candles flickering on the table and along the bar, the amber backlit bar, the white rose "
        "arch glowing warm; golden rim light on hair, shoulders and satin; the wet wooden deck shines with long golden streaks of "
        "the candles and lights; a faint haze catches the light; deep emerald-teal night shadows and the skyline bokeh on the RIGHT. It is "
        "not raining. The air is still. " + SOM_LIMPO + " Between lines only the soft murmur of party guests far behind, glass clinks "
        "and the distant city."),
    "QUARTO_NOITE": (
        "LIGHT AND LOOK: the same dark 2 a.m. bedroom as {IMG:IMG_QUARTO_NOITE}: cold blue city glow and a warm amber streetlamp glow "
        "through the sheer curtain on the LEFT, beads of rain on the window glass throwing tiny dappled shadows on the duvet, and the "
        "cold white-blue light of the phone screen lighting her face from below; deep shadows. " + SOM_LIMPO +
        " Only a quiet room tone, the spoon on the pan and the duvet rustle."),
    "QUARTO_MANHA": (
        "LIGHT AND LOOK: the same bedroom as {IMG:IMG_QUARTO_MANHA} in fresh morning sun: warm golden sunlight streaming through the "
        "sheer curtains on the LEFT in soft beams with floating dust, golden patches on the white duvet, warm rim light on her hair, "
        "soft fill bouncing from the white sheets. " + SOM_LIMPO + " Only a quiet morning room tone and faint birds outside."),
    "CLINICA": (
        "LIGHT AND LOOK, identical in every shot: the same light as {IMG:IMG_CLINICA_ESPERA}: bright soft daylight pouring "
        "down from the glass skylight, the glossy white marble floor bouncing it, rose-pink walls, warm gold lamps and candles, "
        "red roses; everything polished, too perfect and identical, like a showroom. " + SOM_LIMPO + " Only a hushed air-conditioned room tone."),
    "CONSULT": (
        "LIGHT AND LOOK, identical in every shot: the same light as {IMG:IMG_CLINICA_CONSULT}: glossy white and rose-pink office, the ring "
        "light glowing in the background, and warm stripes of afternoon sunlight through the half-open white blinds falling across "
        "the desk, the hands and the faces. " + SOM_LIMPO + " Only a hushed office room tone."),
    "CAFE": (
        "LIGHT AND LOOK, identical in every shot: the same sunny afternoon as {IMG:IMG_CAFE}: low golden sunlight streams through the "
        "big street window on the LEFT, wrapping both women in warm rim light and glowing in visible beams through the drifting steam "
        "of the espresso machine; copper pendant lamps and hanging plants in warm bokeh behind; deep green shade in the corners; "
        "steam rising from the coffee cups. " + SOM_LIMPO + " Between lines only the soft cafe murmur, the espresso machine hiss far "
        "behind and porcelain clinks."),
    "SALAO": (
        "LIGHT AND LOOK, identical in every shot: the same warm afternoon as {IMG:IMG_SALAO}: golden sun from the big window behind, a "
        "fine haze of hairspray glowing in the sunbeams, warm bulb-framed mirrors in bokeh, golden rim light on her new hair. "
        + SOM_LIMPO + " Between lines only a soft salon room tone."),
    "BANHEIRO": (
        "LIGHT AND LOOK, identical in every shot: the same fresh morning as {IMG:IMG_BANHEIRO}: bright soft sunlight pours through the "
        "frosted window on the RIGHT in visible beams through a little lingering shower steam, the pink tiles glow, dewy fresh skin. "
        + SOM_LIMPO + " Only a quiet bathroom morning tone."),
    "LIVRARIA": (
        "LIGHT AND LOOK, identical in every shot: the same late afternoon as {IMG:IMG_LIVRARIA}: golden sunbeams from the big window at "
        "the far end of the aisle with dust motes floating in them, warm green banker's lamps, golden backlight and rim light on both "
        "of them, deep warm shadows between the tall dark-wood shelves. " + SOM_LIMPO + " Between lines only a hushed bookstore tone."),
    "RUA": (
        "LIGHT AND LOOK: the same golden hour as {IMG:IMG_RUA}: low warm sun flaring at the end of the street, dappled golden light "
        "through the tipuana leaves sliding over them as they walk, warm backlight halo on hair, deep green shade. Only a soft "
        "street ambience, footsteps and distant birds."),
}

# 14/12 (pedido do usuário): lugar social tem gente. Cada lugar público ganha FIGURANTES com área e ação fixas, os mesmos da
# imagem povoada (imagens_ia13.CENARIOS_VIVOS); os lugares e os caminhos dos protagonistas ficam livres.
_FUNDO = (" They are part of the place behind and beside the main characters: soft in the depth of field, each busy with their own "
          "action, their eyes on their own friends, drinks and tasks, staying inside their own areas, lips closed. Every shot whose "
          "background shows these areas shows these people living in them.")
FIGURANTES = {
    "TERRACO": (
        "BACKGROUND LIFE, the same as {IMG:IMG_TERRACO} in every shot: the birthday party is full, about 14 other guests. At the bar: "
        "the BARTENDER only BEHIND the counter; on and around the brass stools on the RIGHT half of the counter two girls take a "
        "selfie together, a guy leans on the counter with a drink, a couple toasts. By the glass railing on the RIGHT: four friends "
        "laugh with cocktails, one girl dancing a little with her arms up. Near the olive tree on the LEFT: two girls chatting with "
        "drinks. A waiter in black crosses at the very back with a round tray of pink drinks. Fairy lights twinkle, glasses clink, "
        "the skyline shimmers." + _FUNDO + " The walkway right behind the sofa and the way to the elevator doors stay clear."),
    "TERRACO_NOIVADO": (
        "BACKGROUND LIFE, the same as {IMG:IMG_TERRACO_NOIVADO} in every shot: the engagement party is full, about 16 elegant guests. "
        "The BARTENDER only BEHIND the counter, guests with champagne coupes along the bar; a jazz guitarist on a stool by the olive "
        "tree on the LEFT, playing softly; small groups in cocktail dresses and light suits chatting around tall cocktail tables by "
        "the glass railing on the RIGHT; two waiters in white jackets carrying silver trays of champagne at the back; candles "
        "flickering." + _FUNDO + " The space in front of the sofa and the way to the elevator doors stay clear."),
    "CAFE": (
        "BACKGROUND LIFE, the same as {IMG:IMG_CAFE} in every shot: the BARISTA only BEHIND the counter pulling espresso while a "
        "second barista hands a cup over the counter; three customers in a short line at the counter; the other tables full (a girl "
        "typing on a laptop, two friends laughing over cake, a guy reading with headphones); a waitress carrying two cups between "
        "the tables; steam drifting through the sunbeams." + _FUNDO),
    "SALAO": (
        "BACKGROUND LIFE, the same as {IMG:IMG_SALAO} in every shot: at the next styling station a stylist blow-dries a client's long "
        "hair with a round brush; a client with foils in her hair reads a magazine on the pink velvet sofa; an assistant sweeps hair "
        "clippings off the terrazzo floor; a manicurist does a client's nails by the window." + _FUNDO),
    "LIVRARIA": (
        "BACKGROUND LIFE, the same as {IMG:IMG_LIVRARIA}, only FAR BACK near the sunny window at the end of the aisle: a girl reads "
        "sitting on the floor against a shelf, a guy browses a top shelf, a bookseller carries a stack of books across the far end."
        + _FUNDO + " The front and the middle of the aisle stay free for the two of them."),
    "RUA": (
        "BACKGROUND LIFE, the same as {IMG:IMG_RUA}: people at the cafe tables on the LEFT having coffee and wine, a girl walking a "
        "small dog further down the sidewalk, a couple window-shopping, a cyclist passing on the street on the RIGHT, a few "
        "passers-by far down the sidewalk." + _FUNDO),
}
# reação do fundo quando a cena vira escândalo (hook): o lugar inteiro percebe
FIGURANTES_TAKE = {
    "h02": ("From the moment CLARA appears in front of the sofa, the nearest guests in the background notice: the two girls at the "
            "bar stools lower their selfie and stare, the friends by the railing stop laughing and whisper to each other, one of them "
            "lifts her phone to film; the waiter stops with his tray."),
    "h03": ("The whole background watches the scene: the guests at the bar and by the railing stare and whisper, two of them film "
            "with their phones, someone covers her mouth; when the friends burst out laughing, a few guests in the background laugh "
            "too; as CLARA walks to the elevator the guests near her path step back to let her pass, watching her go."),
}

FIM = "After the last shot there is no new shot: it holds with subtle natural breathing and gentle ambient life until the very end."


def P(tipo, cam, quadro, acao, fala=None, quem=None, dur=None, som=None, antes=0.45, depois=1.0, livre=False, parte=None):
    """parte=(i0, i1): só as palavras i0..i1 da fala (fala longa partida na pausa real, HOOK-CINEMATOGRAFICO)."""
    return dict(tipo=tipo, cam=cam, quadro=quadro, acao=acao, fala=fala, quem=quem, dur=dur, som=som or [], antes=antes,
                depois=depois, livre=livre, parte=parte)


# ------------------------------------------------------------------ takes
TAKES = []


def take(id_, titulo, luz, elementos, imagens, setmap, planos, extra=None, amb="", mulheres=True):
    TAKES.append(dict(id=id_, titulo=titulo, luz=luz, elementos=elementos, imagens=imagens, setmap=setmap, planos=planos,
                      extra=extra or [], amb=amb, mulheres=mulheres))


# ---------- HOOK (terraço, aniversário da Thaís) ----------
SOFA = ("the long low cream boucle sofa faces the camera with the low white marble table in front of it (small white birthday cake "
        "with two lit candles, gin and tonic glasses, an ice bucket; pink balloons tied to the sofa's LEFT arm). Seated on the sofa, "
        "from the LEFT of the frame to the RIGHT: HENRIQUE (white linen shirt) at the LEFT end next to the balloons, THAIS (hot-pink "
        "satin dress, silver tiara) beside him, PALOMA (silver sequins, black ponytail) beside her, REBECA (copper curls, white "
        "corset top) at the RIGHT end. The four stay SEATED in those exact places the whole time. Behind the sofa runs a few meters of "
        "wet wooden walkway, then the long bar counter across the background, where the BARTENDER works only BEHIND the counter; the "
        "brushed-brass elevator doors are at the far LEFT of the background; the glass railing and the city skyline are on the RIGHT "
        "edge. The camera always stays on the open terrace side, in front of the sofa, pointing toward the bar. The four on the sofa "
        "face the camera with their backs to the bar, so whoever comes from the bar arrives behind their backs.")
HOOK_EL = ["EL_CLA_FESTA", "EL_HEN_FESTA", "EL_THA_FESTA", "EL_PAL_FESTA", "EL_REB_FESTA", "EL_BARMAN"]

take("h01", "hook: o comentario no sofa, Clara ouve com o drink da aniversariante", "TERRACO",
     HOOK_EL, ["IMG_TERRACO", "IMG_DRINK"],
     "SET MAP of {IMG:IMG_TERRACO}, fixed in every shot: " + SOFA + " CLARA (dusty-beige knit mini dress, limp low ponytail) starts "
     "at the bar counter in the background, takes the tall pink gin tonic with ONE lit golden sparkler {IMG:IMG_DRINK} from the "
     "BARTENDER's hand and walks forward along the wet walkway toward the back of the sofa, stopping two steps BEHIND its LEFT end, "
     "right behind HENRIQUE, holding the drink at her chest with both hands; she stays there to the end. PALOMA holds ONE black "
     "smartphone, its screen facing her own eyes.",
     [
         P("Deep-focus establishing shot", "on the terrace side in front of the sofa at seated eye height, 85mm, pointing at the bar",
           "FOREGROUND: the four friends on the sofa, soft and out of focus at the bottom of the frame, laughing among themselves; "
           "BACKGROUND, sharp: CLARA at the bar counter, the BARTENDER behind the counter, the amber bottle shelves glowing",
           "the BARTENDER hands CLARA the tall pink gin tonic with the lit golden sparkler across the counter; she takes it in both "
           "hands, the sparks throw a flickering gold light over her hopeful smile, and she turns and starts walking toward the sofa",
           dur=2.2, som=[("faisca_vela", 0.3)]),
         P("Medium shot of PALOMA and REBECA", "in front of the sofa at hip height, 35mm, angled slightly up, pointing at the RIGHT half of the sofa",
           "PALOMA sharp in the center from mid-thigh up, ONE black smartphone in her hand with its screen facing her own eyes; REBECA "
           "beside her on the RIGHT end; THAIS's pink shoulder soft at the LEFT edge; BACKGROUND: the walkway and the glowing bar, "
           "CLARA soft and small walking toward the sofa with the sparkler",
           "PALOMA scrolls her phone and turns it a little toward THAIS on her LEFT, then", fala="h01_01", quem="PALOMA", parte=(0, 6)),
         P("Close-up of PALOMA", "in front of the sofa at seated eye height, 85mm, pointing at PALOMA",
           "PALOMA's face, black ponytail and sequin shoulders large and sharp, the phone in her hand at her chest with its screen "
           "facing her own eyes; THAIS's platinum hair soft at the LEFT edge; the bar glowing in bokeh behind",
           "PALOMA wrinkles her nose with a mean little smile and", fala="h01_01", quem="PALOMA", parte=(6, None), depois=0.7),
         P("Medium two-shot of THAIS and HENRIQUE", "in front of the sofa at hip height, 50mm, angled slightly up, pointing at the LEFT half of the sofa",
           "THAIS sharp from mid-thigh up in her hot-pink dress and tiara, a gin glass in her hand; HENRIQUE beside her on the "
           "LEFT end, his arm draped along the top of the sofa back behind THAIS's shoulders; BACKGROUND: the walkway, CLARA soft, closer now, "
           "carrying the sparkler drink",
           "THAIS sips, smiles sweetly and", fala="h01_02", quem="THAIS", parte=(0, 3)),
         P("Close-up of THAIS", "in front of the sofa at seated eye height, 85mm, pointing at THAIS",
           "THAIS's face, tiara and platinum hair large and sharp; HENRIQUE's white shoulder soft at the LEFT edge; BACKGROUND, soft: "
           "the walkway, CLARA's beige dress and the gold sparkler bokeh coming closer",
           "THAIS turns her face toward HENRIQUE with a teasing smile and", fala="h01_02", quem="THAIS", parte=(3, None), depois=0.7),
         P("Close-up of HENRIQUE", "in front of the LEFT end of the sofa at seated eye height, 85mm, pointing at HENRIQUE",
           "HENRIQUE's face and white collar large and sharp; THAIS's platinum hair soft at the RIGHT edge; BACKGROUND, soft: the "
           "walkway behind the sofa where CLARA is arriving with the sparkler, its gold sparks blurred into bokeh",
           "HENRIQUE grins, leans back against the sofa and", fala="h01_03", quem="HENRIQUE", depois=0.7),
         P("Revealing wider shot on the same axis", "in front of the LEFT end of the sofa at seated eye height, 28mm, pointing at HENRIQUE and the walkway behind him",
           "MIDDLE: HENRIQUE sharp on the LEFT end of the sofa, THAIS laughing beside him on the RIGHT; directly BEHIND them, two steps "
           "behind the sofa on the wet walkway, CLARA stands holding the sparkler drink at her chest, the sparks lighting her face; "
           "BACKGROUND: the bar glowing; whole heads with headroom",
           "HENRIQUE lowers his voice with a smirk and", fala="h01_04", quem="HENRIQUE", depois=1.2,
           ),
     ],
     extra=["During the last shot, after HENRIQUE's line, CLARA's smile dies: her lips part, her eyes fill and her fingers tighten "
            "around the glass while the sparkler keeps fizzing in her hands."])

take("h02", "hook: o flagra, Clara chama Henrique, Thais confessa, o drink cai", "TERRACO",
     HOOK_EL[:5], ["IMG_TERRACO", "IMG_DRINK"],
     "SET MAP of {IMG:IMG_TERRACO}, fixed in every shot: " + SOFA + " It starts where the previous scene ended: CLARA (dusty-beige knit "
     "mini dress, limp low ponytail) stands two steps BEHIND the LEFT end of the sofa holding the tall pink gin tonic with the lit "
     "golden sparkler {IMG:IMG_DRINK} at her chest. She walks around the LEFT end of the sofa past the pink balloons and stops in "
     "FRONT of the LEFT side of the marble table, facing the sofa, one arm's length from HENRIQUE, and stays there to the end. From the "
     "moment she appears in front of them, PALOMA records her with ONE black smartphone held up in both hands, its lens toward CLARA "
     "and its screen facing PALOMA's own eyes, in every shot. At the end the glass falls and shatters on the wet deck at CLARA's feet "
     "and stays there with the sparkler fizzling out.",
     [
         P("Close-up of CLARA", "on the terrace side at standing eye height, 85mm, pointing at CLARA behind the sofa",
           "CLARA's face and shoulders large and sharp, the sparkler sparks flickering gold light on her face; FOREGROUND: the top of "
           "HENRIQUE's slicked hair soft at the bottom of the frame; BACKGROUND: the bar glowing in bokeh",
           "CLARA's eyes fill with tears, she swallows hard and her fingers squeeze the glass", dur=2.2),
         P("Wide low shot", "in front of the table at knee height angled up, 28mm, pointing at the sofa",
           "the whole sofa with the four seated in their places, the table in the FOREGROUND; CLARA",
           "CLARA walks around the LEFT end of the sofa past the pink balloons and stops in front of the LEFT side of the table, "
           "facing HENRIQUE; the four look up at her; PALOMA lifts her ONE black smartphone in both hands and starts recording CLARA, "
           "screen facing her own eyes; REBECA covers her mouth with her hand", dur=3.0),
         P("Medium shot of CLARA standing", "beside the RIGHT side of the table at hip height angled slightly up, 50mm, pointing LEFT at CLARA",
           "CLARA sharp on the LEFT half of the frame from mid-thigh up, facing RIGHT toward the sofa, the sparkler drink at her chest "
           "lighting her face; FOREGROUND RIGHT: only the back of HENRIQUE's slicked blond head and his white shoulder, soft, face "
           "hidden; BACKGROUND: the bar and the fairy lights in bokeh",
           "CLARA, voice breaking,", fala="h02_01", quem="CLARA", antes=0.5, depois=1.0),
         P("Over-the-shoulder medium shot of HENRIQUE", "behind CLARA at her shoulder height, 50mm, pointing RIGHT down at the sofa",
           "FOREGROUND LEFT: the back of CLARA's limp ponytail and her beige shoulder, soft, face hidden; HENRIQUE sharp, seated, "
           "looking up at her, bored; THAIS beside him on the RIGHT, sitting close to him with a smug smile",
           "HENRIQUE rolls his eyes and, staying seated,", fala="h02_02", quem="HENRIQUE"),
         P("Close-up of THAIS", "in front of the middle of the table at seated eye height, 85mm, pointing at THAIS on the sofa",
           "THAIS sharp, platinum hair and tiara, sitting close to HENRIQUE, HENRIQUE's white sleeve soft at the LEFT "
           "edge; PALOMA's silver sequins soft at the RIGHT edge, her phone still raised toward the LEFT, lens toward the LEFT and "
           "screen facing her own eyes",
           "THAIS tilts her head with fake pity and", fala="h02_03", quem="THAIS", depois=0.8),
         P("Low insert at the floor", "on the deck at ankle height, 35mm, pointing at CLARA's feet in front of the table",
           "CLARA's flat tan sandals and legs on the wet wooden deck, long golden streaks of the fairy lights shining on the wet planks; "
           "the table legs soft at the RIGHT",
           "CLARA's fingers go slack: the tall glass drops into the frame, shatters on the wet deck (glass crash synced to {AUD}), the "
           "pink gin splashes over the planks and the sparkler lands in the puddle, fizzing and spitting its last sparks", dur=2.4,
           som=[("vidro_quebra", 0.35)]),
     ])

take("h03", "hook: o golpe, Thais mostra o anel e convida para o noivado, Clara vai embora", "TERRACO",
     HOOK_EL[:5], ["IMG_TERRACO"],
     "SET MAP of {IMG:IMG_TERRACO}, fixed in every shot: " + SOFA.replace("The four stay SEATED in those exact places the whole time.",
     "HENRIQUE, PALOMA and REBECA stay SEATED in those exact places the whole time; THAIS stands up in front of her seat in shot 1 and "
     "stays standing there.") + " It starts where the previous scene ended: CLARA (dusty-beige knit mini dress, limp low ponytail) "
     "stands in FRONT of the LEFT side of the marble table, one arm's length from HENRIQUE, her hands empty, the broken glass, the "
     "spilled pink gin and the dying sparkler on the wet deck at her feet. PALOMA keeps recording CLARA with her ONE black smartphone "
     "held up in both hands, lens toward CLARA, screen facing PALOMA's own eyes, in every shot. At the end CLARA walks away toward "
     "the brass elevator doors at the far LEFT of the background.",
     [
         P("Medium wide shot", "in front of the table at hip height angled slightly up, 35mm, pointing at the sofa",
           "CLARA on the LEFT from mid-thigh up, facing RIGHT; THAIS on the sofa; HENRIQUE, PALOMA (recording) and REBECA seated",
           "THAIS stands up from the sofa in her hot-pink dress, smooths it down and lifts her left hand to her chest so the "
           "solitaire diamond ring catches the fairy lights", dur=2.4),
         P("Medium shot of THAIS standing", "behind CLARA at her shoulder height, 50mm, pointing RIGHT at THAIS",
           "THAIS sharp from mid-thigh up, her left hand with the solitaire ring resting at her chest; FOREGROUND LEFT: the back of "
           "CLARA's limp ponytail and beige shoulder, soft, face hidden; BACKGROUND: HENRIQUE seated, smirking, PALOMA recording",
           "THAIS smiles, proud and cruel, and", fala="h03_01", quem="THAIS", depois=0.7),
         P("Close-up of THAIS", "behind CLARA at THAIS's eye height, 85mm, pointing RIGHT at THAIS",
           "THAIS's face and tiara large and sharp, the ring hand at her collarbone; BACKGROUND: PALOMA soft, still recording",
           "THAIS leans in with mock sweetness and", fala="h03_02", quem="THAIS", depois=0.6),
         P("Medium wide reaction of the sofa", "in front of the table at hip height, 35mm, pointing at the sofa",
           "HENRIQUE, PALOMA and REBECA seated in their places with THAIS standing in front of her seat; all whole and sharp",
           "PALOMA, REBECA and THAIS burst out laughing (laughter synced to {AUD}), REBECA claps her hands, PALOMA keeps the phone "
           "lens on CLARA, its screen facing PALOMA's own eyes, HENRIQUE smirks and sips his gin; in this shot only, their mouths move freely with the laughter",
           dur=2.6, som=[("risadas_amigas", 0.1)], livre=True),
         P("Close-up of CLARA", "on the terrace side at standing eye height, 85mm, pointing at CLARA",
           "CLARA's face large and sharp, tears on her cheeks catching the golden light; BACKGROUND: the bar and fairy lights in bokeh",
           "CLARA presses her lips together, lifts her chin, breathes in and turns her head away toward the elevator", dur=2.0),
         P("Low wide shot at the floor", "on the wet deck at ankle height beside the broken glass, 24mm with generous headroom, pointing at the bar and the elevator",
           "FOREGROUND: the shattered glass and the sparkler fizzling out in the pink puddle, sharp; MIDDLE: CLARA walking away along "
           "the wet walkway toward the brass elevator doors at the far LEFT, her whole body in frame, her silhouette "
           "against the glowing bar; the friends' laughter fades behind",
           "CLARA walks away with quick steps, wiping her cheek with the back of her hand, her sandals splashing lightly on the wet deck",
           dur=2.8, som=[("passos_molhado", 0.2)]),
     ])

# ---------- ATO 2 ----------
take("t04", "fundo do poco: brigadeiro de panela e agenda a doutora da Thais", "QUARTO_NOITE",
     ["EL_CLA_CASA"], ["IMG_QUARTO_NOITE"],
     "SET MAP of {IMG:IMG_QUARTO_NOITE}, fixed in every shot: the double bed against the back wall, the window with the sheer curtain "
     "on the LEFT, the wooden nightstand on the RIGHT. CLARA (oversized faded grey sleep T-shirt, hair in a messy low bun, puffy eyes "
     "from crying) sits up in bed against the headboard under the rumpled white duvet, a small steel saucepan of chocolate "
     "brigadeiro with a spoon in it resting in her lap, and ONE black smartphone in her other hand with its screen facing her own "
     "eyes. She stays sitting there the whole time. At the end she lays the phone face down on the duvet beside her.",
     [
         P("Medium wide shot", "at the foot of the bed at sitting height, 35mm, pointing at the headboard",
           "CLARA sharp in the middle sitting up in bed, the saucepan in her lap, the phone's cold light on her face; the window with "
           "rain beads on the LEFT, the nightstand on the RIGHT",
           "CLARA scoops a big spoonful of brigadeiro from the pan, puts it in her mouth and keeps scrolling with her thumb on the phone, its screen facing her own eyes, chewing "
           "with a hurt pout, the spoon left standing in the pan", dur=3.4, som=[("colher_panela", 0.4)]),
         P("Over-the-shoulder insert of the phone", "beside the bed at her shoulder height, 50mm, pointing down at the phone in her hand",
           "FOREGROUND: CLARA's shoulder and messy bun, soft; CENTER: ONE black smartphone held steady in her hand, its screen facing "
           "up toward her eyes, the whole screen a flat solid chroma-green #00FF00 panel, her fingers only on the edges of the phone",
           "the screen stays perfectly still and green; her thumb taps the lower part of the screen twice", dur=3.0,
           som=[("toque_tela", 1.2), ("toque_tela", 2.0)]),
         P("Close-up of CLARA", "at the foot of the bed at her eye height, 85mm, pointing at CLARA",
           "CLARA's face large and sharp, lit from below by the phone; the polaroid garland soft behind her",
           "her jaw sets, determined; she lays the phone face down on the duvet beside her and stabs the spoon back into the pan",
           dur=2.6, som=[("colher_panela", 1.4)]),
     ], mulheres=False)

ESPERA_EL = ["EL_CLA_DIA", "EL_LIV", "EL_CLONE1", "EL_CLONE2", "EL_RECEP", "EL_KEL_CLINICA"]
ESPERA = ("SET MAP of {IMG:IMG_CLINICA_ESPERA}, fixed in every shot: one row of rose-pink velvet armchairs runs along the LEFT "
          "wall from the entrance toward the white marble reception desk with orchids at the CENTER BACK; the white lacquered office "
          "door is at the BACK, to the RIGHT of the reception desk; the open glossy marble floor fills the RIGHT side of the room. "
          "Seated in that one row, from the entrance toward the desk: CLARA (white T-shirt, denim mini skirt, limp low ponytail, canvas "
          "tote on her lap) in the armchair nearest the entrance, LIVIA (camel trench coat over a white mini dress, natural curls, tan "
          "bag on her lap) in the next armchair, then PATIENT ONE (long dark-brown hair, black dress) and PATIENT TWO (golden-blonde "
          "bob, pastel-blue tweed suit) in the next two armchairs nearer the desk, each scrolling her own phone with its screen facing "
          "her own eyes; the two patients have the exact same 'harmonized' face, like twins. Seen from the RIGHT side of the room, the "
          "row reads from LEFT to RIGHT: CLARA, LIVIA, PATIENT ONE, PATIENT TWO. The RECEPTIONIST, with that same face, works only "
          "BEHIND the reception desk. KELLY appears only at the office door. Everyone stays seated except CLARA, who gets up at the end "
          "and walks across the glossy floor to the office door.")
take("t05", "sala de espera: as clones, Livia e Kelly chama", "CLINICA", ESPERA_EL, ["IMG_CLINICA_ESPERA"], ESPERA, [
    P("Wide shot of the waiting room", "at the entrance at seated eye height, 28mm, pointing down the room toward the reception desk",
      "LEFT: the row of armchairs with CLARA nearest, then LIVIA, then PATIENT ONE and PATIENT TWO; CENTER BACK: the RECEPTIONIST "
      "behind the marble desk; BACK, right of the desk: the closed office door",
      "CLARA leans forward and looks along the row at the two patients; at the same instant PATIENT ONE and PATIENT TWO lift their "
      "eyes from their phones and give the exact same tight smile with the exact same lips, then drop their eyes to their phones in "
      "sync; behind the desk the RECEPTIONIST flashes that same smile; CLARA blinks and leans toward LIVIA", dur=3.6),
    P("Medium shot of CLARA", "on the RIGHT side of the room at seated eye height, 50mm, pointing LEFT at the row",
      "CLARA sharp in the center, leaning toward LIVIA; RIGHT edge: LIVIA's voluminous curls and camel shoulder, soft, face hidden; "
      "the two patients soft and small further RIGHT; the rose-pink wall behind",
      "CLARA whispers, eyes darting toward the patients,", fala="t05_01", quem="CLARA", depois=0.6),
    P("Close-up of LIVIA", "on the RIGHT side of the room at seated eye height, 85mm, pointing LEFT at LIVIA",
      "LIVIA sharp, her natural face and curls glowing, her eyes on the patients on the RIGHT; CLARA's ponytail soft at the LEFT "
      "edge, face hidden",
      "LIVIA keeps her eyes on the patients, a dry little smile, and whispers back", fala="t05_02", quem="LIVIA", depois=0.6),
    P("Medium shot of the office door", "behind CLARA's armchair at seated eye height, 50mm, pointing at the office door at the BACK",
      "FOREGROUND LEFT: the back of CLARA's head and ponytail, soft, face hidden; BACK: the white office door beside the reception desk",
      "the office door opens and KELLY (honey-blonde waves, white lab coat over a pink mini dress) leans out with a bright salesy "
      "smile, her forehead perfectly motionless, and", fala="t05_03", quem="KELLY", antes=1.2, depois=0.7, som=[("porta_abre", 0.4)]),
    P("Wide shot of the waiting room", "at the entrance at seated eye height, 28mm, pointing down the room toward the reception desk",
      "the same framing as the first shot: LIVIA and the two patients seated in the row on the LEFT, the RECEPTIONIST behind the "
      "desk, KELLY holding the office door open at the BACK",
      "CLARA stands up, slings her tote over her shoulder and walks across the glossy floor to the office door; LIVIA watches her go, "
      "crosses her legs and raises one eyebrow; the two patients follow CLARA with their eyes in perfect sync", dur=3.2,
      som=[("passos_piso", 0.3)]),
])

CONSULT = ("SET MAP of {IMG:IMG_CLINICA_CONSULT}, fixed in every shot: the glossy white desk in the middle; KELLY (honey-blonde waves, "
           "white lab coat over a pink mini dress, a perfectly motionless smooth forehead) sits BEHIND the desk on the RIGHT side of "
           "the frame facing LEFT; CLARA (white T-shirt, denim mini skirt, limp low ponytail, tote on her lap) sits in the rose-pink "
           "velvet chair on the LEFT side facing RIGHT. The procedure chair and the ring light are in the background, the blinds throw "
           "stripes of sun. ONE white tablet: KELLY holds it in both hands; in shot 5 she turns it around to face CLARA, and after "
           "that shot she lays it flat on the desk, screen down. KELLY stays seated the whole time; CLARA stands up only in the last shot.")
take("t06", "consulta: o pacote de 14.800 e a paciente modelo e a Thais", "CONSULT", ["EL_CLA_DIA", "EL_KEL_CLINICA"],
     ["IMG_CLINICA_CONSULT"], CONSULT, [
    P("Medium close-up of KELLY", "in front of the desk beside CLARA's chair at seated eye height, 85mm, pointing RIGHT at KELLY",
      "KELLY sharp, the white tablet in both hands at her chest, the striped sun across her coat; FOREGROUND LEFT: CLARA's shoulder and "
      "ponytail, soft, face hidden; BACKGROUND: the ring light and the procedure chair",
      "KELLY reads from the tablet with a bright selling smile, her forehead perfectly still while her mouth moves, and",
      fala="t06_01", quem="KELLY", parte=(0, 6)),
    P("Close-up of KELLY", "in front of the desk at seated eye height, 85mm, pointing RIGHT at KELLY",
      "KELLY's face large and sharp, her perfectly smooth motionless forehead catching a stripe of sun; the ring light glowing in "
      "bokeh behind her",
      "KELLY glances up from the tablet with a practiced smile and", fala="t06_01", quem="KELLY", parte=(6, None), depois=0.5),
    P("Over-the-shoulder two-shot", "behind CLARA's chair at her shoulder height, 50mm, pointing RIGHT across the desk",
      "FOREGROUND LEFT: CLARA's head and ponytail from behind, soft, face hidden; KELLY sharp behind the desk holding the tablet",
      "KELLY looks up from the tablet and", fala="t06_02", quem="KELLY", depois=0.8),
    P("Close-up of CLARA", "behind KELLY's side of the desk at seated eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp in the rose-pink chair, warm stripes of sun across her tired face; KELLY's white coat shoulder soft at the RIGHT edge",
      "CLARA, unsure, hands still on her tote,", fala="t06_03", quem="CLARA", depois=0.6),
    P("Over-the-shoulder shot of the tablet", "behind CLARA's chair at her shoulder height, 50mm, pointing RIGHT at KELLY",
      "FOREGROUND LEFT: the back of CLARA's head, soft; KELLY sharp behind the desk holding the white tablet up in both hands, its "
      "screen turned toward CLARA and the camera: the whole screen a flat solid chroma-green #00FF00 panel, held perfectly still, "
      "KELLY's fingers only on its edges; KELLY's face above it",
      "KELLY turns the tablet around toward CLARA, proud, and", fala="t06_04", quem="KELLY", antes=0.9, depois=0.6),
    P("Close-up of CLARA", "behind KELLY's side of the desk at seated eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp, her eyes on the tablet screen in front of her; KELLY's white sleeve and the edge of the tablet's back soft at the "
      "RIGHT edge",
      "CLARA's face drops as she recognizes the woman on the screen; almost whispering,", fala="t06_05", quem="CLARA", depois=0.8),
    P("Medium shot of CLARA standing", "beside the desk at hip height angled slightly up, 35mm, pointing LEFT at CLARA",
      "CLARA from mid-thigh up beside the rose-pink chair; KELLY's white coat shoulder soft at the RIGHT edge with the tablet lying "
      "flat on the desk, screen down",
      "CLARA stands up, slings the tote over her shoulder, looks down at KELLY and, firm,", fala="t06_06", quem="CLARA", antes=1.4,
      depois=1.0),
])

CAFE = ("SET MAP of {IMG:IMG_CAFE}, fixed in every shot: the big street window with golden sun on the LEFT; the small round white "
        "marble table by the window; CLARA (white T-shirt, limp low ponytail) sits in the woven-rattan bistro chair on the LEFT by "
        "the glass, facing RIGHT; LIVIA (camel trench coat over a white mini dress, natural curls) sits in the woven-rattan chair on "
        "the RIGHT, facing LEFT; the counter with the chrome espresso machine is deeper inside on the RIGHT, where the BARISTA works "
        "only BEHIND the counter; the busy tables and the counter line behind (see BACKGROUND LIFE). Each woman has a white porcelain cappuccino cup in "
        "front of her. Both stay SEATED in those chairs the whole time.")
CAFE_EL = ["EL_CLA_DIA", "EL_LIV", "EL_BARISTA"]
take("t07", "cafe 1: Livia senta com Clara, a mesma regua", "CAFE", CAFE_EL, ["IMG_CAFE"],
     CAFE.replace("LIVIA (camel trench coat over a white mini dress, natural curls) sits", "LIVIA (camel trench coat over a white "
     "mini dress, natural curls) arrives in shot 1 from inside the cafe carrying her cup and sits") + " It starts with CLARA seated "
     "with her cup and the RIGHT chair free.", [
    P("Medium wide shot", "inside the cafe at seated eye height, 35mm, pointing LEFT toward the window table",
      "CLARA sharp at the window table on the LEFT, golden sun wrapping her; the RIGHT chair free; BACKGROUND: the window and the street glow",
      "CLARA stirs her untouched cappuccino, eyes down; LIVIA walks in from the RIGHT side of the frame carrying a white "
      "cappuccino cup on its saucer, pulls out the RIGHT chair and sits down facing CLARA, setting her cup on the table", dur=3.6,
      som=[("cadeira_cafe", 2.4), ("xicara_mesa", 3.0)]),
    P("Over-the-shoulder close-up of LIVIA", "behind CLARA by the window at her shoulder height, 50mm, pointing RIGHT at LIVIA",
      "FOREGROUND LEFT: the back of CLARA's head and ponytail, soft, face hidden; LIVIA sharp, golden window light on her face, the "
      "espresso machine steaming in bokeh behind her",
      "LIVIA, warm and amused, both hands around her cup,", fala="t07_01", quem="LIVIA"),
    P("Close-up of CLARA", "behind LIVIA's chair at seated eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp against the sunny window, rim light on her hair; LIVIA's curls soft at the RIGHT edge, face hidden",
      "CLARA lets out a bitter breath and", fala="t07_02", quem="CLARA"),
    P("Close-up of LIVIA", "behind CLARA at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, calm, the cafe glowing behind her; CLARA's shoulder soft at the LEFT edge",
      "LIVIA tilts her head, knowing, and", fala="t07_03", quem="LIVIA", depois=0.8),
    P("Side two-shot", "beside the table on the aisle side at seated eye height, 35mm, pointing at the window",
      "CLARA on the LEFT and LIVIA on the RIGHT in profile across the little marble table, the window glowing behind them, steam "
      "rising from both cups",
      "CLARA looks at LIVIA's face for the first time, really seeing it: the natural lips, the cheekbones, the brows; she sits up a "
      "little, curious; LIVIA sips her cappuccino", dur=2.4),
])

take("t08", "cafe 2: onze mil pra por, tres pra tirar, botox e assinatura, eu fiz a Faciality", "CAFE", CAFE_EL, ["IMG_CAFE"],
     CAFE + " It starts where the previous scene ended. LIVIA has ONE black smartphone in her tan bag; in the last shot she takes it "
     "out and hands it across the table to CLARA, screen facing CLARA; CLARA holds it low in both hands with the screen toward her "
     "own eyes, the camera seeing only its back.", [
    P("Close-up of LIVIA", "behind CLARA by the window at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, golden light on her face, the steaming espresso machine in bokeh behind; CLARA's shoulder soft at the LEFT edge",
      "LIVIA puts her cup down and, wry,", fala="t08_01", quem="LIVIA", parte=(0, 5)),
    P("Medium close-up of LIVIA", "behind CLARA by the window at seated eye height, 50mm, pointing RIGHT at LIVIA",
      "LIVIA sharp from the chest up, golden light on her face; CLARA's shoulder soft at the LEFT edge",
      "LIVIA counts on her fingers with a wry smile and", fala="t08_01", quem="LIVIA", parte=(5, None), depois=0.8),
    P("Over-the-shoulder medium shot of LIVIA", "behind CLARA at her shoulder height, 50mm, pointing RIGHT at LIVIA",
      "FOREGROUND LEFT: the back of CLARA's head, soft, face hidden; LIVIA sharp across the table",
      "LIVIA raises an eyebrow and, matter-of-fact,", fala="t08_02", quem="LIVIA"),
    P("Close-up of CLARA", "behind LIVIA's chair at seated eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp against the sunny window; LIVIA's curls soft at the RIGHT edge, face hidden",
      "CLARA, admiring,", fala="t08_03", quem="CLARA", depois=0.7),
    P("Close-up of LIVIA", "behind CLARA at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, leaning in a little over the table, confiding",
      "LIVIA smiles and", fala="t08_04", quem="LIVIA", depois=0.6),
    P("Side two-shot", "beside the table on the aisle side at seated eye height, 35mm, pointing at the window",
      "CLARA on the LEFT and LIVIA on the RIGHT in profile across the table, the window glowing behind them",
      "LIVIA takes ONE black smartphone out of her tan bag, unlocks it and hands it across the table straight into CLARA's hands, "
      "screen facing CLARA; CLARA takes it and holds it low in both hands with the screen toward her own eyes, the camera seeing "
      "only its back", dur=3.2),
])

take("t09", "cafe 3: seis fotos, 160 marcadores, sem agulha; noivado em 4 semanas; comeca hoje", "CAFE", CAFE_EL, ["IMG_CAFE"],
     CAFE + " It starts where the previous scene ended: CLARA holds LIVIA's ONE black smartphone low in both hands, screen toward her "
     "own eyes, her hands low below the table edge while she talks. In the last shot she hands it back across the table into LIVIA's hand, screen facing LIVIA, and LIVIA lays it face down on "
     "the marble table beside her cup, where it stays.", [
    P("Over-the-shoulder shot with the phone screen", "behind CLARA by the window at her shoulder height, 50mm, pointing RIGHT across the table",
      "FOREGROUND LEFT: CLARA's shoulder and hands, soft, holding the phone low with its screen facing up toward her: the whole "
      "screen a flat solid chroma-green #00FF00 panel, held perfectly still, fingers only on its edges; MIDDLE: LIVIA sharp across "
      "the table, her face clearly visible",
      "LIVIA, warm, explains", fala="t09_01", quem="LIVIA", antes=0.4, parte=(0, 6)),
    P("Close-up of LIVIA", "behind CLARA at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, golden light, the cafe behind her in warm bokeh; CLARA's shoulder soft at the LEFT edge",
      "LIVIA leans in a little and", fala="t09_01", quem="LIVIA", parte=(6, None), depois=0.4),
    P("Side two-shot", "beside the table on the aisle side at seated eye height, 50mm, pointing at the window",
      "CLARA on the LEFT holding the phone low with its screen facing her own eyes, LIVIA on the RIGHT, both in profile across the "
      "table, the window glowing behind them",
      "LIVIA, confident, gestures lightly toward her own eyebrows and hair as she", fala="t09_02", quem="LIVIA", antes=0.4,
      parte=(0, 16)),
    P("Close-up of LIVIA", "behind CLARA at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, golden light, warm bokeh behind; CLARA's shoulder soft at the LEFT edge",
      "LIVIA smiles and", fala="t09_02", quem="LIVIA", parte=(16, None), depois=0.4),
    P("Close-up of CLARA", "behind LIVIA's chair at seated eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp against the window, worried; LIVIA's curls soft at the RIGHT edge, face hidden",
      "CLARA bites her lip and", fala="t09_03", quem="CLARA", depois=0.6),
    P("Close-up of LIVIA", "behind CLARA at seated eye height, 85mm, pointing RIGHT at LIVIA",
      "LIVIA sharp, encouraging smile",
      "LIVIA smiles and", fala="t09_04", quem="LIVIA", depois=0.6),
    P("Side two-shot", "beside the table on the aisle side at seated eye height, 35mm, pointing at the window",
      "CLARA on the LEFT and LIVIA on the RIGHT in profile, golden backlight from the window",
      "CLARA hands the phone back across the table into LIVIA's hand, screen facing LIVIA, and LIVIA lays it face down beside her "
      "cup; CLARA breathes out with a small determined smile, lifts her cappuccino cup and LIVIA clinks her cup against it "
      "(porcelain clink synced to {AUD}); both laugh softly with closed lips", dur=3.2, som=[("xicaras_brinde", 2.0)]),
])

# ---------- ATO 3: a virada (fase secreta) ----------
take("v01", "SEMANA 1: as seis fotos na luz da manha", "QUARTO_MANHA", ["EL_CLA_CASA"], ["IMG_QUARTO_MANHA"],
     "SET MAP of {IMG:IMG_QUARTO_MANHA}, fixed in every shot: the bed against the back wall, the window with the sheer curtain on the "
     "LEFT, the nightstand on the RIGHT. CLARA (oversized faded grey sleep T-shirt, hair pulled back in a messy low bun so her whole "
     "face shows) sits cross-legged in the middle of the neatly made bed facing the window light, holding ONE black smartphone in "
     "front of her face with both hands, its screen facing her own eyes, taking selfies. At the end she lowers it to her lap.", [
    P("Over-the-shoulder shot with the phone screen", "behind CLARA on the bed at her shoulder height, 50mm, pointing at the phone",
      "FOREGROUND: CLARA's shoulder and messy bun, soft; CENTER: ONE black smartphone held up in front of her face in both hands, its "
      "screen facing her and the camera: the whole screen a flat solid chroma-green #00FF00 panel, perfectly still, fingers only on "
      "its edges; BACKGROUND: the sunny curtain glowing",
      "CLARA holds her face still and straight for the photo; a soft shutter click", dur=2.8, som=[("obturador", 1.6)]),
    P("Close-up from the phone's place", "exactly where the phone is, at her face height, 50mm, pointing at CLARA",
      "CLARA's whole face and head with headroom, sharp, golden morning light on her skin; the curtain glowing softly behind; the "
      "phone sits just below the bottom edge of the picture, held in her hands with its screen facing her eyes",
      "CLARA turns her head to show one profile and holds still (shutter click), then turns to show the other profile and holds "
      "still (shutter click), serious and hopeful", dur=3.4, som=[("obturador", 1.0), ("obturador", 2.6)]),
    P("Medium shot", "at the foot of the bed at sitting height, 35mm, pointing at CLARA",
      "CLARA sharp sitting cross-legged in the middle of the bed in the sun beams, dust floating in the light",
      "CLARA lowers the phone into her lap, screen toward her, taps it once to send, then pulls her knees up to her chest and lets out a long breath "
      "with a tiny hopeful smile", dur=2.8, som=[("envio_whoosh", 0.9)]),
], mulheres=False)

take("v02", "SEMANA 2: o salao, ficou a tua cara", "SALAO", ["EL_CLA_SALAO", "EL_JUN"], ["IMG_SALAO"],
     "SET MAP of {IMG:IMG_SALAO}, fixed in every shot: the camera is in the exact place of the big mirror, facing the styling chair. "
     "CLARA (new long face-framing layered light-brown haircut with soft curtain bangs, groomed soft-arched brows, a black salon cape "
     "fastened snugly around her NECK with her whole head, face and new hair fully visible above its collar) sits in the black "
     "styling chair in the CENTER facing the mirror; JUNINHO (bleached platinum quiff, black T-shirt, tool belt) stands BEHIND the "
     "chair on the RIGHT side of the frame. Both talk to each other's faces in the mirror. CLARA stays seated until the last shot.", [
    P("Two-shot from the mirror's place", "in the mirror's place at seated eye height, 35mm, pointing at the chair",
      "CLARA sharp in the chair in the CENTER, JUNINHO behind it on the RIGHT side of the frame; the salon glowing behind them",
      "JUNINHO finishes the blow-dry with a round brush, flicks her curtain bangs into place, switches the hair dryer off and sets "
      "it on the trolley; CLARA's eyes widen as she looks at her own face in the mirror and she touches her new bangs with her "
      "fingertips", dur=3.2, som=[("secador_desliga", 0.6)]),
    P("Two-shot from the mirror's place", "in the mirror's place at seated eye height, 50mm, pointing at the chair",
      "CLARA in the chair in the CENTER, lips closed, a shy smile; JUNINHO sharp behind the chair on the RIGHT side of the frame, his "
      "hands resting on the chair back, looking at CLARA's face in the mirror while he talks to her, mouth clearly moving",
      "JUNINHO, impressed and theatrical,", fala="v02_01", quem="JUNINHO", depois=0.7),
    P("Close-up of CLARA from the mirror's place", "in the mirror's place at her eye height, 85mm, pointing at CLARA",
      "CLARA's whole face and new hair with headroom, sharp, golden rim light on the curtain bangs; JUNINHO soft behind the chair on "
      "the RIGHT side of the frame, lips closed",
      "CLARA, smiling and proud, eyes on her own face in the mirror,", fala="v02_02", quem="CLARA", depois=0.7),
    P("Two-shot from the mirror's place", "in the mirror's place at standing chest height, 35mm, pointing at the chair",
      "CLARA and JUNINHO both whole in frame with headroom, the salon behind them",
      "JUNINHO unclips the cape at the back of her neck and lifts it off over her shoulders; CLARA stands up from the chair, shakes "
      "her new hair loose with both hands and laughs with closed lips while a few cut strands float down in the sunbeam", dur=2.8,
      som=[("capa_tira", 0.4)]),
])

take("v03", "SEMANA 3: rotina de pele e a mensagem do Henrique virada pra baixo", "BANHEIRO", ["EL_CLA_CASA2"], ["IMG_BANHEIRO"],
     "SET MAP of {IMG:IMG_BANHEIRO}, fixed in every shot: the camera is in the exact place of the mirror above the sink, facing CLARA. "
     "The white marble sink counter is at the bottom of the frame, the frosted window with the morning sun on the RIGHT, the glass "
     "shower on the LEFT. CLARA (long face-framing layered hair with soft curtain bangs clipped back from her face, groomed brows, "
     "rose-pink satin camisole pajama) stands at the sink facing the mirror. ONE black smartphone lies FACE UP on the marble counter "
     "at the bottom LEFT of the frame, its screen facing the ceiling; in the last shot she turns it FACE DOWN on the counter, where "
     "it stays.", [
    P("Medium close-up from the mirror's place", "in the mirror's place at her face height, 50mm, pointing at CLARA",
      "CLARA from the waist up with her whole head and headroom, sharp, the sun beams and steam behind her; the phone lying face up "
      "on the counter at the bottom LEFT",
      "CLARA pats a few drops of serum into her cheekbones with her fingertips, her skin dewy and glowing in the morning light, eyes "
      "on her own face in the mirror", dur=3.2),
    P("Top-down insert of the counter", "above the sink counter at chest height, 50mm, pointing down at the phone",
      "the white marble counter with the serum bottle and the pink jar; ONE black smartphone lying face up, its whole screen a flat "
      "solid chroma-green #00FF00 panel, perfectly still; CLARA's fingertips glistening with serum at the edge of the frame",
      "at 0.40 s into this shot a TEXT MESSAGE arrives: one short notification chime, the phone buzzes once on the marble; her "
      "fingertips stop in mid-air above it", dur=2.6, som=[("mensagem_chega", 0.4)]),
    P("Medium close-up from the mirror's place", "in the mirror's place at her face height, 50mm, pointing at CLARA",
      "CLARA from the waist up, sharp; the phone face up on the counter at the bottom LEFT",
      "CLARA glances down at the message, a knowing smirk spreads on her lips; with one finger she flips the phone FACE DOWN "
      "on the marble (soft tap) and goes back to patting her skin, humming with closed lips, radiant", dur=3.4,
      som=[("celular_vira", 1.0)]),
], mulheres=False)

LIV = ("SET MAP of {IMG:IMG_LIVRARIA}, fixed in every shot: the narrow aisle between two tall dark-wood bookshelves running away from "
       "the camera, the rolling ladder on the LEFT shelf, the big sunny window at the far end. CLARA (glossy long face-framing layered "
       "light-brown hair with curtain bangs, butter-yellow sundress mini, small straw bag on her shoulder) stands on the LEFT side of "
       "the aisle facing RIGHT; RODRIGO (brown skin, short dark curls, short black beard, light-blue oxford shirt, khaki chinos) comes "
       "from the far end and stands on the RIGHT side of the aisle facing LEFT, one step from her. ONE hardcover book with a plain cream "
       "cover: it starts on the RIGHT shelf at chest height; in shot 1 RODRIGO takes it and hands it to CLARA, who then holds it "
       "against her chest in her left hand until the end.")
take("v04", "SEMANA 3: livraria, o Rodrigo, sabado voce ta livre", "LIVRARIA", ["EL_CLA_LIVRARIA", "EL_ROD_LIVRARIA"],
     ["IMG_LIVRARIA"], LIV, [
    P("Wide shot down the aisle", "at the near end of the aisle at chest height, 35mm, pointing down the aisle to the window",
      "CLARA on the LEFT side of the aisle browsing, sun beams and dust motes; RODRIGO walking up from the far end on the RIGHT",
      "CLARA reaches for the cream hardcover on the RIGHT shelf just as RODRIGO's hand reaches the same book; their fingers touch on "
      "the spine, both pull back and laugh; RODRIGO slides the book out and offers it to her, and CLARA takes it and holds it against "
      "her chest", dur=3.8, som=[("livro_desliza", 2.2)]),
    P("Over-the-shoulder close-up of RODRIGO", "behind CLARA on the LEFT side of the aisle at her shoulder height, 50mm, pointing RIGHT at RODRIGO",
      "FOREGROUND LEFT: CLARA's glossy hair and yellow strap, soft, face hidden; RODRIGO sharp, golden backlight on his curls, the "
      "shelves behind him",
      "RODRIGO, charming and a little embarrassed,", fala="v04_01", quem="RODRIGO"),
    P("Close-up of CLARA", "behind RODRIGO at her eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp with the book against her chest, golden rim light on her new hair; RODRIGO's blue shoulder soft at the RIGHT edge",
      "CLARA, amused,", fala="v04_02", quem="CLARA", depois=0.6),
    P("Close-up of RODRIGO", "behind CLARA at his eye height, 85mm, pointing RIGHT at RODRIGO",
      "RODRIGO sharp, dimples; CLARA's hair soft at the LEFT edge",
      "RODRIGO smiles and", fala="v04_03", quem="RODRIGO", depois=0.5),
    P("Side two-shot", "in the middle of the aisle at chest height, 50mm, pointing across the aisle",
      "CLARA on the LEFT holding the book against her chest with her left hand, RODRIGO on the RIGHT, both in profile, the sunny "
      "window glowing at the end of the aisle",
      "RODRIGO holds out his right hand; CLARA's right hand meets RODRIGO's right hand in a warm handshake between them, both smiling",
      dur=1.8),
    P("Close-up of CLARA", "behind RODRIGO at her eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp, confident and playful, the book against her chest",
      "CLARA tilts her head and", fala="v04_04", quem="CLARA", depois=0.6),
    P("Close-up of RODRIGO", "behind CLARA at his eye height, 85mm, pointing RIGHT at RODRIGO",
      "RODRIGO sharp, golden backlight; CLARA's hair soft at the LEFT edge",
      "RODRIGO's grin widens and", fala="v04_05", quem="RODRIGO", depois=1.0),
])

# ---------- ATO 4: o noivado (mesma arena) ----------
NOIV = ("SET MAP of {IMG:IMG_TERRACO_NOIVADO}, fixed in every shot: the same rooftop as the birthday, decorated for the engagement: the "
        "long cream sofa faces the camera with the white rose arch behind it, the marble table with candles and a champagne-coupe "
        "tower in front of it, the bar counter across the background where the BARTENDER works only BEHIND the counter, the brass "
        "elevator doors at the far LEFT of the background, the skyline and glass railing on the RIGHT edge. The camera stays on the "
        "open terrace side pointing toward the bar.")
NOIV_EL = ["EL_CLA_NOIVADO", "EL_ROD_NOIVADO", "EL_THA_NOIVADO", "EL_HEN_NOIVADO", "EL_PAL_NOIVADO", "EL_REB_NOIVADO"]
CHAVE_H = ("RODRIGO and HENRIQUE are clearly different men: RODRIGO has brown skin, dark curls and a black beard and wears a NAVY suit; "
           "HENRIQUE has slicked-back dark-blond hair, a clean-shaven face and wears a LIGHT-GREY suit.")
take("c01", "noivado: a chegada da Clara com o Rodrigo", "TERRACO_NOIVADO", NOIV_EL, ["IMG_TERRACO_NOIVADO"],
     NOIV + " PALOMA (lilac satin, black ponytail) and REBECA (champagne-gold satin, copper curls) sit on the RIGHT half of the sofa, "
     "PALOMA in the middle and REBECA at the RIGHT end, and stay seated. THAIS (white lace mini dress, platinum hair) and HENRIQUE "
     "(light-grey suit) stand together in front of the LEFT end of the sofa beside the champagne tower; THAIS holds a folded white "
     "cocktail napkin with ice against her upper lip, which is visibly puffy and swollen from a fresh filler touch-up, and HENRIQUE "
     "holds a champagne coupe. CLARA (emerald-green satin slip mini dress, glossy hair with curtain bangs) and RODRIGO (navy suit) "
     "step out of the brass elevator doors at the far LEFT and walk forward along the wet walkway arm in arm, CLARA's hand on "
     "RODRIGO's arm. " + CHAVE_H, [
    P("Wide shot of the rooftop", "on the terrace side at standing eye height, 35mm, pointing toward the bar and the elevator",
      "FOREGROUND: the candles on the table, soft; MIDDLE: the sofa with PALOMA and REBECA, THAIS and HENRIQUE standing at its LEFT "
      "end; BACKGROUND LEFT: the brass elevator doors",
      "the brass elevator doors slide open (soft ding synced to {AUD}); CLARA in her emerald dress steps out on RODRIGO's arm and they "
      "walk forward along the wet walkway, the wet deck shining gold under their steps; at the bar two guests turn their heads to look "
      "at her", dur=3.6, som=[("elevador_ding", 0.3)]),
    P("Medium shot of PALOMA", "in front of the sofa at hip height, 50mm, pointing at the RIGHT half of the sofa",
      "PALOMA sharp from mid-thigh up in lilac satin, seated; REBECA beside her on the RIGHT, her copper curls turned toward the "
      "elevator so her face is mostly hidden",
      "PALOMA nudges REBECA with her elbow, eyes wide, and", fala="c01_01", quem="PALOMA", depois=0.5),
    P("Close-up of REBECA", "in front of the sofa at seated eye height, 85mm, pointing at REBECA",
      "REBECA sharp, copper curls, champagne satin; PALOMA's black ponytail soft at the LEFT edge",
      "REBECA's jaw drops as she looks toward the walkway and", fala="c01_02", quem="REBECA", depois=0.7),
    P("Medium two-shot of THAIS and HENRIQUE", "in front of the LEFT end of the sofa at hip height, 50mm, pointing at them",
      "THAIS sharp in white lace with the ice napkin at her swollen upper lip, HENRIQUE beside her in the light-grey suit; the rose "
      "arch glowing behind them",
      "THAIS lowers the napkin from her puffy lip, stunned; HENRIQUE's champagne coupe stops halfway to his mouth and his eyes "
      "follow the walkway", dur=2.6),
    P("Low frontal tracking shot", "on the walkway ahead of them at knee height angled up, 35mm, moving gently backward",
      "CLARA and RODRIGO walking toward the camera arm in arm, whole figures with headroom, CLARA's emerald satin catching the candle "
      "light, the fairy lights and the bar glowing behind them",
      "CLARA walks tall with a calm radiant smile, RODRIGO beside her in his navy suit; the deck mirrors them", dur=2.8,
      som=[("saltos_deck", 0.2)]),
])

take("c02", "noivado: a foto, vem pro meio; descansada, Henrique", "TERRACO_NOIVADO", NOIV_EL[:1] + NOIV_EL[2:] + ["EL_FOTO"],
     ["IMG_TERRACO_NOIVADO"],
     NOIV + " For the group photo, HENRIQUE (light-grey suit), THAIS (white lace, ice napkin in her hand), PALOMA (lilac) and REBECA "
     "(champagne-gold) stand in a row in FRONT of the marble table, the sofa and the rose arch behind them, from the LEFT of the "
     "frame to the RIGHT: HENRIQUE, THAIS, PALOMA, REBECA. The PHOTOGRAPHER (black T-shirt, DSLR with flash) stands on the camera "
     "side at the RIGHT, facing them. CLARA (emerald-green satin slip mini dress, glossy hair with curtain bangs) starts standing on "
     "the LEFT beside the champagne tower with a coupe in her hand. In shot 3 she puts the coupe on the table and is waved into the "
     "CENTER of the row, between HENRIQUE and PALOMA, while THAIS is waved to the RIGHT end beside REBECA; from then on the row is, "
     "LEFT to RIGHT: HENRIQUE, CLARA, PALOMA, REBECA, THAIS.", [
    P("Over-the-shoulder wide shot", "behind the PHOTOGRAPHER's shoulder at chest height, 35mm, pointing at the row",
      "FOREGROUND RIGHT: the PHOTOGRAPHER's shoulder and raised camera, soft; MIDDLE: the row HENRIQUE, THAIS, PALOMA, REBECA posing "
      "in front of the table, THAIS in the center; LEFT: CLARA beside the champagne tower holding a coupe",
      "the flash pops once; the PHOTOGRAPHER lowers the camera from his face and looks over at CLARA", dur=2.4,
      som=[("flash_foto", 0.5)]),
    P("Medium shot of the PHOTOGRAPHER", "beside the row at chest height, 50mm, pointing RIGHT at the PHOTOGRAPHER",
      "the PHOTOGRAPHER sharp, camera in one hand, the skyline bokeh behind him",
      "the PHOTOGRAPHER points with his free hand toward CLARA, energetic, and", fala="c02_01", quem="PHOTOGRAPHER", depois=0.6),
    P("Wide shot of the row", "behind the PHOTOGRAPHER at chest height, 35mm, pointing at the row",
      "the row in front of the table and the rose arch; CLARA on the LEFT",
      "CLARA laughs, sets her coupe on the table and steps into the row; the PHOTOGRAPHER waves her into the CENTER between HENRIQUE "
      "and PALOMA and waves THAIS to the RIGHT end beside REBECA; THAIS shuffles over to the edge; the flash pops (camera flash "
      "synced to {AUD}), the new row: HENRIQUE, CLARA, PALOMA, REBECA, THAIS", dur=3.8, som=[("flash_foto", 3.0)]),
    P("Close-up of THAIS at the end of the row", "in front of the row at her eye height, 85mm, pointing at THAIS",
      "THAIS sharp at the RIGHT end of the row in white lace, REBECA's copper curls soft beside her",
      "THAIS presses the ice napkin back to her swollen lip; her photo smile cracks and she swallows hard", dur=2.2),
    P("Over-the-shoulder close-up of HENRIQUE", "behind CLARA at her shoulder height, 50mm, pointing LEFT at HENRIQUE",
      "FOREGROUND RIGHT: CLARA's glossy hair and emerald strap, soft, face hidden; HENRIQUE sharp in the light-grey suit, leaning "
      "toward her",
      "HENRIQUE, awkward and low,", fala="c02_02", quem="HENRIQUE", depois=0.6),
    P("Close-up of CLARA", "behind HENRIQUE at her eye height, 85mm, pointing RIGHT at CLARA",
      "CLARA sharp in emerald satin, candle light and fairy-light bokeh behind her; HENRIQUE's grey shoulder soft at the LEFT edge",
      "CLARA, calm, with a small smile,", fala="c02_03", quem="CLARA", depois=1.2),
])

take("c03", "noivado: a doutora pergunta, eu fiz a Faciality, Rodrigo traz a taca", "TERRACO_NOIVADO",
     ["EL_CLA_NOIVADO", "EL_ROD_NOIVADO", "EL_KEL_NOIVADO", "EL_PAL_NOIVADO", "EL_THA_NOIVADO", "EL_HEN_NOIVADO"], ["IMG_TERRACO_NOIVADO"],
     NOIV + " CLARA (emerald-green satin slip mini dress) stands in front of the LEFT end of the sofa facing RIGHT. KELLY (red satin "
     "mini dress, honey-blonde waves, motionless forehead, a champagne coupe in her hand) stands facing her on the RIGHT, one arm's "
     "length away. PALOMA (lilac satin) stands one step behind KELLY on the RIGHT holding ONE black smartphone in both hands, its "
     "screen facing her own eyes, typing. THAIS (white lace) and HENRIQUE (light-grey suit) stand by the RIGHT end of the sofa further "
     "back. RODRIGO (navy suit) is at the bar in the background and walks back in shot 4 with two champagne coupes. " + CHAVE_H, [
    P("Over-the-shoulder close-up of KELLY", "behind CLARA at her shoulder height, 50mm, pointing RIGHT at KELLY",
      "FOREGROUND LEFT: CLARA's glossy hair and emerald strap, soft, face hidden; KELLY sharp in red satin, her coupe at her waist; "
      "PALOMA soft behind her",
      "KELLY, eager and intrigued, her forehead perfectly still,", fala="c03_01", quem="KELLY", depois=0.6),
    P("Close-up of CLARA", "behind KELLY at her eye height, 85mm, pointing LEFT at CLARA",
      "CLARA sharp, relaxed, candle light on her face; KELLY's red shoulder soft at the RIGHT edge",
      "CLARA smiles and", fala="c03_02", quem="CLARA", depois=0.7),
    P("Medium shot of PALOMA", "beside KELLY at chest height, 50mm, pointing RIGHT at PALOMA",
      "PALOMA sharp from mid-thigh up in lilac, ONE black smartphone in both hands with its screen facing her own eyes, typing fast; "
      "KELLY's red shoulder soft at the LEFT edge",
      "PALOMA, excited, eyes glued to the phone screen,", fala="c03_03", quem="PALOMA", depois=0.6),
    P("Medium wide shot", "on the terrace side at standing eye height, 35mm, pointing toward the sofa and the bar",
      "CLARA on the LEFT, KELLY and PALOMA on the RIGHT; THAIS and HENRIQUE by the RIGHT end of the sofa behind them",
      "RODRIGO arrives from the bar with two champagne coupes and puts one into CLARA's hand; RODRIGO offers his arm and CLARA "
      "slips her hand through it, smiling up at him; the two of them turn and walk off toward the glass "
      "railing and the skyline on the RIGHT", dur=3.4, som=[("tacas_brinde", 1.4)]),
    P("Medium two-shot of THAIS and HENRIQUE", "on the terrace side at hip height, 50mm, pointing at the RIGHT end of the sofa",
      "THAIS sharp in white lace with the ice napkin, HENRIQUE beside her in the light-grey suit; the skyline bokeh on the RIGHT",
      "HENRIQUE's eyes follow CLARA as she walks away; THAIS notices, presses the ice napkin harder against her swollen lip and "
      "elbows him", dur=2.6),
])

# ---------- CTA (cenas mudas sob a narração) ----------
take("r01", "CTA: o app na mao no cafe, a barista acena", "CAFE", ["EL_CLA_CTA", "EL_BARISTA"], ["IMG_CAFE"],
     "SET MAP of {IMG:IMG_CAFE}, fixed in every shot: the big sunny street window on the LEFT, the small round marble table by the "
     "window, the counter with the espresso machine deeper inside on the RIGHT where the BARISTA works only BEHIND the counter. CLARA "
     "(glossy long hair with curtain bangs, white linen mini dress under an open cream blazer) sits in the woven-rattan chair on the "
     "LEFT by the glass facing RIGHT, a cappuccino in front of her, ONE black smartphone in her hand. She stays seated. Nobody speaks "
     "in this scene: every mouth stays closed.", [
    P("Over-the-shoulder shot with the phone screen", "behind CLARA by the window at her shoulder height, 50mm, pointing at the phone",
      "FOREGROUND: CLARA's glossy hair and blazer shoulder, soft; CENTER: ONE black smartphone in her hand, its screen facing up toward "
      "her: the whole screen a flat solid chroma-green #00FF00 panel, perfectly still, fingers on its edges; BACKGROUND: the cafe "
      "glowing", "her thumb scrolls once on the green screen", dur=3.0),
    P("Medium shot", "inside the cafe at seated eye height, 50mm, pointing LEFT at the window table",
      "CLARA sharp at the window table, golden rim light; BACKGROUND RIGHT, soft: the BARISTA behind the counter",
      "CLARA lowers the phone to the table edge, screen still facing her, looks up and smiles; behind the counter the BARISTA waves at her with a big smile and CLARA waves back",
      dur=2.8),
    P("Close-up", "behind the table at her eye height, 85mm, pointing LEFT at CLARA",
      "CLARA's face sharp against the glowing window, steam from the cup",
      "she lays the phone face down beside her cup and takes a sip of her cappuccino, eyes smiling", dur=2.2),
])

take("r02", "CTA: Clara e Rodrigo de maos dadas na rua ao por do sol", "RUA", ["EL_CLA_CTA", "EL_ROD_LIVRARIA"], ["IMG_RUA"],
     "SET MAP of {IMG:IMG_RUA}, fixed in every shot: the wide sidewalk of Portuguese stone running away from the camera, the cafe "
     "tables and flower pots on the LEFT, the street on the RIGHT, the low sun at the end of the street. CLARA (white linen mini dress "
     "under an open cream blazer) walks on the LEFT and RODRIGO (light-blue oxford shirt, khaki chinos) on the RIGHT, toward the "
     "camera, CLARA's right hand laced in RODRIGO's left hand between them. Nobody speaks: every mouth stays closed.", [
    P("Low frontal tracking shot", "on the sidewalk ahead of them at knee height angled up, 35mm, moving backward with them",
      "CLARA and RODRIGO whole, walking toward the camera hand in hand, the low sun flaring behind them through the trees",
      "they keep walking at an easy natural pace, CLARA's right hand laced in RODRIGO's left hand, dappled golden light sliding over "
      "them; she bumps her shoulder against his", dur=3.6, som=[("passos_rua", 0.0)]),
    P("Medium two-shot", "on the sidewalk ahead of them at chest height, 50mm, moving backward with them",
      "CLARA and RODRIGO from the waist up, sharp, golden backlight halo on her hair",
      "RODRIGO leans toward her ear; CLARA throws her head back with a big closed-mouth smile and squeezes RODRIGO's hand; they "
      "keep walking", dur=3.4),
], mulheres=True)


# ------------------------------------------------------------------ montagem do texto e dos tempos
def construir(t):
    planos, tl, falas_prompt = [], 0.0, []
    for i, p in enumerate(t["planos"], 1):
        ini = tl
        fala_ev = []
        if p["fala"]:
            todas = PAL[p["fala"]]
            i0, i1 = p["parte"] or (0, None)
            i1 = len(todas) if i1 is None else i1
            ws = todas[i0:i1]
            antes = (todas[i0]["ini"] - todas[i0 - 1]["fim"]) / 2 if i0 > 0 else p["antes"]
            depois = (todas[i1]["ini"] - todas[i1 - 1]["fim"]) / 2 if i1 < len(todas) else p["depois"]
            a0, a1 = ws[0]["ini"], ws[-1]["fim"]
            fala_ini, fala_fim = ini + antes, ini + antes + (a1 - a0)
            fim = fala_fim + depois
            if i0 == 0:                          # o arquivo da fala entra uma vez só, no 1º pedaço
                fala_ev = [(p["fala"], round(ini + antes - todas[0]["ini"], 2))]
            f = TXT[p["fala"]]
            texto = limpo(f["texto"]) if (i0, i1) == (0, len(todas)) else " ".join(w["t"] for w in ws)
            falas_prompt.append((fala_ini, fala_fim, p["quem"], emo(f["texto"]), texto))
            if i1 < len(todas):
                acao = (f"{p['acao']} speaks the first part of the line from {fala_ini:.2f} s to {fala_fim:.2f} s at the natural pace "
                        f"of {{AUD}}, every word complete, and keeps talking into the next shot; only {p['quem']}'s lips move, "
                        f"everyone else listens with lips closed")
            else:
                verbo = "goes on with the same line" if i0 > 0 else "speaks the WHOLE line"
                acao = (f"{p['acao']} {verbo} from {fala_ini:.2f} s to {fala_fim:.2f} s at the natural pace of {{AUD}}, every "
                        f"word complete; {p['quem']}'s lips close at {fala_fim:.2f} s and the camera stays on {p['quem']} until "
                        f"{fim:.2f} s; only {p['quem']}'s lips move, everyone else listens with lips closed")
        else:
            fim = ini + p["dur"]
            acao = p["acao"]
        planos.append(dict(n=i, ini=round(ini, 2), fim=round(fim, 2), fala=[x for x, _ in fala_ev], fala_ini=[y for _, y in fala_ev],
                           som=p["som"], texto=f"[{ini:.1f}-{fim:.1f}s] Shot {i}: {p['tipo']}. CAMERA: {p['cam']}. IN FRAME: "
                                                 f"{p['quadro']}. ACTION: {acao}"))
        tl = fim
    # o último plano termina num inteiro e o take tem 1 s a mais (lição: +2 s inventa plano)
    ult = planos[-1]
    novo_fim = math.ceil(ult["fim"] - 0.05)
    if novo_fim < ult["fim"]:
        novo_fim = math.ceil(ult["fim"])
    ult["texto"] = ult["texto"].replace(f"-{ult['fim']:.1f}s]", f"-{novo_fim:.1f}s]", 1)
    ult["fim"] = float(novo_fim)
    dur = int(novo_fim) + 1
    return planos, falas_prompt, dur


def prompt(t, planos, falas_prompt):
    chave = "REFERENCE KEY: " + " ".join(f"{{EL:{e}}} = {EL[e][0]} ({EL[e][2]})." for e in t["elementos"]) + " " + \
            " ".join(f"{{IMG:{i}}} = {IMG[i][1]}." for i in t["imagens"])
    if falas_prompt:
        linhas = " ".join(f'From {a:.2f} to {b:.2f} s {q} ({e}) says: "{x}".' for a, b, q, e, x in falas_prompt)
        audio = ("Production Audio: {AUD} is the exact dry un-scored Brazilian Portuguese boom-mic location recording of this scene "
                 "(raw dialogue and physical foley only, zero background music or musical score). " + linhas + " Lip-sync each line "
                 "strictly on its assigned speaker from the very first word, spoken smoothly once with natural jaw and lip "
                 "articulation; everyone else keeps lips softly closed with gentle micro-breathing. Vocal sounds happen strictly "
                 "where they occur in {AUD}.")
    else:
        audio = ("Production Audio: {AUD} is the exact dry un-scored location recording of this scene (physical foley and room tone "
                 "only, zero background music or musical score). Nobody speaks in this scene: every mouth stays closed.")
    livres = [p for p, s in zip(planos, t["planos"]) if s["livre"]]
    if livres:
        audio += " Exception: in shot " + ", ".join(str(p["n"]) for p in livres) + " only, the friends laugh out loud as heard in {AUD}."
    partes = [chave, audio, "Blocking: " + t["setmap"], LUZ[t["luz"]], VIVO]
    if t["luz"] in FIGURANTES:
        partes.append(FIGURANTES[t["luz"]] + (" " + FIGURANTES_TAKE[t["id"]] if t["id"] in FIGURANTES_TAKE else ""))
    if t["mulheres"]:
        partes.append(MULHERES)
    partes.append(f"A realistic Brazilian romantic comedy-drama scene in {len(planos)} shots with clean hard cuts:")
    partes += [p["texto"] for p in planos]
    partes += t["extra"]
    partes.append(FIM)
    return partes


# versão do nó no canvas (nó barrado ou refeito ganha id novo; a guia e os tempos continuam os do take)
VERSAO = {"h01": "h01c", "h02": "h02b", "h03": "h03b", "t06": "t06b"}
# h01: 20105 (moderação) com a mão do Henrique no joelho da Thaís -> h01b braço no encosto do sofá; 14/12 h01c/h02b/h03b: terraço com
# os convidados da festa (FIGURANTES), pedido do usuário; t06: cancelado pela geração manual do h01 -> t06b


# cena = linha horizontal do board (seedance/board.py)
CENA = {"h01": "HOOK festa", "h02": "HOOK festa", "h03": "HOOK festa", "t04": "CASA", "t05": "CLINICA", "t06": "CLINICA",
        "t07": "CAFE", "t08": "CAFE", "t09": "CAFE", "v01": "SEMANAS", "v02": "SEMANAS", "v03": "SEMANAS", "v04": "SEMANAS",
        "c01": "NOIVADO", "c02": "NOIVADO", "c03": "NOIVADO", "r01": "CTA", "r02": "CTA"}


def main():
    seqs, filme = [], []
    for t in TAKES:
        planos, fp, dur = construir(t)
        seqs.append({"id": VERSAO.get(t["id"], t["id"]), "cena": CENA.get(t["id"], ""), "titulo": t["titulo"], "duracao": dur, "elementos": t["elementos"], "imagens": t["imagens"],
                     "audio": f"../audio/guia/{t['id']}.wav", "prompt": prompt(t, planos, fp)})
        filme.append({"id": t["id"], "no": VERSAO.get(t["id"], t["id"]), "luz": t["luz"], "duracao": dur,
                      "planos": [{k: p[k] for k in ("n", "ini", "fim", "fala", "fala_ini", "som")} for p in planos]})
        print(f"{t['id']:4s} {dur:3d} s  {len(planos)} planos  {sum(len(x) for x in seqs[-1]['prompt']):6d} caracteres")
    plano = {
        "projeto": "COLE_O_ID_DO_SEU_CANVAS", "perfil": "principal", "proporcao": "9:16",
        "resolucoes": {"seedance_2.5_draft": "480p", "seedance_2.5_flash": "720p", "seedance_2.5": "720p"},
        "nome": "ia13-faciality", "modelo_padrao": "seedance_2.5", "falas_dir": "../audio/falas", "estilo_global": ESTILO,
        "elementos": {e: {"nome": f"{EL[e][0]} ({e})", "imagem": f"imagens/{EL[e][1]}.jpg", "auxiliares": [], "descricao": EL[e][2]}
                      for e in EL},
        "imagens": {i: IMG[i][0] for i in IMG}, "videos": {}, "sequencias": seqs,
    }
    (BASE / "seedance" / "takes.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
    (BASE / "ferramentas" / "filme_gerado.json").write_text(json.dumps(filme, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
