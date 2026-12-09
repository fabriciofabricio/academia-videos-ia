"""ia11 "Espaço" — fonte única do filme: takes, planos (tempo, câmera, ação, fala, som) e quadros-guia de cada plano.
Lido por quadros.py (lotes do ChatGPT), trilhas_guia.py (áudio de referência) e plano_seedance.py (sequencias.json).
Regras aplicadas (receitas/seedance-cli-e-contas.md §4.6/4.7): até 3 planos e ~15 s por take; 1ª fala >= 1,0 s depois do corte;
quem fala está parado, de frente, câmera assentada, quadro com a boca aberta; quadro b/c = EDIÇÃO do anterior; todo lugar
visível leva a ficha; nunca negar objeto; risada/tosse/fungada só se estiver na trilha-guia; take = último plano + 1 s.
"""

# ---------------------------------------------------------------- estilo
ESTILO = ("Stylized 3D animated feature film in the style of a Pixar movie, rendered with cinematic photography: 35/50/85/100 "
          "mm lenses, shallow depth of field, motivated practical light, soft bounce light, gentle film grain and slight halation "
          "on practical lights, 24 fps, true-to-life motion speed (never slow motion), expressive but grounded acting, natural "
          "blinking and breathing, consistent body proportions (heads never grow or shrink). A real camera operator: the camera "
          "reacts to the action and focus settles naturally. The bad smell is ALWAYS shown as a bold, translucent NEON-GREEN "
          "cartoon smoke with curling wisps that comes ONLY from Lucas (his armpits and collar); his shirt itself only shows "
          "plain wet sweat stains, never green. Every character keeps exactly the face, hair and outfit of their reference. "
          "Vertical 9:16, faces in the upper two thirds. No on-screen text, no subtitles, no logos except the product's own "
          "label, no watermark, no music.")

ESTILO_Q = ("LOOK: one single frame from a high-end 3D animated feature film in the style of a Pixar movie, cinematic "
            "photography with the lens described, shallow depth of field, motivated practical light, gentle film grain; soft "
            "stylized skin with subtle natural texture (no fine wavy lines, no plastic look). NOT photorealistic, NOT 2D, not a "
            "sheet, no panels. Vertical 9:16, faces in the upper two thirds. No text, no letters, no logos (except the "
            "deodorant's own label), no watermark.")

FUMACA = "bold translucent NEON-GREEN cartoon smoke with curling wisps"
SUOR = ("his light-blue shirt has the plain wet sweat stains under BOTH armpits exactly as in the shirt reference (darker damp "
        "blue, a hand-span from the armpit to mid-ribcage, never green)")

# ---------------------------------------------------------------- referências
# código -> (NOME no prompt, descrição curta do elemento, nomes que aparecem nas ações)
FICHAS = {
 "F_LUC": ("LUCAS", "Lucas, 28, white Brazilian man, fair skin that blushes, short dark-brown wavy hair, light stubble, big brown "
           "eyes; light sky-blue button-up office shirt, navy chinos, lanyard with a blank badge", ["Lucas"]),
 "F_LUA": ("LUCAS", "Lucas, 28, white Brazilian man, fair skin, short dark-brown wavy hair, light stubble, big brown eyes; at home "
           "in a heather-grey t-shirt and navy shorts", ["Lucas"]),
 "F_BIA": ("BIA", "Bia, 27, white Brazilian woman, freckles, long wavy copper-chestnut hair in a half-up bun, honey-hazel eyes; "
           "mustard-yellow short-sleeve blouse, cream tailored trousers, small gold hoops", ["Bia"]),
 "F_CAI": ("CAIO", "Caio, 33, Lucas's older brother, white, dark-brown buzz cut, full groomed dark beard, broader build; "
           "olive-green twill jacket over a white t-shirt, dark jeans", ["Caio"]),
 "F_REG": ("REGINA", "Regina, 50, the manager, white, short silver-grey hair, red rectangular glasses; mid-grey blazer",
           ["Regina"]),
}
CENARIO = {
 "BANH": "the office restroom (sea-green tiles, grey stall door, white sink counter)",
 "OPEN": "the open-plan office (light-wood desks, windows on the left)",
 "REUN": "the glass-walled meeting room (long white table, wall TV at the left end)",
 "APTO": "Lucas's small living room (blue sofa, front door on the left, warm window light on the right)",
 "APBH": "Lucas's small apartment bathroom (white tiles, shelf crowded with unbranded deodorants)",
 "ELEV": "the office building elevator (brushed steel, warm ceiling light)",
 "RUA": "the street in front of a small restaurant at night (warm lights, wet cobblestones, Lucas's dark-grey car)",
 "PROD": "the product hero shot on a mossy rock in a rainy green forest",
}
OBJ = {
 "MANCHA": "the shirt reference: Lucas's light-blue shirt with the exact wet sweat stains under both armpits (same size and "
           "shape whenever stains are visible)",
 "DEO": "the O Aristocrata natural stick deodorant 'Frescor da Mata', closed (exact shape, colours and label)",
 "DEO_ABERTO": "the same deodorant with the cap off and the stick showing (exact shape, colours and label)",
}
# descrição das referências quando anexadas num quadro do ChatGPT
REF = {**{k: f"{v[0]}'s character sheet ({v[1]})" for k, v in FICHAS.items()},
       **{k: f"the location: {v}" for k, v in CENARIO.items()},
       **{k: v for k, v in OBJ.items()}}

# ---------------------------------------------------------------- regras por cenário (vão em todo take do lugar)
AMBIENTE = {
 "OPEN": ("The open-plan office is lived-in: 4 to 6 colleagues work at their desks in the background (typing, on calls, one "
          "walking past with papers); they never look at the camera and nobody stands right behind a main character's head. Foreground desk items, monitors and "
          "plants pass the lens as the camera travels, sunbeams with floating dust cross the room: the space has depth and life."),
 "REUN": ("Meeting room blocking, fixed for the whole scene: REGINA sits at the LEFT end of the table near the TV; LUCAS sits "
          "in the middle of the window side; BIA sits on LUCAS's RIGHT. Screen positions never swap (180-degree rule)."),
 "APTO": ("Living room blocking: on the sofa CAIO is always on the LEFT and LUCAS on the RIGHT (180-degree rule)."),
 "RUA": ("The street is calm and romantic: a few distant passers-by far in the background, never looking at the camera."),
}

# ---------------------------------------------------------------- takes
# plano: n, ini, fim, cam, acao, fala (id do roteiro.json ou ""), fala_ini (segundos no take), refs, som [(efeito, dt)],
#        quadros [(código, "novo"|"editar", base (se editar), refs extras, descrição)]
TAKES = [
 {"id": "t01", "cen": "BANH", "luz": "cool fluorescent ceiling light mixed with soft daylight from the high frosted window",
  "amb": "amb_banh", "objs": ["MANCHA"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 5.4, "refs": ["BANH", "F_LUC", "MANCHA"],
    "cam": "50 mm, starts at a medium close-up and rushes in fast to a tight close-up in the first half second, then settles "
           "still; the lens is the restroom mirror, so Lucas looks straight into it; tone: shocking, comic",
    "acao": "in the very first frame Lucas, alone by the sinks, throws his right arm up and a HUGE explosive burst of " + FUMACA +
            " blasts out of his armpit straight at the lens; a housefly buzzing over the sink drops dead into the white basin; "
            "the camera settles and Lucas, ashamed, confesses to his own reflection in a desperate whisper; " + SUOR,
    "fala": ["t01_01"], "fala_ini": [1.0], "som": [("tecido", 0.0), ("explosao", 0.1), ("mosca", 0.2)],
    "quadros": [
     ("Q01_1a", "novo", None, [], "50 mm medium close-up seen from the restroom mirror: LUCAS alone by the white sinks, the grey "
      "stall door and the sea-green tiles behind him, his right arm thrown HIGH above his head, and a HUGE explosive burst of "
      + FUMACA + " blasting out of his armpit towards the camera, filling half the frame; a small housefly in mid-air above "
      "the sink tumbling down; his eyes wide in horror, mouth CLOSED; " + SUOR + "."),
     ("Q01_1b", "editar", "Q01_1a", ["F_LUC"], "the camera has rushed in to a tight close-up of his face and shoulders; the green "
      "cloud has spread into a haze around him; the dead housefly lies on its back at the bottom of the white sink at the "
      "bottom edge of the frame; LUCAS looks straight into the lens (his mirror), ashamed and desperate, mouth OPEN "
      "whispering a word, his raised arm lowered halfway."),
    ]},
   {"n": 2, "ini": 5.4, "fim": 7.8, "refs": ["BANH", "F_LUC"],
    "cam": "100 mm macro, rack focus from his fingertips to his face",
    "acao": "his two fingertips have turned bright neon green and smoke a little; Lucas sniffs them and his head jerks back, "
            "eyes watering",
    "fala": "", "som": [("fungada", 0.5), ("susto_comico", 1.2)],
    "quadros": [
     ("Q01_2a", "existe", None, [], ""),
    ]},
   {"n": 3, "ini": 7.8, "fim": 11.8, "refs": ["BANH", "F_LUC", "MANCHA"],
    "cam": "35 mm medium shot with a dolly zoom: the camera pulls back while zooming in, Lucas stays the same size and the "
           "restroom behind him stretches away",
    "acao": "three knocks on the restroom door; BIA calls from outside (off-screen, unseen); Lucas FREEZES, head snapped "
            "towards the door, eyes huge, mouth closed, faint green smoke still around his armpits",
    "fala": ["t01_02"], "fala_ini": [8.6], "som": [("batida_porta", 0.2)],
    "quadros": [
     ("Q01_3a", "novo", None, ["BANH", "F_LUC", "MANCHA"], "35 mm medium shot: LUCAS by the sinks has snapped his head towards "
      "the restroom entrance on the right side of the frame (off-screen), frozen in terror, eyes huge, mouth CLOSED, faint "
      + FUMACA + " around his armpits; " + SUOR + "."),
     ("Q01_3b", "editar", "Q01_3a", ["F_LUC"], "dolly-zoom moment: LUCAS keeps exactly the same size and pose in the frame, but "
      "the restroom behind him now looks stretched and further away (wider-looking background, tiles and stall door "
      "receding), he looks even more terrified, mouth still CLOSED."),
    ]},
  ]},
 {"id": "t02", "cen": "OPEN", "luz": "warm daylight from the big windows on the left with visible sunbeams and floating dust, soft ceiling lights",
  "amb": "amb_escritorio", "objs": ["MANCHA"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 5.2, "refs": ["OPEN", "F_LUC", "MANCHA"],
    "cam": "24 mm, low steadicam leading him backwards down the aisle at walking pace, desk monitors and plant leaves sweeping "
           "past the lens in the foreground for strong parallax",
    "acao": "Lucas walks stiffly towards the camera down the office aisle like a robot, both arms glued to his sides, eyes "
            "darting; a long trail of " + FUMACA + " rolls behind him; as he passes, the colleagues on both sides react to "
            "the smell: one wrinkles her nose and fans her hand, one pulls his shirt collar over his nose, loose papers flutter "
            "on a desk; around the middle of the shot a small potted succulent on a desk in the right foreground WILTS and "
            "droops as the green smoke rolls over it; " + SUOR,
    "fala": "", "som": [("passos_rigidos", 0.2), ("planta_murcha", 3.0)],
    "quadros": [
     ("Q02_1a", "novo", None, [], "24 mm low angle, the camera in front of him in the office aisle, the blurred edge of a desk "
      "monitor in the left foreground: LUCAS walks towards the camera between the light-wood desks, arms glued stiffly to his "
      "sides like a robot, eyes darting; a long trail of " + FUMACA + " behind him; colleagues working at their desks on both "
      "sides, sunbeams with floating dust from the windows on the left; " + SUOR + "."),
     ("Q02_1b", "editar", "Q02_1a", ["F_LUC"], "LUCAS is a few steps closer (the camera moved backwards with him); the colleagues "
      "next to him now react to the smell: a woman on the left wrinkles her nose and fans her hand in front of her face, a man "
      "on the right pulls his shirt collar up over his nose, a few papers flutter up from a desk in the green smoke."),
     ("Q02_1c", "editar", "Q02_1b", ["F_LUC"], "a small potted succulent on a desk now fills the right foreground, sharp, and it "
      "has WILTED and drooped, leaves limp and greyish, green smoke curling around it; LUCAS passes just behind it, a little "
      "soft, still walking stiffly."),
    ]},
   {"n": 2, "ini": 5.2, "fim": 9.2, "refs": ["OPEN", "REUN", "F_LUC", "F_BIA", "MANCHA"],
    "cam": "50 mm over-the-shoulder from behind Lucas's left shoulder, a short lateral slide to the right that reveals Bia past "
           "his shoulder and settles before she speaks",
    "acao": "Bia waits at the glass door of the meeting room holding two paper coffee cups with lids; she smiles and speaks, "
            "offering one cup; behind the glass two colleagues settle into their chairs and another one sets up the wall TV",
    "fala": ["t02_01"], "fala_ini": [6.2], "som": [],
    "quadros": [
     ("Q02_2a", "novo", None, ["REUN", "F_LUC", "F_BIA"], "50 mm over-the-shoulder: LUCAS's left shoulder and the back of his "
      "head soft and large in the left foreground, hiding part of the frame; BIA stands at the glass door of the meeting room "
      "holding two paper coffee cups with lids, smiling, mouth CLOSED; through the glass, colleagues settling at the long "
      "white table."),
     ("Q02_2b", "editar", "Q02_2a", ["F_BIA"], "the camera has slid a little to the right: LUCAS's shoulder now only on the far "
      "left edge, BIA fully revealed, facing the camera, warm smile, mouth OPEN speaking, holding one cup out towards him."),
    ]},
   {"n": 3, "ini": 9.2, "fim": 12.8, "refs": ["OPEN", "F_LUC", "MANCHA"],
    "cam": "85 mm close-up of Lucas, rack focus from the coffee cup in the foreground to his face, finished before he speaks",
    "acao": "the shot opens on Bia's hand holding the coffee cup sharp in the foreground; the focus racks to Lucas, who takes "
            "the cup with his forearm only, his elbow still glued to his side, and thanks her with a stiff forced smile; behind "
            "him a colleague walks past fanning the air",
    "fala": ["t02_02"], "fala_ini": [10.2], "som": [],
    "quadros": [
     ("Q02_3a", "novo", None, ["OPEN", "F_LUC", "F_BIA"], "85 mm close-up: BIA's hand holding a paper coffee cup with a lid, "
      "SHARP in the right foreground; LUCAS's face behind it, out of focus, in the open-plan office; " + SUOR + "."),
     ("Q02_3b", "editar", "Q02_3a", ["F_LUC"], "the focus has racked to LUCAS: his face is sharp, the cup now in his hand held "
      "awkwardly with the forearm only, his elbow glued to his side; stiff forced smile, mouth OPEN saying a short word; a "
      "colleague passes blurred behind him fanning the air."),
    ]},
  ]},
 {"id": "t03", "cen": "REUN", "luz": "soft daylight from the window wall, cool glow of the TV", "amb": "amb_reuniao",
  "objs": ["MANCHA"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 3.8, "refs": ["REUN", "F_REG", "F_LUC", "F_BIA"],
    "cam": "50 mm medium shot of Regina seen through the glass wall, a slow lateral track, faint reflections drifting",
    "acao": "Regina, at the left end of the table near the TV, points at the chart on the TV and turns to Lucas",
    "fala": ["t03_01"], "fala_ini": [1.0], "som": [],
    "quadros": [
     ("Q03_1a", "novo", None, [], "50 mm medium shot through the glass wall of the meeting room, faint reflections on the "
      "glass: REGINA sits at the left end of the long white table next to the TV, pointing at a simple bar chart on the TV "
      "with one hand, her head turned to LUCAS (who sits further along the table, soft), mouth OPEN speaking; BIA sits on "
      "Lucas's right, soft in the background."),
    ]},
   {"n": 2, "ini": 3.8, "fim": 7.8, "refs": ["REUN", "F_LUC", "MANCHA"],
    "cam": "50 mm medium shot of Lucas, handheld, reacting to the puff",
    "acao": "Lucas lifts his arm halfway towards the TV and a big PUFF of " + FUMACA + " bursts out of his armpit; he slams the "
            "arm down and points with a pen instead, elbow glued to his side; " + SUOR,
    "fala": "", "som": [("puf", 0.9), ("braco_baixa", 1.6)],
    "quadros": [
     ("Q03_2a", "novo", None, [], "50 mm medium shot: LUCAS seated at the meeting table, his arm lifted halfway towards the "
      "TV, and a big round PUFF of " + FUMACA + " bursting out of his armpit; panic in his eyes; " + SUOR + "."),
     ("Q03_2b", "editar", "Q03_2a", ["F_LUC"], "his arm is now glued back down to his side; he points at the TV with a pen held "
      "at chest height, elbow pressed to his ribs, forced smile; the green puff now drifts away to his RIGHT."),
    ]},
   {"n": 3, "ini": 7.8, "fim": 11.6, "refs": ["REUN", "F_BIA"],
    "cam": "85 mm close-up of Bia (sitting on Lucas's right), steady",
    "acao": "the green cloud reaches Bia; she blinks fast, her eyes water, she presses her closed fist to her lips holding back "
            "a tiny muffled cough, and gives a polite tight smile",
    "fala": "", "som": [("tosse_contida", 1.4)],
    "quadros": [
     ("Q03_3a", "novo", None, ["REUN", "F_BIA"], "85 mm close-up: BIA seated at the meeting table, a wisp of " + FUMACA +
      " drifting in from the left of the frame towards her face, she starts to blink."),
     ("Q03_3b", "editar", "Q03_3a", [], "her eyes are watering, she presses her closed fist to her lips holding back a cough, "
      "with a polite tight smile; the green wisp curls around her."),
    ]},
  ]},
 {"id": "t04", "cen": "OPEN", "luz": "warm daylight from the windows on the left", "amb": "amb_escritorio",
  "objs": ["MANCHA"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.6, "refs": ["OPEN", "F_LUC", "F_BIA", "MANCHA"],
    "cam": "35 mm two-shot at Lucas's desk, handheld, a slight push-in",
    "acao": "Bia, standing on Lucas's RIGHT, leans in close beside him to show something on his laptop; Lucas sits frozen",
    "fala": ["t04_01"], "fala_ini": [1.0], "som": [],
    "quadros": [
     ("Q04_1a", "novo", None, [], "35 mm two-shot at LUCAS's desk facing the camera: LUCAS sits at his laptop, tense; BIA "
      "stands on his RIGHT and leans in close over his shoulder pointing at the laptop screen (screen not readable), relaxed "
      "and friendly, mouth OPEN speaking; faint " + FUMACA + " at his collar; " + SUOR + "."),
    ]},
   {"n": 2, "ini": 4.6, "fim": 6.6, "refs": ["OPEN", "F_LUC"],
    "cam": "insert with the camera on the floor, the chair wheels close",
    "acao": "the wheels of Lucas's office chair roll away from Bia's feet, inch by inch",
    "fala": "", "som": [("rodinhas", 0.2)],
    "quadros": [
     ("Q04_2a", "novo", None, ["OPEN", "F_LUC", "F_BIA"], "insert, the camera on the floor: the black wheels of LUCAS's office "
      "chair and his navy chinos and brown shoes rolling to the left, away from BIA's tan loafers and cream trousers on the "
      "right; a thin green smoke wisp drifting down."),
    ]},
   {"n": 3, "ini": 6.6, "fim": 11.0, "refs": ["OPEN", "F_LUC", "F_BIA"],
    "cam": "85 mm close-up of Bia in the right foreground, then a rack focus to Lucas behind her on the left",
    "acao": "Bia's smile fades and she asks softly; the focus racks to Lucas, now further away in his chair, who answers too "
            "fast with a forced smile",
    "fala": ["t04_02", "t04_03"], "fala_ini": [7.0, 8.4], "som": [],
    "quadros": [
     ("Q04_3a", "novo", None, [], "85 mm close-up: BIA in the right foreground, sharp, her smile fading, concerned, mouth OPEN "
      "asking; LUCAS soft out of focus behind her on the left, rolled away in his chair."),
     ("Q04_3b", "editar", "Q04_3a", ["F_LUC"], "the focus has racked: LUCAS behind on the left is now SHARP, forcing a big "
      "nervous smile, mouth OPEN talking fast; BIA in the foreground is soft out of focus, mouth closed."),
    ]},
  ]},
 {"id": "t05", "cen": "OPEN", "luz": "flat grey overcast daylight from the windows on the left, a little colder",
  "amb": "amb_escritorio", "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 5.0, "refs": ["OPEN", "F_LUC", "F_BIA"],
    "cam": "35 mm medium shot, Lucas seated, slight handheld",
    "acao": "Bia enters from the RIGHT, stops beside his desk WITHOUT sitting and without smiling, drops a blue folder on it "
            "and speaks",
    "fala": ["t05_01"], "fala_ini": [1.4], "som": [("pasta_mesa", 0.9)],
    "quadros": [
     ("Q05_1a", "novo", None, [], "35 mm medium shot: LUCAS sits at his desk facing the camera; BIA has just stepped in from "
      "the RIGHT holding a blue cardboard folder, not smiling."),
     ("Q05_1b", "editar", "Q05_1a", ["F_BIA"], "BIA stands still beside the desk and has dropped the blue folder on it, arms "
      "now at her sides, unsmiling, mouth OPEN speaking to LUCAS; LUCAS looks up at her, mouth closed."),
    ]},
   {"n": 2, "ini": 5.0, "fim": 8.8, "refs": ["OPEN", "F_LUC"],
    "cam": "85 mm close-up on Lucas, then a gentle pull-out revealing the empty space beside the desk",
    "acao": "Bia has gone; Lucas, alone, says it quietly to nobody, the blue folder in front of him",
    "fala": ["t05_02"], "fala_ini": [6.3], "som": [],
    "quadros": [
     ("Q05_2a", "novo", None, ["OPEN", "F_LUC"], "85 mm close-up: LUCAS alone at his desk, eyes lowered on a blue folder, sad, "
      "mouth slightly OPEN saying a word; the space beside the desk behind him is empty."),
    ]},
  ]},
 {"id": "t06", "cen": "APBH", "luz": "cold bluish evening light from the small window, one warm bulb over the mirror",
  "amb": "amb_apto", "objs": ["MANCHA"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 3.5, "refs": ["APBH", "F_LUA"],
    "cam": "50 mm medium shot at the sink, handheld",
    "acao": "Lucas sprays a generic aerosol deodorant into his armpit: a big WHITE spray cloud bursts out, and the " + FUMACA +
            " swallows the white cloud and stays",
    "fala": "", "som": [("spray", 0.3)],
    "quadros": [
     ("Q06_1a", "novo", None, [], "50 mm medium shot in his bathroom: LUCAS in his grey t-shirt, arm raised, spraying a "
      "generic unlabelled aerosol into his armpit, a big puffy WHITE spray cloud bursting out; the shelf of unbranded "
      "deodorants behind him."),
     ("Q06_1b", "editar", "Q06_1a", ["F_LUA"], "a big " + FUMACA + " has swallowed the white cloud: only green smoke remains "
      "around his armpit; LUCAS stares at it, defeated, the spray can still in his hand."),
    ]},
   {"n": 2, "ini": 3.5, "fim": 6.5, "refs": ["APBH", "MANCHA"],
    "cam": "top shot looking straight down, the camera slowly rotating",
    "acao": "a pile of light-blue office shirts on the bathroom floor, each with the same wet sweat stains under the arms, "
            "each letting off a thin wisp of green smoke",
    "fala": "", "som": [],
    "quadros": [
     ("Q06_2a", "novo", None, ["APBH", "MANCHA"], "top shot looking straight down: a messy pile of five light-blue button-up "
      "shirts on the white bathroom floor tiles, each with the same wet sweat stains under the arms as the shirt reference, "
      "each letting off a thin wisp of " + FUMACA + "."),
    ]},
   {"n": 3, "ini": 6.5, "fim": 10.0, "refs": ["APBH", "F_LUA"],
    "cam": "35 mm medium shot from a low angle, steady",
    "acao": "Lucas sits on the bathroom floor against the wall, face in his hands; he lowers his hands and speaks, exhausted",
    "fala": ["t06_01"], "fala_ini": [7.6], "som": [],
    "quadros": [
     ("Q06_3a", "novo", None, [], "35 mm low-angle medium shot: LUCAS in his grey t-shirt sits on the bathroom floor, back "
      "against the white tiled wall, knees up, face buried in his hands; the pile of shirts beside him."),
     ("Q06_3b", "editar", "Q06_3a", ["F_LUA"], "LUCAS has lowered his hands onto his knees and looks ahead, exhausted, mouth "
      "OPEN speaking a word."),
    ]},
  ]},
 {"id": "t07", "cen": "APTO", "luz": "warm golden late-afternoon light through the window on the right", "amb": "amb_apto",
  "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.2, "refs": ["APTO", "F_CAI"],
    "cam": "35 mm from inside the living room facing the front door, gentle handheld",
    "acao": "the front door is already open; Caio walks in, STOPS, wrinkles his nose as a wisp of green smoke floats past his "
            "face, and speaks",
    "fala": ["t07_01"], "fala_ini": [1.7], "som": [("passos_casa", 0.0)],
    "quadros": [
     ("Q07_1a", "novo", None, ["APTO", "F_CAI"], "35 mm from inside the living room looking at the front door on the left, "
      "which is already wide open: CAIO is stepping in through it, relaxed."),
     ("Q07_1b", "editar", "Q07_1a", ["F_CAI"], "CAIO has stopped two steps inside the room, nose wrinkled in disgust, a wisp of "
      + FUMACA + " floating past his face, mouth OPEN speaking with an amused grimace."),
    ]},
   {"n": 2, "ini": 4.2, "fim": 8.8, "refs": ["APTO", "F_LUA"],
    "cam": "50 mm reverse shot of Lucas on the sofa, handheld",
    "acao": "Lucas sits slumped on the RIGHT side of the blue sofa hugging a cushion, ashamed, and answers",
    "fala": ["t07_02"], "fala_ini": [4.6], "som": [],
    "quadros": [
     ("Q07_2a", "novo", None, ["APTO", "F_LUA"], "50 mm medium shot: LUCAS slumped on the right side of the blue sofa hugging "
      "a cushion, ashamed, faint " + FUMACA + " around him, mouth OPEN speaking."),
    ]},
  ]},
 {"id": "t08", "cen": "APTO", "luz": "warm golden late-afternoon light through the window on the right", "amb": "amb_apto",
  "objs": ["DEO"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.0, "refs": ["APTO", "F_CAI", "F_LUA", "DEO"],
    "cam": "35 mm two-shot on the sofa, gentle handheld",
    "acao": "Caio (LEFT) takes the deodorant out of his jacket pocket and places it in Lucas's hand (RIGHT)",
    "fala": ["t08_01"], "fala_ini": [1.0], "som": [("bolso", 0.6)],
    "quadros": [
     ("Q08_1a", "novo", None, [], "35 mm two-shot on the blue sofa: CAIO sits on the LEFT, LUCAS on the RIGHT; CAIO takes the "
      "deodorant out of his olive jacket pocket, mouth OPEN speaking, calm."),
     ("Q08_1b", "editar", "Q08_1a", ["DEO"], "CAIO now places the deodorant into LUCAS's open palm; LUCAS looks at it; CAIO's "
      "mouth closed, small smile."),
    ]},
   {"n": 2, "ini": 4.0, "fim": 6.3, "refs": ["APTO", "F_LUA", "DEO"],
    "cam": "85 mm close-up of Lucas, steady",
    "acao": "Lucas looks at the stick in his hand, sceptical, and asks",
    "fala": ["t08_02"], "fala_ini": [4.4], "som": [],
    "quadros": [
     ("Q08_2a", "novo", None, ["APTO", "F_LUA", "DEO"], "85 mm close-up: LUCAS holds the deodorant up in front of his face, "
      "label towards the camera, one eyebrow raised, sceptical, mouth OPEN asking."),
    ]},
   {"n": 3, "ini": 6.3, "fim": 11.6, "refs": ["APTO", "F_CAI"],
    "cam": "85 mm close-up of Caio, a very subtle steady push-in that stops before the end",
    "acao": "Caio answers, calm and confident, with a small brotherly smile",
    "fala": ["t08_03"], "fala_ini": [6.7], "som": [],
    "quadros": [
     ("Q08_3a", "novo", None, ["APTO", "F_CAI"], "85 mm close-up: CAIO on the sofa, warm window light on his face, calm "
      "confident small smile, mouth OPEN speaking."),
    ]},
  ]},
 {"id": "t09", "cen": "APBH", "luz": "fresh cool morning light from the small window, bright and clean", "amb": "amb_manha",
  "objs": ["DEO_ABERTO"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 3.0, "refs": ["APBH", "F_LUA", "DEO_ABERTO"],
    "cam": "100 mm macro, a slight drift",
    "acao": "the deodorant stick glides once along Lucas's armpit, under the lifted sleeve of his grey t-shirt",
    "fala": "", "som": [("stick", 0.5)],
    "quadros": [
     ("Q09_1a", "novo", None, [], "100 mm macro: LUCAS's arm raised, the open deodorant stick gliding along his armpit under "
      "the lifted short sleeve of his grey t-shirt; label visible; morning light."),
    ]},
   {"n": 2, "ini": 3.0, "fim": 8.0, "refs": ["APBH", "F_LUA"],
    "cam": "35 mm medium shot, the camera cranes up gently and settles",
    "acao": "the last green haze in the bathroom dissolves and vanishes; instead a few bright light-green LEAVES and tiny "
            "RAINDROPS swirl in clean sparkling air around Lucas (fresh forest after the rain, never smoke); he breathes in "
            "deeply and a half smile appears",
    "fala": "", "som": [("frescor", 0.4), ("respira", 2.0)],
    "quadros": [
     ("Q09_2a", "novo", None, ["APBH", "F_LUA"], "35 mm medium shot: LUCAS in his grey t-shirt stands in the bathroom, a faint "
      "last green haze around him starting to dissolve, he lowers his arm."),
     ("Q09_2b", "editar", "Q09_2a", ["F_LUA"], "the green haze is completely gone; a few bright light-green leaves and tiny "
      "sparkling raindrops swirl in the clean air around him like a fresh forest breeze; he breathes in with his eyes closed, "
      "a relieved half smile; the camera has risen a little."),
    ]},
  ]},
 {"id": "t10", "cen": "BANH", "luz": "warm golden late-afternoon sun through the high frosted window (6 pm)", "amb": "amb_banh",
  "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.0, "refs": ["BANH", "F_LUC"],
    "cam": "50 mm close-up, handheld, the SAME framing as the opening shot of the film",
    "acao": "Lucas, alone by the sinks at the end of the day, lifts his arm and rubs two fingers in his armpit; his shirt is "
            "dry and clean and there is no smoke at all",
    "fala": "", "som": [("tecido", 0.4)],
    "quadros": [
     ("Q10_1a", "editar", "Q01_1b", ["F_LUC"], "it is now the end of the day: warm golden late-afternoon sun from the high "
      "window; his shirt is completely DRY and CLEAN (no sweat stains at all) and there is NO smoke anywhere; same pose, two "
      "fingers in his armpit, a hesitant look."),
    ]},
   {"n": 2, "ini": 4.0, "fim": 8.6, "refs": ["BANH", "F_LUC"],
    "cam": "100 mm macro of his fingers, rack focus to his face",
    "acao": "his fingertips are completely clean; he sniffs, sniffs again, can't believe it, and a huge smile grows",
    "fala": ["t10_01"], "fala_ini": [5.6], "som": [("fungada", 0.4)],
    "quadros": [
     ("Q10_2a", "editar", "Q01_2a", ["F_LUC"], "the fingertips are now completely CLEAN, normal skin colour, no smoke at all; "
      "warm golden late-afternoon light."),
     ("Q10_2b", "editar", "Q10_2a", ["F_LUC"], "the focus has racked to LUCAS's face, now sharp: amazed, eyes shining, a huge "
      "smile, mouth OPEN speaking; his clean fingers soft in the foreground."),
    ]},
  ]},
 {"id": "t11", "cen": "REUN", "luz": "bright daylight from the window wall", "amb": "amb_reuniao", "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 3.5, "refs": ["REUN", "F_LUC", "F_REG"],
    "cam": "28 mm low-angle hero shot, handheld",
    "acao": "Lucas stands confidently by the TV and raises his arm HIGH pointing at the chart; his shirt is clean and dry, no "
            "smoke; Regina nods",
    "fala": "", "som": [],
    "quadros": [
     ("Q11_1a", "novo", None, ["REUN", "F_LUC", "F_REG"], "28 mm low-angle hero shot: LUCAS stands confidently next to the TV "
      "at the left end of the meeting room, his arm raised HIGH pointing at a rising bar chart, a proud smile; his shirt "
      "clean and dry, no stains, no smoke; REGINA seated at the end of the table nods, impressed."),
    ]},
   {"n": 2, "ini": 3.5, "fim": 6.5, "refs": ["REUN", "F_LUC", "F_BIA"],
    "cam": "35 mm medium shot, the camera follows him to the table",
    "acao": "back at the table there is an empty chair between Lucas and Bia; he grabs his chair and rolls it right next to hers",
    "fala": "", "som": [("cadeira_rola", 0.8)],
    "quadros": [
     ("Q11_2a", "novo", None, ["REUN", "F_LUC", "F_BIA"], "35 mm medium shot at the meeting table: LUCAS sits down; between him "
      "and BIA (on his RIGHT) there is one empty black chair; he grips the armrest of his own chair to roll it closer."),
     ("Q11_2b", "editar", "Q11_2a", ["F_LUC", "F_BIA"], "LUCAS has rolled his chair right next to BIA's, the empty chair pushed "
      "aside; BIA turns her head to him, surprised."),
    ]},
   {"n": 3, "ini": 6.5, "fim": 12.4, "refs": ["REUN", "F_LUC", "F_BIA"],
    "cam": "50 mm close two-shot, steady, Bia on the right",
    "acao": "their knees touch under the table; Bia looks at him and speaks softly; Lucas answers, sincere",
    "fala": ["t11_01", "t11_02"], "fala_ini": [6.9, 9.6], "som": [],
    "quadros": [
     ("Q11_3a", "novo", None, ["REUN", "F_LUC", "F_BIA"], "50 mm close two-shot at the meeting table, LUCAS on the LEFT, BIA "
      "on the RIGHT, sitting very close, shoulders almost touching; BIA looks at him, soft and curious, mouth OPEN speaking; "
      "LUCAS listens, mouth closed."),
     ("Q11_3b", "editar", "Q11_3a", ["F_LUC", "F_BIA"], "LUCAS now speaks, sincere, mouth OPEN forming a word; BIA listens with "
      "her mouth closed and a small smile."),
    ]},
  ]},
 {"id": "t12", "cen": "ELEV", "luz": "warm ceiling light of the elevator", "amb": "amb_elevador", "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.4, "refs": ["ELEV", "F_LUC", "F_BIA"],
    "cam": "35 mm two-shot from the front of the elevator, steady handheld",
    "acao": "the elevator doors close; Lucas (LEFT) and Bia (RIGHT) stand side by side; she turns to him, a little shy, and asks",
    "fala": ["t12_01"], "fala_ini": [1.2], "som": [("elevador", 0.0)],
    "quadros": [
     ("Q12_1a", "novo", None, [], "35 mm two-shot inside the elevator, the camera at the front: LUCAS on the LEFT and BIA on "
      "the RIGHT stand side by side; BIA turns her head to him, a little shy, mouth OPEN asking."),
    ]},
   {"n": 2, "ini": 4.4, "fim": 6.8, "refs": ["ELEV", "F_LUC"],
    "cam": "85 mm close-up of Lucas, steady",
    "acao": "Lucas smiles and answers warmly",
    "fala": ["t12_02"], "fala_ini": [4.8], "som": [],
    "quadros": [
     ("Q12_2a", "novo", None, ["ELEV", "F_LUC"], "85 mm close-up: LUCAS in the elevator, turned towards the right of the frame, "
      "a happy warm smile, mouth OPEN speaking."),
    ]},
  ]},
 {"id": "t13", "cen": "RUA", "luz": "warm street lamps and the glowing restaurant window at night", "amb": "amb_rua",
  "objs": [],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 4.0, "refs": ["RUA", "F_LUC", "F_BIA"],
    "cam": "28 mm wide, lateral tracking alongside them",
    "acao": "Lucas and Bia walk out of the restaurant side by side towards his car, smiling at each other (no laugh sound)",
    "fala": "", "som": [("passos_rua", 0.0)],
    "quadros": [
     ("Q13_1a", "novo", None, [], "28 mm wide shot at night: LUCAS and BIA walk side by side along the wet cobblestone "
      "sidewalk from the glowing restaurant towards his dark-grey car, smiling at each other, warm lights reflecting on the "
      "ground."),
    ]},
   {"n": 2, "ini": 4.0, "fim": 9.2, "refs": ["RUA", "F_LUC", "F_BIA"],
    "cam": "50 mm, a 90-degree arc around them that finishes and settles before the line",
    "acao": "by the car Bia hugs him, her cheek on his shoulder facing the camera; she breathes in, eyes closed, and says it "
            "softly; Lucas smiles with his eyes closed",
    "fala": ["t13_01"], "fala_ini": [6.4], "som": [("inspira", 1.6)],
    "quadros": [
     ("Q13_2a", "novo", None, ["RUA", "F_LUC", "F_BIA"], "50 mm medium close shot by the car at night: BIA hugs LUCAS, her cheek "
      "resting on his shoulder, her face towards the camera, eyes closed, breathing in; LUCAS seen in three-quarter from "
      "behind her, eyes closed, smiling."),
     ("Q13_2b", "editar", "Q13_2a", ["F_BIA"], "BIA, still resting her cheek on his shoulder with her eyes closed, now smiles "
      "and her mouth is OPEN speaking softly."),
    ]},
  ]},
 {"id": "t14", "cen": "PROD", "luz": "soft morning sunbeams after the rain", "amb": "amb_floresta", "objs": ["DEO"],
  "planos": [
   {"n": 1, "ini": 0.0, "fim": 6.0, "refs": ["PROD"],
    "cam": "100 mm macro, a gentle push-in that stops and settles",
    "acao": "the O Aristocrata deodorant stands on the mossy rock; raindrops roll down the cap, a few bright light-green "
            "leaves drift and swirl around it in the sunbeams",
    "fala": "", "som": [("gotas", 0.0)],
    "quadros": [("PROD", "existe", None, [], "")]},
  ]},
]

# efeitos sonoros (ElevenLabs Sound Effects): nome -> [texto, duração]
NM = ", no music, no voices"
EFEITOS = {
 "amb_banh": ["Office restroom: fluorescent light hum, ventilation fan, a faint water drip" + NM, 12],
 "amb_escritorio": ["Open-plan office in the daytime: keyboards typing, a distant phone, air conditioning hum, muffled far "
                    "chatter, no music", 12],
 "amb_reuniao": ["Quiet glass meeting room: air conditioning hum, faint muffled office sounds through the glass" + NM, 12],
 "amb_apto": ["Small apartment in the late afternoon: refrigerator hum, distant city traffic through a window" + NM, 12],
 "amb_manha": ["Morning in an apartment bathroom: birds outside the window, distant city waking up, very quiet" + NM, 10],
 "amb_elevador": ["Inside a moving elevator: soft mechanical hum, gentle whoosh" + NM, 8],
 "amb_rua": ["Calm city street at night: distant traffic, faint chatter from a restaurant, crickets" + ", no music", 10],
 "amb_floresta": ["Lush forest right after the rain: dripping water from leaves, gentle birds, soft breeze" + NM, 8],
 "tecido": ["Shirt fabric rustling as an arm is raised", 1.0],
 "explosao": ["A big comedic cartoon smoke explosion: a deep whoomph burst followed by a hiss of smoke", 1.4],
 "mosca": ["A housefly buzzing close by that suddenly stops, then a tiny plink as it drops into a ceramic sink", 1.5],
 "fungada": ["A man sniffing sharply twice through his nose", 1.0],
 "susto_comico": ["A short comedic cartoon 'boing' recoil sound", 0.8],
 "batida_porta": ["Three knocks on a restroom door", 1.2],
 "passos_rigidos": ["Stiff quick footsteps on office carpet, six steps", 2.5],
 "planta_murcha": ["A soft comedic cartoon deflating droop sound, like a plant wilting", 1.2],
 "puf": ["A comedic cartoon puff of smoke, a soft whoosh pop", 0.8],
 "braco_baixa": ["Fabric swish of an arm being slammed down against a body", 0.6],
 "tosse_contida": ["A young woman holding back a small cough behind closed lips, one muffled cough", 1.0],
 "rodinhas": ["Office chair wheels rolling slowly on a hard floor, a few creaks", 2.0],
 "pasta_mesa": ["A cardboard folder dropped flat on a wooden desk, a soft slap", 0.6],
 "spray": ["An aerosol deodorant spray, a long hiss", 2.0],
 "passos_casa": ["Footsteps on a wooden apartment floor, three steps, then stop", 1.5],
 "bolso": ["Rustle of a jacket pocket, a small plastic object taken out", 0.8],
 "stick": ["A stick deodorant gliding once on skin, a soft smooth swipe", 0.7],
 "frescor": ["A fresh gentle breeze with leaves rustling and a few light raindrops, airy and bright" + NM, 4.0],
 "respira": ["A man taking one deep relaxed breath in through the nose and out", 2.0],
 "cadeira_rola": ["An office chair rolling quickly a short distance on a hard floor", 1.0],
 "elevador": ["Elevator doors sliding closed with a soft thud", 1.5],
 "passos_rua": ["Two people walking on a wet cobblestone sidewalk at night", 3.5],
 "inspira": ["A young woman taking one soft content breath in through the nose", 1.0],
 "gotas": ["Raindrops falling on leaves and dripping on a rock, close and crisp" + NM, 6.0],
}
