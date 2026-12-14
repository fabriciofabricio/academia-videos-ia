"""ia13 "A Cara de Todo Mundo": lotes de imagens do ChatGPT (retratos, fichas de 3 painéis, cenários vazios).
    python ia13/ferramentas/imagens_ia13.py          -> ia13/seedance/lote-r1.json, lote-r2.json, lote-r3.json
    python chatgpt/chatgpt.py lote ia13/seedance/lote-r1.json   (depois r2, depois r3)
r1: retratos dos principais + fichas diretas dos figurantes + cenários-base + objeto.
r2: CLARA_DEPOIS (edição do retrato da Clara) + cenários derivados (edição do base: mesma geometria, outra hora/decoração).
r3: fichas de 3 painéis dos principais, cada uma a partir do retrato aprovado.
"""
import json
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "seedance"

REAL_FICHA = (
    "ART STYLE (most important): an ULTRA-PHOTOREALISTIC studio portrait photograph of a real Brazilian person, shot on a "
    "full-frame camera with an 85 mm lens, soft even studio key light. Natural real skin texture with visible pores, fine "
    "lines, subtle peach fuzz, natural catchlights in the eyes, individual hair strands. Completely real candid photograph "
    "look, natural colours and subtle film grain."
)
FIM_RET = (
    "CHARACTER DESIGN PORTRAIT: chest-up portrait, face LARGE in the upper center, slight three-quarter turn toward the camera, "
    "natural expression with personality, plain warm light-grey seamless studio background. Pure clean portrait. Vertical 4:5."
)
# Look de comédia romântica dos anos 2000 (pedido do usuário): vai em todo cenário, para o Seedance copiar a luz.
LOOK = (   # 14/12: estética do vídeo de referência do usuário (base seedance/SaveClip...AQOhMLN1...mp4) + comédia romântica anos 2000
    "LOOK: a frame from a premium cinematic romance film: golden warm motivated practical light and backlight (lamps, candles, low "
    "sun) with glowing rim light on hair and shoulders and a soft atmospheric haze catching the light; warm amber-gold highlights "
    "against deep rich emerald-green and teal shadows, saturated jewel accents (burgundy, crimson, emerald, blush pink); very shallow "
    "depth of field like an 85mm f/1.4 prime with big creamy round bokeh of every light; foreground framing elements (leaves, "
    "railings, glass, bottles) building deep layers; early-2000s romantic-comedy warmth: Kodak Vision 500T 35mm film texture, gentle "
    "Pro-Mist halation bloom around highlights, fine visible film grain, soft natural vignette; real materials and real light sources."
)
REAL_LUGAR = (
    "ART STYLE (most important): a candid ULTRA-PHOTOREALISTIC film still of a real upper-middle-class Sao Paulo location, "
    "35 mm cinema lens, shallow depth of field, real materials (wood, fabric, marble, glass, brass)."
)
FIM_LUGAR = (
    "ENVIRONMENT REFERENCE: completely EMPTY of people, nobody in frame. Pure clean scene without signs, logos or readable text. "
    "Vertical 9:16, eye-level camera, the entire layout clear and readable."
)
FIM_LUGAR_CHEIO = (
    "ENVIRONMENT REFERENCE: the small hero table by the window in the foreground stays EMPTY with its two chairs free; the rest of "
    "the place has a few anonymous background customers and a barista, all softly blurred, none looking at the camera. No signs, "
    "logos or readable text. Vertical 9:16, eye-level camera, the entire layout clear and readable."
)
FEMININA = ("EXTREMELY FEMININE, delicate and soft-featured, unmistakably a young natural-born woman: small soft V-shaped jawline, "
            "small rounded chin, small refined button nose, big bright doe eyes with long natural lashes, slender graceful neck, "
            "narrow delicate shoulders, slim waist, petite soft frame")
# O "rosto de harmonização" (o mesmo molde em todas: é a piada e a crítica do filme). Bonitas, mas iguais e artificiais.
HARMONIZADA = ("her face is clearly 'harmonized' by aesthetic procedures, the same trendy template face: very full over-filled glossy "
               "lips with a sharp defined lip border, high round puffy filled cheekbones, a sharply pointed filled chin, a slim "
               "contoured jaw, a perfectly smooth shiny motionless forehead, laminated brushed-up brows, heavy lash extensions, "
               "full glam makeup; still beautiful, but artificial and doll-like")

CLARA = ("CLARA, a 25-year-old light-olive-skinned Brazilian woman, " + FEMININA + ", a beautiful girl-next-door with soft natural lips, gentle "
         "hazel-brown eyes and a natural unaltered face, clearly pretty underneath, BUT right now unpolished and discouraged: plain "
         "slightly dull skin with only faint soft shadows under the eyes, no makeup at all, naturally thick untamed unshaped eyebrows, "
         "long flat shapeless light-brown hair with some frizz pulled back in a limp low ponytail, slightly slouched shoulders, a shy "
         "sad unsure expression; healthy, relatable and attractive, not sick")
CLARA_DEPOIS_EDIT = (
    "THE EXACT SAME 25-year-old woman as image 1: keep her exact face, bone structure, eyes, nose, natural lips, skin tone and "
    "identity IDENTICAL (no procedures, nothing added to the face). Change ONLY her care and styling, as after following an expert "
    "personal plan: a new long face-framing layered haircut with soft wispy curtain bangs that open her face, glossy healthy "
    "light-brown hair with natural volume and soft waves; softly shaped and groomed eyebrows that follow her eyes; luminous, even, "
    "radiant glowing skin with real pores and a healthy dewy sheen, rested bright sparkling eyes with ZERO under-eye shadows (the "
    "under-eye area clear and luminous), soft natural makeup with rosy cheeks, mascara and a rosy lip tint; upright confident "
    "posture, chin up, a warm self-assured smile; she looks stunning, like the star of a romantic comedy, and still unmistakably "
    "the same woman with the same natural features. Same light-grey studio background.\n" + REAL_FICHA + "\n" + FIM_RET)

PRINCIPAIS = {
    "CLARA_ANTES": CLARA,
    "THAIS": ("THAIS, a 25-year-old tanned Brazilian woman, " + FEMININA + ", very long sleek platinum-blonde straight hair, " + HARMONIZADA +
              ", a confident spoiled smirk"),
    "PALOMA": ("PALOMA, a 24-year-old fair-skinned Brazilian woman, " + FEMININA + ", jet-black sleek straight hair in a high glossy "
               "ponytail, " + HARMONIZADA + ", a gossipy giggling expression"),
    "REBECA": ("REBECA, a 24-year-old light-skinned Brazilian woman with a few freckles, " + FEMININA + ", long voluminous copper-red "
               "curly hair, " + HARMONIZADA + ", a sarcastic deadpan half-smile"),
    "KELLY": ("DRA. KELLY, a 25-year-old Brazilian aesthetic doctor, " + FEMININA + ", warm honey-blonde balayage hair in long glossy "
              "blow-dried waves, " + HARMONIZADA + "; her forehead is so frozen that her eyebrows never move when she smiles, a bright "
              "salesy smile"),
    "LIVIA": ("LIVIA, a 25-year-old Afro-Brazilian woman with deep brown skin, " + FEMININA + ", a gorgeous NATURAL unaltered face: soft "
              "natural full lips, natural high cheekbones, beautifully groomed natural brows that frame her eyes, glowing healthy even "
              "skin with real pores, voluminous natural dark curly hair with defined coils, minimal fresh makeup, a calm witty warm smile"),
    "HENRIQUE": ("HENRIQUE, a 28-year-old white Brazilian man, handsome in a smug way: slicked-back dark-blond hair, clean-shaven smooth "
                 "face, light-grey eyes, a lazy arrogant smirk, gym-fit"),
    "RODRIGO": ("RODRIGO, a 29-year-old brown-skinned Brazilian man, very handsome and kind: short dark curly hair, neat short black "
                "beard, warm dark-brown eyes, a gentle charming smile with dimples, tall and athletic"),
}

ROUPAS = {   # ficha (código F_...) -> (retrato base, roupa)
    "CLA_FESTA": ("CLARA_ANTES", "a plain dull dusty-beige ribbed-knit fitted mini dress (upper-thigh) with thin straps, flat tan sandals, "
                  "a small brown cross-body bag, no jewelry; hair in the limp low ponytail"),
    "CLA_CASA": ("CLARA_ANTES", "an oversized faded grey cotton sleep T-shirt and short grey cotton pajama shorts, barefoot; hair in a "
                 "messy low bun"),
    "CLA_DIA": ("CLARA_ANTES", "a plain white cotton T-shirt tucked into a light-blue denim mini skirt, white sneakers, a canvas tote "
                "bag over one shoulder; hair in the limp low ponytail"),
    "CLA_SALAO": ("CLARA_DEPOIS", "a black nylon hairdresser cape fastened snugly around her NECK, covering her body down to the knees, "
                  "her whole head, face and new hair fully visible above its collar, bare legs and white sneakers below"),
    "CLA_CASA2": ("CLARA_DEPOIS", "a silky blush-pink satin pajama set: thin-strap camisole and short shorts, barefoot; hair loose"),
    "CLA_LIVRARIA": ("CLARA_DEPOIS", "a butter-yellow cotton sundress mini (upper-thigh) with thin straps and a square neckline, a thin "
                     "gold necklace, white strappy low heels, a small woven straw shoulder bag; hair loose"),
    "CLA_NOIVADO": ("CLARA_DEPOIS", "an emerald-green satin slip mini dress (upper-thigh) with thin straps and a soft cowl neckline "
                    "showing a hint of cleavage, delicate gold drop earrings, strappy gold high-heeled sandals, a tiny gold clutch; "
                    "hair loose and glossy"),
    "CLA_CTA": ("CLARA_DEPOIS", "a short white linen mini dress (upper-thigh) under an open cream tailored blazer, gold hoop earrings, "
                "nude heeled sandals; hair loose"),
    "THA_FESTA": ("THAIS", "a hot-pink satin corset mini dress (upper-thigh) with a plunging sweetheart neckline, a sparkly silver "
                  "'birthday girl' tiara headband, silver high-heeled sandals, a solitaire diamond ring on her left ring finger"),
    "THA_NOIVADO": ("THAIS", "a white lace fitted mini dress (upper-thigh) with long sheer sleeves, pearl drop earrings, white "
                    "high-heeled sandals, a solitaire diamond ring on her left ring finger"),
    "PAL_FESTA": ("PALOMA", "a silver sequin mini dress (upper-thigh) with thin straps, black strappy high heels"),
    "PAL_NOIVADO": ("PALOMA", "a lilac satin mini dress (upper-thigh) with a halter neckline, silver strappy high heels"),
    "REB_FESTA": ("REBECA", "a white satin corset top and a black leather mini skirt (upper-thigh), black ankle-strap heels"),
    "REB_NOIVADO": ("REBECA", "a champagne-gold satin mini dress (upper-thigh) with a one-shoulder neckline, gold strappy heels"),
    "KEL_CLINICA": ("KELLY", "a crisp white doctor's lab coat worn open over a fitted baby-pink mini dress (upper-thigh), nude high "
                    "heels, a gold pen in the coat pocket"),
    "KEL_NOIVADO": ("KELLY", "a red satin mini dress (upper-thigh) with a sweetheart neckline, red strappy high heels"),
    "LIV": ("LIVIA", "an open camel trench coat over a fitted white ribbed mini dress (upper-thigh), tan knee-high boots, gold hoops, "
            "a tan leather shoulder bag"),
    "HEN_FESTA": ("HENRIQUE", "a white linen button-down shirt with the collar open and sleeves rolled up, slim beige trousers, brown "
                  "leather loafers, a steel watch"),
    "HEN_NOIVADO": ("HENRIQUE", "a light-grey slim suit with a white shirt open at the collar, no tie, white leather sneakers"),
    "ROD_LIVRARIA": ("RODRIGO", "a light-blue oxford button-down shirt with rolled sleeves, khaki chinos, brown leather boots"),
    "ROD_NOIVADO": ("RODRIGO", "a fitted navy-blue suit with a crisp white shirt open at the collar, no tie, brown leather shoes"),
}

FIGURANTES = {   # ficha direta de 3 painéis
    "FIG_BARMAN": ("a 30-year-old Brazilian bartender, short dark fade haircut, neat mustache, friendly professional face",
                   "a black short-sleeve button-up bartender shirt, a black waist apron, black trousers"),
    "FIG_CLONE1": ("a 24-year-old Brazilian woman, patient at an aesthetic clinic, " + FEMININA + ", long dark-brown straight hair, " +
                   HARMONIZADA, "a black fitted mini dress and nude heels, a small quilted black handbag"),
    "FIG_CLONE2": ("a 24-year-old Brazilian woman, patient at an aesthetic clinic, " + FEMININA + ", short golden-blonde bob, " +
                   HARMONIZADA, "a pastel-blue tweed mini skirt suit and white heels"),
    "FIG_RECEP": ("a 23-year-old Brazilian clinic receptionist, " + FEMININA + ", chestnut hair in a sleek low bun, " + HARMONIZADA,
                  "a fitted blush-pink uniform mini dress with short sleeves, nude heels"),
    "FIG_JUNINHO": ("JUNINHO, a 32-year-old flamboyant Brazilian hairdresser, short bleached platinum quiff, thin dark mustache, "
                    "tanned skin, expressive playful face, a small earring",
                    "a fitted black T-shirt, black skinny jeans, a black leather tool belt with combs and scissors, a fine-line "
                    "tattoo on his forearm"),
    "FIG_FOTO": ("a 35-year-old Brazilian party photographer, shaggy dark hair, short stubble, energetic friendly face",
                 "a black T-shirt, black jeans, a professional black DSLR camera with a flash unit on a strap around his neck"),
    "FIG_BARISTA": ("a 23-year-old Brazilian barista, " + FEMININA + ", dark wavy hair in a messy bun, friendly natural face",
                    "a cream linen shirt with rolled sleeves and a sage-green apron"),
}

CENARIOS = {
    "TERRACO": (
        "A chic rooftop lounge bar in Sao Paulo on a warm Saturday NIGHT, set up for a 25th birthday. Camera at standing eye height "
        "on the open terrace side, looking back toward the bar. FOREGROUND/MIDDLE: a long low cream boucle lounge sofa facing the "
        "camera, wide enough for four people, with a low white marble coffee table in front of it holding a small white birthday "
        "cake with two lit candles, gin and tonic glasses, a bucket of ice and a few pink balloons tied to the sofa's LEFT arm. "
        "BEHIND the sofa: a few meters of open wooden-deck walkway, then the long bar counter running across the background with "
        "warm backlit amber bottle shelves and a soft pink glow, three brass bar stools; at the far LEFT of the background the "
        "brushed-brass doors of the rooftop elevator. OVERHEAD: zig-zag strings of warm Edison bulb fairy lights; potted olive trees "
        "at the sides; on the RIGHT edge a glass railing with the twinkling Sao Paulo skyline and the purple-blue night sky beyond. "
        "The wooden deck is still wet from an earlier evening shower and mirrors the fairy lights and the pink bar glow in long golden reflections; a light haze hangs in the air catching the light; the leaves of an olive tree frame the top-left corner in the soft foreground. It is not raining now. Warm practical light only: fairy lights, candles and the bar glow, big soft bokeh everywhere."),
    "QUARTO_NOITE": (
        "A small cozy young woman's bedroom in a Sao Paulo apartment at 2 a.m.: a double bed against the wall with a rumpled white "
        "duvet and a few pillows, camera at the foot of the bed at sitting height pointing at the headboard; a wooden nightstand on "
        "the RIGHT with a small lamp switched OFF, a glass of water and a phone charger; on the LEFT a window with sheer curtains and "
        "cold blue city night light coming in; fairy-light photo garland with polaroids above the headboard (switched off). Very dark, "
        "lit only by the cold blue city glow and a warm amber streetlamp glow through the curtain; beads of rain on the window glass throw tiny dappled shadows on the duvet; moody."),
    "CLINICA_ESPERA": (
        "The waiting room of a luxury aesthetic clinic in Sao Paulo, bright DAYTIME: everything blush pink, white and gold. Camera at "
        "sitting height at the LEFT row of chairs looking across the room. Along the LEFT wall (foreground) a row of blush-pink velvet "
        "armchairs; across the room along the RIGHT wall another row of identical blush-pink velvet armchairs facing them; at the "
        "CENTER BACK a white marble reception desk with a gold edge and a big vase of white orchids; at the BACK RIGHT a closed white "
        "lacquered door to the doctor's office with a gold handle. Glossy white floor, round mirror-gold frames with abstract art, soft "
        "COOL sterile pink-white daylight from a skylight (the only cold-toned place of the film), a little too perfect and artificial, like a showroom."),
    "CLINICA_CONSULT": (
        "The consultation office of a luxury aesthetic doctor in Sao Paulo, DAYTIME: a glossy white desk in the middle with a closed "
        "white laptop and a white tablet lying on it, one white leather chair for the doctor BEHIND the desk (right side) and one "
        "blush-pink velvet chair for the patient in FRONT of the desk (left side), facing each other in profile from the camera; in "
        "the background a white reclining procedure chair under a ring light, glass shelves with serum boxes, and a big window with "
        "half-open white blinds throwing warm stripes of afternoon sunlight across the desk and the floor. Clean, glossy, a bit cold."),
    "CAFE": (
        "A charming small neighborhood cafe in Sao Paulo (Vila Madalena) on a sunny AFTERNOON, the camera inside by the window looking "
        "diagonally INTO the cafe: on the LEFT a big street window with low golden sunlight streaming in, visible light beams through the drifting steam of the espresso machine; by the window in the foreground "
        "a small round white marble table with TWO woven-rattan bistro chairs facing each other across it (one on the LEFT by the "
        "glass, one on the RIGHT); deeper inside on the RIGHT the wooden counter with a chrome espresso machine giving off steam, a "
        "glass pastry case, copper pendant lamps, hanging plants and chalk-free menu boards; a few other tables. Warm, cozy, alive."),
    "SALAO": (
        "A trendy hair salon in Sao Paulo in the afternoon, seen from the exact place of the big mirror: in the CENTER foreground an "
        "empty black leather styling chair facing the camera; behind it the salon: other styling stations with round bulb-framed "
        "mirrors, a pink velvet waiting sofa, shelves of hair products, a trolley with a round brush and a hair dryer, a big window "
        "with warm afternoon sun and potted palms, terrazzo floor with a few clippings of hair; a fine haze of hairspray glowing in the sunbeams. Warm, bright, glamorous."),
    "BANHEIRO_MANHA": (
        "A small pretty apartment bathroom in the MORNING seen from the exact place of the mirror above the sink: at the bottom of "
        "the frame the white marble sink counter with a glass bottle of serum, a pink jar of moisturizer and a small round tray; "
        "behind, the bathroom: soft pink tiles, a frosted window on the RIGHT with bright soft morning sunlight pouring in through a little lingering shower steam in visible beams, a "
        "green plant on the windowsill, a fluffy white towel on a gold hook, a glass shower on the LEFT. Fresh, airy, glowing."),
    "LIVRARIA": (
        "A cozy independent bookstore in Sao Paulo in the late AFTERNOON: a narrow aisle between two tall dark-wood bookshelves "
        "packed with books going away from the camera, a rolling library ladder on the LEFT shelf, warm green banker's lamps, a big "
        "window at the far end with golden sunlight streaming in and visible dust motes floating in the sunbeams, a worn persian rug "
        "on the wooden floor. Romantic and warm, like a scene from a 2000s romantic comedy."),
    "RUA": (
        "A beautiful tree-lined street in the Jardins neighborhood of Sao Paulo at GOLDEN HOUR: a wide clean sidewalk with Portuguese "
        "black-and-white stone paving going away from the camera, big tipuana trees with dappled golden sunlight through the leaves, "
        "charming cafe tables and flower pots along the shop fronts on the LEFT, parked cars and the street on the RIGHT, warm low sun "
        "flaring at the end of the street."),
}
CENARIOS_DERIVADOS = {   # edição do base: mesma geometria
    "TERRACO_NOIVADO": ("TERRACO",
        "Keep this EXACT same rooftop lounge, same camera position, same sofa, table, bar, elevator doors, fairy lights, olive trees and "
        "skyline, same NIGHT. Change ONLY the decoration: it is now an elegant engagement party: a lush arch of white roses and "
        "baby's breath standing behind the sofa area, dozens of small candles in glass holders on the table and along the bar, a "
        "small champagne-coupe tower on the marble table instead of the cake, white balloons instead of pink, extra fairy lights. "
        "Still completely EMPTY of people. No signs, no letters, no readable text."),
    "QUARTO_MANHA": ("QUARTO_NOITE",
        "Keep this EXACT same bedroom, same camera position, same bed, nightstand, window and polaroid garland. Change ONLY the time: "
        "bright fresh MORNING, warm sunlight streaming through the sheer curtains on the LEFT and falling across the bed in soft "
        "golden patches, the duvet neatly pulled up, the room clean and tidy. Still completely EMPTY of people."),
}

# 14/12 (pedido do usuário): lugar social NUNCA vazio. O cenário-base vazio virou cenário quase vazio no vídeo (terraço do
# hook só com os 4 no sofá). Edição do base (mesma geometria) com figurantes nas áreas de fundo; os lugares e caminhos dos
# protagonistas ficam livres.
GENTE = ("All extras are Brazilian, 22 to 30, attractive and stylish, the women in short dresses; each one busy with a natural "
         "action of their own, none looking at the camera, all a little soft in the depth of field. ")
CENARIOS_VIVOS = {
    "TERRACO_FESTA": ("TERRACO",
        "Keep this EXACT same rooftop lounge, same camera position, same NIGHT light, same sofa, marble table with the cake, pink "
        "balloons, bar counter, elevator doors, fairy lights, olive trees and skyline. ADD ONLY the other guests of the 25th "
        "birthday party, about 14 people, in the BACKGROUND and at the SIDES: at the bar, the bartender in black working BEHIND the "
        "counter and five guests on and around the brass stools on the RIGHT half of the counter (two young women taking a selfie "
        "together, a guy leaning on the counter with a drink, a couple toasting); by the glass railing on the RIGHT, a group of four "
        "friends laughing with cocktails, one girl dancing a little with her arms up; near the olive tree on the LEFT, two girls "
        "chatting with drinks; a waiter in black crossing at the back with a round tray of pink drinks. " + GENTE +
        "The cream sofa and the marble table in the foreground stay EMPTY, the wooden walkway right behind the sofa stays clear, "
        "and the path to the elevator doors on the far LEFT stays clear. No signs, no letters, no readable text."),
    "TERRACO_NOIVADO_FESTA": ("TERRACO_NOIVADO",
        "Keep this EXACT same decorated rooftop, same camera position, same NIGHT light, same sofa, white rose arch, marble table "
        "with candles and the champagne tower, bar, elevator doors, fairy lights and skyline. ADD ONLY the elegant guests of the "
        "engagement party, about 16 people, in the BACKGROUND and at the SIDES: the bartender in black BEHIND the counter and guests "
        "with champagne coupes along the bar; a jazz guitarist sitting on a stool near the olive tree on the LEFT playing; small "
        "groups of guests in cocktail dresses and light suits chatting and laughing around tall cocktail tables by the glass railing "
        "on the RIGHT; two waiters in white jackets carrying silver trays of champagne at the back; a girl filming the party on her "
        "phone. " + GENTE + "The sofa, the marble table and the space in front of them stay EMPTY and free, and the path to the "
        "elevator doors on the far LEFT stays clear. No signs, no letters, no readable text."),
    "CAFE_VIVO": ("CAFE",
        "Keep this EXACT same cafe, same camera position, same sunny afternoon light, same window, same small marble table and its "
        "two rattan chairs in the foreground. ADD ONLY more everyday life in the BACKGROUND: the barista BEHIND the counter pulling "
        "an espresso and a second barista handing a cup over the counter; three customers in a short line at the counter, one "
        "looking at the pastry case; every other table occupied (a girl typing on a laptop, two friends laughing over cake, a guy "
        "reading with headphones); a waitress carrying two cups between the tables. " + GENTE + "The small hero table by the "
        "window and its two chairs stay EMPTY and free. No signs, no letters, no readable text."),
    "SALAO_VIVO": ("SALAO",
        "Keep this EXACT same hair salon, same camera position from the mirror, same afternoon sun, same black styling chair in the "
        "center foreground. ADD ONLY the salon's life in the BACKGROUND: at the next styling station a stylist blow-drying a client's "
        "long hair with a round brush; a client with foils in her hair reading a magazine on the pink velvet sofa; an assistant "
        "sweeping hair clippings on the terrazzo floor; a manicurist doing a client's nails by the window. " + GENTE + "The black "
        "styling chair in the center and the space right behind it stay EMPTY and free. No signs, no letters, no readable text."),
    "LIVRARIA_VIVO": ("LIVRARIA",
        "Keep this EXACT same bookstore aisle, same camera position, same golden late-afternoon sunbeams and dust, same shelves, "
        "ladder, lamps and rug. ADD ONLY a few quiet customers FAR BACK, near the sunny window at the end of the aisle and in the "
        "cross aisle beyond it: a girl reading on the floor with her back against a shelf, a guy browsing a top shelf, a bookseller "
        "carrying a stack of books across the far end. " + GENTE + "The front and the middle of the aisle stay EMPTY and free. "
        "No signs, no letters, no readable text."),
    "RUA_VIVO": ("RUA",
        "Keep this EXACT same tree-lined Jardins street, same camera position, same golden-hour sun flare, same Portuguese stone "
        "sidewalk, trees, shop fronts and parked cars. ADD ONLY the street's life: people at the cafe tables on the LEFT having "
        "coffee and wine, a girl walking a small dog further down the sidewalk, a couple window-shopping at a shop front, a cyclist "
        "on the street on the RIGHT, a few passers-by far down the sidewalk. " + GENTE + "The middle of the sidewalk close to the "
        "camera stays EMPTY and free. No signs, no letters, no readable text."),
}

OBJETOS = {
    "OBJ_DRINK": ("OBJECT REFERENCE: a tall elegant highball glass of pink gin tonic with ice, a slice of grapefruit and a sprig of "
                  "rosemary, with ONE lit golden sparkler candle stuck in it spraying bright sparks; photographed alone on a plain "
                  "warm light-grey seamless background, soft studio light. Ultra-photorealistic product photo. Vertical 9:16."),
}


def ficha(prompt_quem, roupa, com_anexo=True):
    cab = ("The person in image 1 is the approved character: keep their exact face, bone structure, age, skin tone, hair and "
           "photorealistic style IDENTICAL.\n") if com_anexo else ""
    return (
        f"{cab}Create a CHARACTER REFERENCE SHEET{'' if com_anexo else ' of ' + prompt_quem}: one wide horizontal image with THREE "
        "panels side by side on a plain warm light-grey seamless studio background, same soft even studio light across all three panels:\n"
        "- PANEL 1 (left): close-up portrait of the FACE, facing the camera, calm relaxed expression, sharp natural skin texture with "
        "visible pores.\n"
        "- PANEL 2 (middle): FULL BODY from the FRONT, standing straight with relaxed arms, from collar down to shoes, CROPPED AT THE "
        "NECK (head and face omitted above the collar).\n"
        "- PANEL 3 (right): FULL BODY from the BACK, head to shoes (back of the head and hair visible, standing straight).\n"
        "The face appears ONLY ONCE, in panel 1. Exact same outfit in panels 2 and 3, ultra-photorealistic Brazilian casting "
        f"photography, natural realistic proportions.\nOUTFIT: {roupa}.\nPure clean studio reference sheet. Horizontal 16:9."
    )


def salvar(nome, ims):
    lote = {"nome": f"ia13-{nome}", "saida": "imagens", "formato": "9:16", "conversa_por_imagem": True, "modelo": "",
            "pausa_s": [6, 14], "chats": [{"nome": nome, "anexos": [], "contexto": "", "imagens": ims}]}
    (SEED / f"lote-{nome}.json").write_text(json.dumps(lote, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"lote-{nome}.json: {len(ims)} imagens")


def main():
    r1 = [{"codigo": c, "anexos": [], "formato": "4:5", "prompt": f"Character {d}.\n{REAL_FICHA}\n{FIM_RET}"} for c, d in PRINCIPAIS.items()]
    r1 += [{"codigo": f"F_{c}", "anexos": [], "formato": "16:9", "prompt": ficha(d, r, False)} for c, (d, r) in FIGURANTES.items()]
    r1 += [{"codigo": c, "anexos": [], "formato": "9:16", "prompt": f"{d}\n{REAL_LUGAR}\n{LOOK}\n{FIM_LUGAR_CHEIO if c == 'CAFE' else FIM_LUGAR}"}
           for c, d in CENARIOS.items()]
    r1 += [{"codigo": c, "anexos": [], "formato": "9:16", "prompt": d} for c, d in OBJETOS.items()]
    salvar("r1", r1)
    r2 = [{"codigo": "CLARA_DEPOIS", "anexos": ["CLARA_ANTES"], "formato": "4:5", "prompt": CLARA_DEPOIS_EDIT}]
    r2 += [{"codigo": c, "anexos": [b], "formato": "9:16", "prompt": f"{d}\n{REAL_LUGAR}\n{LOOK}"} for c, (b, d) in CENARIOS_DERIVADOS.items()]
    salvar("r2", r2)
    r3 = [{"codigo": f"F_{c}", "anexos": [b], "formato": "16:9", "prompt": ficha(b, r)} for c, (b, r) in ROUPAS.items()]
    salvar("r3", r3)
    r4 = [{"codigo": c, "anexos": [b], "formato": "9:16", "prompt": f"{d}\n{REAL_LUGAR}\n{LOOK}"} for c, (b, d) in CENARIOS_VIVOS.items()]
    salvar("r4", r4)


if __name__ == "__main__":
    main()
