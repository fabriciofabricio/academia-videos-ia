"""ia11 no estilo Up (06/12): plano do Seedance por REFERÊNCIA (fichas + cenário, sem quadro inicial), prompt de animador,
vários planos curtos numa geração. Receita: receitas/seedance-excelencia.md §6. Formato aprovado no u02c (06/12):
camisa encharcada + vapor verde CONTÍNUO saindo só dos sovacos (baforada = "peido pelo sovaco", reprovado).
    python projetos/<nome>/ferramentas/plano_takes.py  -> projetos/<nome>/seedance/takes.json
    python seedance/dreamina.py preparar projetos/<nome>/seedance/takes.json --ids u01,u03
    python projetos/<nome>/ferramentas/fila.py u01 u03 ...   (gera um por vez: site -> espera -> baixa -> confere)
O u02c (t02 aprovado) foi gerado pela versão anterior deste arquivo: ia11/ferramentas/_plano_up_u02c.py.
"""
import json
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "seedance"
base = json.loads((SEED / "sequencias.json").read_text(encoding="utf-8"))

ELEMENTOS = {
    "U_LUC": ("LUCAS", "F_LUC", "Lucas, 28, tall skinny noodle-like caricature, oval head a bit too big, big round worried "
              "brown eyes, long nose, ears that stick out, messy dark-brown wavy tuft, light stubble; light sky-blue "
              "button-up shirt, navy chinos, lanyard with a blank badge"),
    "U_LUA": ("LUCAS", "F_LUA", "Lucas at home, same caricature; heather-grey t-shirt, navy shorts, blue flip-flops"),
    # 06/12: Bia v2 (padrão de beleza, pedido do usuário); código novo para o Dreamina não reaproveitar o elemento da v1
    "U_BI2": ("BIA", "F_BIA", "Bia, 26, a beautiful stylised leading lady: slim elegant hourglass figure, heart-shaped "
              "face, big almond honey-hazel eyes with long lashes, full rosy lips, long glossy wavy copper-chestnut hair; "
              "fitted mustard-yellow silk blouse, high-waisted cream trousers, gold hoops"),
    "U_CAI": ("CAIO", "F_CAI", "Caio, 33, Lucas's brother, square block head, full dark beard, buzz cut, broad triangle "
              "torso; olive-green jacket over a white t-shirt, dark jeans"),
    "U_REG": ("REGINA", "F_REG", "Regina, 50, the manager, tall narrow rectangle, long rectangular face, pointed nose, "
              "silver helmet hair, huge red rectangular glasses; boxy grey blazer"),
}
NOMES = {"U_LUC": "LUCAS", "U_LUA": "LUCAS", "U_BI2": "BIA", "U_CAI": "CAIO", "U_REG": "REGINA"}

IMAGENS = {"U_BANH": "BANH", "U_OPEN": "OPEN", "U_REUN": "REUN", "U_APTO": "APTO", "U_APBH": "APBH", "U_ELEV": "ELEV",
           "U_RUA": "RUA", "U_PROD": "PROD", "U_DEO": "DEO", "U_DEO_ABERTO": "DEO_ABERTO", "U_MANCHA": "MANCHA5"}
DESC_IMG = {
    "U_BANH": "the office restroom (sea-green tiles, sink with a wide mirror, the wooden MAIN ENTRANCE door on the left wall, empty stalls with open doors)",
    "U_OPEN": "the open-plan office",
    "U_REUN": "the glass-walled meeting room (long white table, wall TV at the left end, switched on, showing a colourful chart)",
    "U_APTO": "Lucas's small apartment living room (front door half open on the left, blue sofa, bookshelf, open kitchen)",
    "U_APBH": "Lucas's apartment bathroom (white tiles, mirror, a glass shelf crowded with deodorants he tried)",
    "U_ELEV": "the office building's lift seen from the hallway through its open brushed-steel sliding doors",
    "U_RUA": "the street outside a restaurant at night, Lucas's car parked at the kerb",
    "U_PROD": "the hero shot: the real deodorant standing on a mossy stone with wet leaves and raindrops, a blurred forest behind",
    "U_DEO": "the deodorant stick (keep its shape, colours and label exactly)",
    "U_DEO_ABERTO": "the same deodorant stick with the cap off",
    "U_MANCHA": "Lucas's shirt with dark wet sweat patches ONLY in the armpits (the rest dry), the steady green stink vapour rising from his armpits",
}

ESTILO = (
    "3D animated feature film in the art style of Pixar's \"Up\" (2009): caricatured characters built from bold simple "
    "shapes, exactly as in their reference sheets; soft painterly surfaces, warm storybook palette, soft cinematic light "
    "with a warm rim light, shallow depth of field. Lively animator character acting: full-body cartoon acting with strong "
    "readable poses, crisp anticipation before every big move, squash and stretch, overshoot and settle, follow-through on "
    "hair, clothes and lanyard, secondary actions; snappy rhythmic cartoon timing between strong poses, short comic beats, "
    "brisk true-to-life 24 fps speed. The camera is operated like in an animated feature: it follows and frames silent "
    "action smoothly and settles rock-steady before anyone speaks. Every character keeps exactly the face, shape, proportions "
    "and outfit of their sheet. The set stays alive in every shot: characters touch and interact with story props while "
    "acting and speaking, the environment reacts physically to the comedy (props wobble, droop, flap, rattle), and something "
    "real in the background stays gently in motion (steam from cups, papers, blinds, oscillating fan, flickering screens, "
    "window breeze). Vertical 9:16 composition, clean borderless animation frame, pure visual storytelling. Dry un-scored "
    "on-set boom-mic production audio only: raw dialogue voices and realistic physical foley, natural room air between lines "
    "without any background music or musical score.")

_VAPOR = (
    "The bad smell is shown ONLY as a STEADY, gentle stream of thin translucent NEON-GREEN cartoon stink vapour that keeps "
    "EXHALING from his two soaked ARMPITS and rises slowly upwards in soft wavy wisps, like the steam rising from a hot cup "
    "of coffee, the SAME soft flow the whole time: never bursts, puffs, jets, blasts or clouds, nothing ever shoots out of "
    "him, never from his head, back, legs or whole body, never a green fog filling the room; the wisps rise a short way and "
    "fade.")
# 06/12 v3: suor SÓ nas axilas (a mancha até a barriga foi reprovada) -> MANCHA3
# 06/12 v5: mancha escura (MANCHA3) virou "camisa suja de merda" -> cor de PANO MOLHADO (MANCHA5)
FEDOR = ("SMELL: in EVERY shot Lucas's light-blue shirt has wet sweat patches ONLY IN THE ARMPITS, in the colour of wet "
         "cotton: just the shirt's own sky blue a little darker and glistening, never brown, olive, grey, black or "
         "dirty-looking; one oval patch the size of his hand centred in each armpit, a drop of sweat dripping from it now and then, "
         "exactly as in {IMG:U_MANCHA}; the rest of the shirt (chest, belly, sides, back) stays DRY and light blue; the "
         "patches are wet blue, never green. " + _VAPOR)
FEDOR_CASA = ("SMELL: at home, in EVERY shot, Lucas's heather-grey t-shirt has wet sweat patches ONLY IN THE ARMPITS, "
              "just the t-shirt's own grey a little darker like wet cotton, never brown or dirty-looking, one hand-sized oval patch in each armpit like the shirt in {IMG:U_MANCHA}; the rest of the t-shirt "
              "stays dry; the patches are wet grey, never green. " + _VAPOR)
LIMPO = ("NO SMELL ANY MORE: Lucas's shirt is completely DRY and CLEAN, no sweat stains at all, and there is NO green smoke "
         "or vapour anywhere in this scene.")

LIMPO2 = ("FRESH AND CLEAN NOW: Lucas's shirt is crisp, dry and spotless; the air in this scene is perfectly clear and "
          "fresh, with nothing coming out of him; his skin and fingers look completely normal and clean.")

LIPSYNC = ("Lip-sync each line strictly on its assigned speaker from the very first word, spoken smoothly once; everyone else "
           "keeps lips softly closed with gentle micro-breathing. Vocal sounds (sniffs, coughs, breaths, laughs) happen strictly "
           "where they occur in {AUD}. Actions land on their sounds.")
FIM = "After the last shot holds, keep subtle natural breathing and gentle ambient life until the very end."


def take(tid, titulo, dur, els, imgs, falas, regra, planos, extra="", cantado_beats=None, cena=""):
    """falas: [(ini, fim, QUEM, texto, nota)]; planos: [(ini, fim, texto)]; cantado_beats: [(ini, fim)] opcional.
    cena: a linha do board do Dreamina (seedance/board.py), ex. "HOOK banheiro"; vazio = 1ª letra do id."""
    chave = " ".join(f"{{EL:{e}}} = {NOMES[e]}." for e in els) + " " + " ".join(
        f"{{IMG:{i}}} = {DESC_IMG[i]}." for i in imgs)
    if cantado_beats:
        marcos = ", ".join(f"Beat {k + 1} ({a:.2f}-{b:.2f} s)" for k, (a, b) in enumerate(cantado_beats))
        som = ("Audio Track: {AUD} is the sung narrator soundtrack in Brazilian Portuguese. Characters on screen keep lips "
               "silent for singing (moving mouths only for breaths, surprise, or yawns). Hit each physical beat right on the "
               f"vocal phrasing of {{AUD}}: {marcos}.")
    elif falas:
        som = ("Production Audio: {AUD} is the exact dry un-scored Brazilian Portuguese boom-mic location recording of this "
               "scene (raw dialogue and physical foley only, zero background music or musical score). ") + " ".join(
            f"From {a:.1f} to {b:.1f} s {q}{(' ' + n) if n else ''} says: \"{t}\"." for a, b, q, t, n in falas) + " " + LIPSYNC
    else:
        som = ("Production Audio: {AUD} is the exact dry un-scored location recording of this scene (physical foley and "
               "room air only, zero background music or musical score): everyone keeps lips softly closed. Actions land on their sounds.")
    n = len(planos)
    corpo = [f"[{a:.1f}-{b:.1f}s] Shot {k + 1}: {t}" for k, (a, b, t) in enumerate(planos)]
    prompt = ["REFERENCE KEY: " + chave.strip(), som] + ([regra] if regra else []) + ([extra] if extra else []) + [
        f"A scene in {n} shots with clean hard cuts:" if n > 1 else "One single continuous shot:"] + corpo + [FIM]
    return {"id": tid, **({"cena": cena} if cena else {}), "titulo": titulo, "duracao": dur, "elementos": els, "imagens": imgs,
            "audio": f"../audio/guia/t{tid[1:3]}.wav", "prompt": prompt, "_planos": n}


SEQS = [
    # 06/12: u01b = u01 com a batida na PORTA DE ENTRADA do banheiro (no u01 batiam numa cabine, "aquela que tem gente dentro")
    # 06/12: u01e = u01d com os dedos DENTRO da axila (no u01d ele tocou o braço) e a porta dando "bumps" a cada batida
    take("u01f", "banheiro gancho v6", 13, ["U_LUC"], ["U_BANH", "U_MANCHA"],
         [(1.0, 4.8, "LUCAS", "Troquei de camisa duas vezes... e ainda tá fedendo.", "(muttering to himself)"),
          (8.6, 11.2, "BIA", "Lucas? A reunião já vai começar!", "(OFF-SCREEN, in the corridor outside the restroom's entrance door)")],
         FEDOR, [
             (0.0, 4.9, "medium close-up of LUCAS in the restroom mirror, the camera settled. He lifts one arm, stares at the dark wet "
              "patch in his armpit and drops the arm again; he mutters his line to his reflection "
              "with a miserable face, eyes rolling up to the ceiling, the green vapour rising steadily from his armpits."),
             (4.9, 6.4, "close-up from the side: he raises his RIGHT arm high above his head, fully exposing the dark wet "
              "ARMPIT; with his LEFT hand he digs two fingers deep INTO the hollow of the right armpit, right in the centre of "
              "the wet patch (not on the arm, not on the sleeve: inside the armpit), rubs, and pulls them out tinted NEON "
              "GREEN, a tiny thin wisp curling off the fingertips."),
             (6.4, 7.6, "close-up of his face: he sniffs the green fingers; his eyes cross and water, his head snaps back as "
              "if punched, his hair tuft bounces, his cheeks puff up holding a silent gag."),
             (7.6, 8.6, "insert of the restroom's closed MAIN ENTRANCE door (the grey door with the men's pictogram), seen "
              "from inside: on EACH of the three loud knocks heard in {AUD} the whole door visibly BUMPS and jolts in its "
              "frame, the push plate rattles and the door shudders, exactly in sync with each knock sound."),
             (8.6, 13.0, "medium shot of LUCAS by the sinks, the entrance door visible behind him: he jumps, spins towards the "
              "door in panic; BIA is never seen, her voice comes from the corridor outside that entrance door, and nobody on "
              "screen moves their lips while she talks; he frantically wipes the green fingers on his trousers and fans his "
              "armpits with both hands."),
         ], "Lucas is ALONE in the restroom: every toilet stall stands EMPTY with its door wide open, nobody is inside any "
            "stall and nobody knocks on a stall. The only door that is knocked on is the restroom's main entrance door "
            "from the corridor."),
    # 06/12: u02d = u02c aprovado (corredor) refeito com a camisa nova (suor só nas axilas, MANCHA5)
    take("u02d", "corredor v4", 14, ["U_LUC", "U_BI2", "U_REG"], ["U_OPEN", "U_REUN", "U_MANCHA"],
         [(6.2, 8.7, "BIA", "Trouxe teu café. Sem açúcar, né?", ""), (10.2, 11.8, "LUCAS", "Valeu...", "")],
         FEDOR, [
             (0.0, 2.4, "wide shot down the office aisle, the camera tracks backwards in front of Lucas. LUCAS walks towards "
              "us like a wind-up toy: elbows clamped to his ribs, shoulders jammed up to his ears, stiff straight legs taking "
              "quick tiny steps, his oversized head bobbing, eyes darting left and right; thin green stink vapour keeps "
              "rising steadily from his wet armpits and trails softly behind him in the air; colleagues at the desks he "
              "passes lean away from it, one rolls her chair back, one covers his mug."),
             (2.4, 3.6, "close-up on a desk as the faint trail of thin green stink vapour he left behind drifts slowly across "
              "it: a little potted succulent shrivels and flops over the rim of its pot in one rubbery cartoon droop, the "
              "pages of a desk calendar flap up one after another and a tiny desk fan coughs, slows down and sags forward."),
             (3.6, 5.2, "medium close-up of REGINA at her desk reading a report. The faint green vapour trail slowly drifts "
              "under her nose: she freezes, her nostrils flare, her huge red glasses slide down her pointed nose, her eyes "
              "water and cross, she whips the report up over her nose and kicks off with her feet, her rolling chair "
              "shooting backwards out of frame."),
             (5.2, 9.2, "over-the-shoulder from behind Lucas's shoulder, the camera settles on BIA at the glass door of the "
              "meeting room. She bumps the door open with her hip, juggling two paper coffee cups with lids, steam curling "
              "from them, and holds one out to Lucas with a big warm smile, tilting her head on the question while she "
              "speaks."),
             (9.2, 14.0, "medium close-up of LUCAS, the camera settled. Keeping his elbow welded to his ribs he reaches for "
              "the cup with only his forearm, like a T-rex; as the arm lifts a little, the green vapour rising from his wet "
              "armpit gets a bit thicker but keeps rising slowly and softly; the cup wobbles, coffee sloshes over the lid "
              "and splashes his cuff; he says his line with a huge stiff fake smile, then glances down at the splash and his "
              "smile freezes and twitches while one cartoon bead of sweat runs down his temple."),
         ]),
    take("u03c", "reunião gráfico v2", 13, ["U_REG", "U_LUC", "U_BI2"], ["U_REUN", "U_MANCHA"],
         [(1.0, 3.5, "REGINA", "Lucas, aponta aí no gráfico pra gente.", "")],
         FEDOR, [
             (0.0, 3.8, "medium shot through the glass wall, the camera drifts sideways and settles: REGINA at the left end of "
              "the table, next to the TV, taps the bright chart on the switched-on TV with her pen, her huge red glasses glinting, and says her line to "
              "Lucas; LUCAS sits in the middle of the window side with BIA on his right."),
             (3.8, 5.6, "medium close-up of LUCAS: he freezes, gulps, then with a big anticipation starts lifting his arm "
              "towards the TV; as the soaked armpit opens, the green vapour pouring from it gets thicker and rolls upwards, "
              "still slow and soft."),
             (5.6, 7.8, "same framing: he snaps the arm back down and welds his elbow to his ribs, pulls a pen from his "
              "pocket and points at the TV with only his forearm, like a T-rex, with a stiff sweaty fake smile."),
             (7.8, 10.2, "close-up of BIA on his right: the slow green wisp drifts over to her; her nose twitches, her eyes "
              "water, she blinks fast and presses her closed fist to her lips, cheeks puffed, holding her breath, then "
              "gives him a polite tight smile."),
             (10.2, 13.0, "medium shot of REGINA: she slowly lowers her glasses to the tip of her nose and stares over them, "
              "then quietly pushes her rolling chair a little further away from the table."),
         ], "Meeting room blocking, fixed for the whole scene: REGINA at the LEFT end near the TV, LUCAS in the middle of "
            "the window side, BIA on LUCAS's RIGHT. Screen positions never swap."),
    take("u04b", "mesa cadeira foge", 12, ["U_LUC", "U_BI2"], ["U_OPEN", "U_MANCHA"],
         [(1.0, 4.2, "BIA", "Olha, se a gente juntar as duas partes...", "(cheerful)"),
          (7.0, 7.8, "BIA", "Tá tudo bem?", "(worried)"),
          (8.4, 10.1, "LUCAS", "Tá! Tá ótimo!", "(far too loud)")],
         FEDOR, [
             (0.0, 4.6, "medium two-shot at Lucas's desk, the camera settled: BIA leans in right beside him, sets her laptop "
              "on his desk and says her line with a bright smile, her shoulder almost touching his; LUCAS sits rigid, elbows "
              "clamped to his ribs, only his eyes sliding sideways in panic, the green vapour rising from his armpits."),
             (4.6, 6.6, "low insert on the floor: the casters of his office chair roll away from her centimetre by "
              "centimetre, his feet pushing in tiny sneaky steps, a thin green wisp drifting down past the seat."),
             (6.6, 8.3, "close-up of BIA: her smile fades, her eyebrows knit, she turns to him and asks her line."),
             (8.3, 12.0, "medium close-up of LUCAS, now a whole arm's length away from her: he says his line far too loud "
              "with a giant fake grin and two thumbs up held tight against his chest, a bead of sweat runs down his temple, "
              "the green vapour keeps rising."),
         ]),
    # u05/u05b/u05c falharam no site (erro 20114, sem cobrar); suspeita: filtro com "ele estende a mão atrás dela".
    take("u05d", "espaço v3 (mais tarde)", 10, ["U_LUC", "U_BI2"], ["U_OPEN", "U_MANCHA"],
         [(1.4, 4.7, "BIA", "Deixei minha parte aqui. Achei que você preferia espaço.", "(cool, a little hurt)"),
          (6.3, 7.8, "LUCAS", "Não é nada disso...", "(softly, to himself)")],
         FEDOR, [
             (0.0, 5.0, "later the same afternoon, warm orange late-afternoon sun through the blinds with long soft shadows "
              "across the office, the camera settled: medium two-shot at Lucas's desk: LUCAS sits typing; BIA stands on the "
              "right holding a blue paper folder, sets it down on his desk with a polite but cool little smile and says her "
              "line, then turns and walks off to the right with her laptop under her arm."),
             (5.0, 6.2, "medium close-up of LUCAS: he opens his mouth as if to call her, glances down at the green vapour "
              "rising from his armpit, and closes his mouth again, his elbows pressed to his sides."),
             (6.2, 10.0, "close-up of LUCAS, the camera slowly pulls back revealing the empty desk chair beside him and the "
              "folder in front of him: he says his line softly to himself, his shoulders sinking, his big head drooping, "
              "the thin green vapour still rising; in the background colleagues keep working, a printer pushes out pages."),
         ]),
    take("u06c", "já tentei de tudo", 11, ["U_LUA"], ["U_APBH", "U_MANCHA"],
         [(7.6, 9.4, "LUCAS", "Já tentei de tudo...", "(defeated)")],
         FEDOR_CASA, [
             (0.0, 3.5, "medium shot seen in his bathroom mirror: LUCAS at home holds an enormous aerosol spray can with both "
              "hands like a fire extinguisher and sprays his armpit; a big white cloud of spray fills the frame, then the "
              "slow green vapour from his armpit swallows the white cloud, which shrinks and vanishes, and the green keeps "
              "rising calmly."),
             (3.5, 6.5, "top-down shot, the camera slowly turning: a pile of light-blue office shirts on the bathroom floor, "
              "each with the same wet armpit sweat patches as {IMG:U_MANCHA}, each letting a thin thread of green vapour rise; "
              "empty spray cans and roll-ons roll around them."),
             (6.5, 11.0, "low medium shot, the camera settled: LUCAS sits on the bathroom floor with his back against the "
              "tiles among the empty cans, knees up, face in his hands; he lifts his face and says his line, then lets his "
              "head fall back against the wall with a soft thunk."),
         ]),
    take("u07c", "irmão chega", 10, ["U_CAI", "U_LUA"], ["U_APTO", "U_MANCHA"],
         [(1.7, 3.9, "CAIO", "Cara, que cheiro é esse aqui?", ""),
          (4.6, 8.1, "LUCAS", "Sou eu, Caio. Ela nem chega mais perto de mim.", "(glum)")],
         FEDOR_CASA, [
             (0.0, 4.2, "the apartment door is already open; the camera comes in with CAIO as he steps inside holding a paper "
              "bag; he stops dead, his nose wrinkles, a thin green wisp drifts across his face, he waves it away with the "
              "bag and says his line, eyebrows high."),
             (4.2, 8.4, "reverse shot, the camera settled: LUCAS slumped on the blue sofa hugging a cushion, the green vapour "
              "rising from his armpits; he says his line glumly and buries his face in the cushion at the end."),
             (8.4, 10.0, "medium two-shot: CAIO drops onto the sofa next to him with a sympathetic little smile and pats his "
              "knee."),
         ]),
    take("u08c", "o desodorante", 13, ["U_CAI", "U_LUA"], ["U_APTO", "U_DEO", "U_MANCHA"],
         [(1.0, 3.1, "CAIO", "Eu já passei por isso. Usa esse aqui.", ""),
          (4.4, 6.0, "LUCAS", "Mais um desodorante?", "(suspicious)"),
          (6.7, 11.3, "CAIO", "Natural, sem alumínio. Segura vinte e quatro horas e não mancha a camisa.", "(calm, sure)")],
         FEDOR_CASA, [
             (0.0, 4.0, "medium two-shot on the sofa, CAIO on the left, LUCAS on the right, the camera settled: CAIO pulls "
              "the deodorant {IMG:U_DEO} out of his jacket pocket with a little magician's flourish, presses it into Lucas's "
              "hand and says his line."),
             (4.0, 6.3, "close-up of LUCAS holding the stick at arm's length, squinting suspiciously, turning it over, and "
              "saying his line; the thin green vapour still rises from his armpit."),
             (6.3, 11.6, "close-up of CAIO, a slow push-in: with a calm, confident half-smile he says his line, ticking off "
              "each point on his fingers."),
             (11.6, 13.0, "close-up of LUCAS looking down at the stick in his hand, a tiny hopeful smile appearing."),
         ], "The deodorant always keeps the exact shape, colours and label of {IMG:U_DEO}."),
    take("u09b", "o stick", 9, ["U_LUA"], ["U_APBH", "U_DEO_ABERTO"], [],
         "Freshness, never smoke: the green stink vapour dissolves at the start of shot 2 and never comes back. The "
         "freshness is shown only as a few small light-green leaves and tiny raindrops swirling in clean, bright, cool air; "
         "never smoke, never fog.", [
             (0.0, 3.0, "extreme close-up: the opened deodorant stick {IMG:U_DEO_ABERTO} glides smoothly under Lucas's "
              "lifted arm, his grey t-shirt sleeve pulled up."),
             (3.0, 9.0, "medium shot in the bathroom mirror, the camera slowly rising: the last thin green vapour around him "
              "fades away and disappears; small light-green leaves and tiny raindrops swirl through clean, bright, cool "
              "morning air around him; he breathes in deeply, his chest rising, and a half-smile spreads across his face."),
         ], "The deodorant keeps the exact shape, colours and label of {IMG:U_DEO_ABERTO}."),
    # u10b: apareceu mancha verde nos dedos no "teste" -> u10c sem citar a cor (citar "no green" puxa o verde)
    take("u10c", "o teste v2", 10, ["U_LUC"], ["U_BANH"],
         [(5.6, 8.0, "LUCAS", "Nada... Cheiro nenhum!", "(amazed, then thrilled)")],
         LIMPO2, [
             (0.0, 2.2, "end of the workday: a strong warm ORANGE late-afternoon sunbeam slants through the high window across "
              "the restroom tiles; medium close-up of LUCAS at the mirror: he lifts his right arm and swipes two fingers into "
              "his armpit, his light-blue shirt crisp, dry and spotless."),
             (2.2, 4.2, "extreme close-up of his two fingertips in the orange sunlight: plain pink skin, perfectly clean, the "
              "air around them crystal clear; he sniffs them carefully, then sniffs again."),
             (4.2, 5.4, "close-up of his face: his eyebrows climb in disbelief and he buries his nose straight into his "
              "armpit."),
             (5.4, 10.0, "medium close-up, the camera settled: he pops back up and says his line with a growing amazed grin, "
              "then pumps his fist in a little victory dance, the clear sunbeam glowing behind him."),
         ]),
    take("u11c", "apresentação v2", 14, ["U_LUC", "U_REG", "U_BI2"], ["U_REUN"],
         [(6.9, 9.2, "BIA", "Achei que você queria espaço.", "(half teasing)"),
          (9.6, 11.9, "LUCAS", "Nunca quis. Desculpa.", "(sincere)")],
         LIMPO, [
             (0.0, 2.4, "low-angle medium shot: LUCAS stands at the TV and raises his arm HIGH, pointing at the chart, "
              "confident, his shirt dry and clean."),
             (2.4, 3.8, "medium shot of REGINA at the left end of the table: she raises an eyebrow, sniffs the air, smells "
              "nothing, and gives a small impressed nod."),
             (3.8, 6.6, "medium shot: LUCAS walks back to the table; BIA is sitting one seat further away than before, so a "
              "clearly visible EMPTY chair stands between his chair and hers; he pushes the empty chair aside, rolls his own "
              "chair right up next to hers and sits down."),
             (6.6, 14.0, "two-shot close-up, BIA on his right, the camera settled: their knees touch; she turns to him and "
              "says her line; he looks into her eyes and answers his line; she smiles softly."),
         ], "Meeting room blocking: REGINA at the LEFT end near the TV; BIA sits on LUCAS's RIGHT. Screen positions never swap."),
    take("u12c", "elevador v2", 8, ["U_LUC", "U_BI2"], ["U_ELEV"],
         [(1.2, 4.2, "BIA", "Jantar hoje... ou é cedo demais?", "(a little shy)"),
          (4.8, 6.2, "LUCAS", "Eu ia adorar.", "(warm)")],
         LIMPO, [
             (0.0, 4.4, "medium two-shot seen from the hallway through the open lift doors, LUCAS and BIA standing side by "
              "side inside at the end of the workday, LUCAS with a brown leather messenger bag strapped across his chest and "
              "BIA with a small tan shoulder bag, the camera still: BIA turns sideways towards him, fiddling with her bag strap, and says her "
              "line."),
             (4.4, 6.6, "close-up of LUCAS: he says his line with a warm, slightly goofy smile, his cheeks blushing."),
             (6.6, 8.0, "back to the two-shot from the hallway: BIA bites her lip in a delighted smile and the brushed-steel "
              "doors slide shut in front of them."),
         ]),
    take("u13c", "abraço v2", 11, ["U_LUC", "U_BI2"], ["U_RUA"],
         [(6.4, 8.5, "BIA", "Hum... que cheiro bom.", "(eyes closed, softly)")],
         LIMPO, [
             (0.0, 4.0, "wide shot at night, a lateral tracking shot: LUCAS, his brown leather messenger bag across his chest, and BIA, her "
              "small tan shoulder bag on her shoulder, leave the restaurant laughing and walk side by side to his car under warm streetlights."),
             (4.0, 6.2, "medium shot by the car: she stops, turns and hugs him; he freezes in surprise with his arms out, "
              "then hugs her back; the camera arcs around them and settles."),
             (6.2, 11.0, "close-up of both: her cheek on his shoulder, she breathes in and says her line with her eyes "
              "closed, smiling; he smiles with his eyes closed."),
         ]),
    # VERSÃO ALTERNATIVA (06/12): final de comédia, um carro vem na direção do casal abraçado; corta no clarão (impacto só no som)
    take("u15a", "final alternativo: faróis", 6, ["U_LUC", "U_BI2"], ["U_RUA"], [],
         LIMPO2, [
             (0.0, 2.6, "wide shot at night on the same cobblestone street, the camera still: LUCAS and BIA stand hugging in "
              "the middle of the narrow street with their eyes closed, smiling, swaying a little, completely lost in the "
              "moment; far down the street behind them two round headlights appear and grow bigger and brighter, a small "
              "cartoon car speeding straight towards them, its engine getting louder."),
             (2.6, 4.4, "close-up of both faces cheek to cheek, the camera settled: at the horn blast their eyes pop wide open "
              "in a big cartoon double take, they turn their heads together towards the camera, their faces flooded by "
              "bright white headlight glare, pupils tiny, mouths dropping open in an O, hair blown back by the wind."),
             (4.4, 6.0, "point of view of the car: the two of them frozen in the glare, clutching each other like two "
              "startled cartoon characters; the headlight glare blooms until the whole frame turns pure white."),
         ], "Slapstick cartoon comedy in the spirit of a Pixar short, no injury and nothing violent is ever shown: the scene "
            "simply ends on the white glare."),
    take("u14b", "produto", 7, [], ["U_PROD", "U_DEO"], [],
         "No people. Freshness, never smoke: only light-green leaves and raindrops in clean bright air.", [
             (0.0, 7.0, "macro shot with a slow push-in on {IMG:U_PROD}: the deodorant stands upright on the mossy stone, "
              "raindrops sliding down the tube, small light-green leaves swirling down, soft morning light after the "
              "rain."),
         ], "The deodorant keeps the exact shape, colours and label of {IMG:U_DEO}."),
]


def main():
    plano = {k: base[k] for k in ("projeto", "perfil", "proporcao", "resolucoes")}
    plano["resolucoes"] = {**plano["resolucoes"], "seedance_2.5": "720p"}
    seqs = [{k: v for k, v in s.items() if k != "_planos"} for s in SEQS]
    plano.update({
        "nome": "ia11-up", "modelo_padrao": "seedance_2.5_draft", "falas_dir": "../audio/falas", "estilo_global": ESTILO,
        "elementos": {c: {"nome": f"{n} ({c})", "imagem": f"imagens_up/{f}.jpg", "auxiliares": [], "descricao": d}
                      for c, (n, f, d) in ELEMENTOS.items()},
        "imagens": {k: f"imagens_up/{v}.jpg" for k, v in IMAGENS.items()}, "videos": {}, "sequencias": seqs,
    })
    (SEED / "takes.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in SEQS:
        print(f"{s['id']}: {s['duracao']} s, {s['_planos']} planos, {len(ESTILO) + len(chr(10).join(s['prompt']))} caracteres")


if __name__ == "__main__":
    main()
