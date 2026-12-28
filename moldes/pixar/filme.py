"""OS DADOS DO SEU VÍDEO. É o único arquivo que você edita; os outros scripts leem daqui.
Vem preenchido com três planos reais do vídeo aprovado (ia22 v7): dois no modo A (com vídeo base) e um no modo B (sem vídeo base).
Receita: receitas/animacao-pixar.md. Ordem dos comandos: ferramentas/LEIA-ME.md."""

NOME = "meu-video"                   # vira o nome do arquivo em entregas/
PROJETO_DREAMINA = ""                # id do projeto no Dreamina (está no endereço do canvas aberto no navegador)
AUDIO = "audio/musica.mp3"           # a trilha FINAL do filme (música cantada, ou as falas já coladas em ordem)
CANTADO = True                       # True: separa a voz da música com o Demucs. False: o áudio só tem voz
FIM = 9.20                           # segundo em que o último plano acaba

# ---------------------------------------------------------------- ELENCO
# código da ficha (seedance/imagens/<código>.jpg) -> "NOME (idade, traços, cabelo, roupa)", exatamente como vai no prompt
ELENCO = {
    "LEO7": "LEO (28, lean brown-skinned man, short fine dark-brown curls with soft caramel tips, thin moustache, short patchy beard, plain deep-TEAL button shirt, black jeans)",
    "DUDA4": "DUDA (25, woman, long dark hair with honey-caramel front ribbons, gold hoops, glossy CERISE turtleneck, light-blue jeans)",
    "HOST": "HOST (slim man, neat short black hair, royal-BLUE sequin blazer)",
    "L6_JE": "LEO (28, lean brown-skinned man, NEW LOOK: short dark-brown curls, clean skin fade, neat short full beard with a crisp jaw line, dark DENIM jacket over a black T-shirt)",
    "M_OT": "DRIVER (62, man, checked flat cap, grey bushy moustache, big round nose, brown cardigan)",
}
IMAGENS = {"Kdrv": "imagens/Kdrv.jpg"}      # modo B: imagem só do rosto de um coadjuvante difícil (campo "reforcos")

# ---------------------------------------------------------------- FALAS
# código -> (início, fim) da janela no áudio final. O texto sai de audio/letra.txt: marque as falas ditas em cena com "aspas".
# Rode  python ferramentas/alinhar.py  para ver em que segundo cai cada linha.
FALAS = {"s01": (2.33, 5.12), "s02": (7.49, 9.20)}

# ---------------------------------------------------------------- PLANOS DO MODO A (com vídeo base)
# nº do plano na base (fontes/ref/planos.json) -> t = segundo da NOSSA trilha em que ele começa; desc = enquadramento + ação, com os NOSSOS nomes.
# Opcionais: base=nº de outro plano da base que empresta o movimento; pula=segundos a pular no começo do plano da base quando ele é cortado;
#            max=segundos úteis do plano da base; borra=(y0, y1) faixa com rótulo de terceiro (0 a 1 da altura); emblema=True apaga
#            emblema branco pequeno sobre cor forte; sobra=False não usa filmagem a mais deste plano;
#            tela="nome" (telas.py), pb=True preto e branco, leg=altura da legenda em px (1190 = padrão)
PLANOS = {
    1: dict(t=0.0, desc="from behind HOST's shoulder climbing the stairs: LEO kneels, DUDA stands arms crossed in her cerise turtleneck and LIGHT-BLUE JEANS; "
                        "HOST's arm holds the microphone out to DUDA; LEO looks up at her"),
    2: dict(t=2.33, desc="close-up of DUDA, her whole head with the hair on both sides, the neck and the shoulders in frame, exactly the distance of the clip; "
                         "the black foam microphone with its plain blue cube stands low in front of her chest; she speaks"),
}

# ---------------------------------------------------------------- GERAÇÕES
# Modo A: planos=(primeiro, último), no máximo 3. quem = como reconhecer cada pessoa do clipe. muda = só o que troca de propósito.
# Modo B: sem_base=[plano, ...] com quadro, câmera e ações escritos; os tempos das ações são segundos DA GERAÇÃO (python fatias.py tempos).
# falas = [(código, nº do plano, "QUEM", "tom")]
GERACOES = [
    dict(planos=(1, 2), els=["LEO7", "DUDA4", "HOST"],
         quem="kneeling man = LEO, woman = DUDA, man in the sequin blazer = HOST",
         muda="the microphone cube is one flat plain blue on every side",
         falas=[("s01", 2, "DUDA", "cool, dry, contemptuous")]),
    dict(sem_base=[dict(n=3, t=5.12,
            quadro="through the windshield of a dark-blue taxi on a city street. Medium two-shot from outside: the windshield fills the middle of the frame, the dark-blue hood "
                   "the lower third, the roof edge, sky and brick buildings the top. LEO sits upright in the passenger seat on the LEFT side of the picture, his whole head and "
                   "chest visible, his face the size of one sixth of the picture width; DRIVER sits on the RIGHT, both hands on the wheel, his head a little higher than LEO's. "
                   "Warm late-afternoon sun from the side, soft shade inside the car",
            camera="fixed on the hood, it only trembles a little with the road and drifts very slowly closer. The street slides past softly in the side and rear windows, "
                   "buildings and sky glide by above the roof",
            acoes=[(0, 1.6, "both sit upright and look ahead at the road, mouths closed, small sway of the car; LEO's head is straight and vertical, calm, facing the camera, a tiny private smile"),
                   (1.6, 3.2, "DRIVER's eyes go to LEO, back to the road, then to LEO again; his head turns slowly, his brows rise, his eyes open wide"),
                   (3.2, 5.7, "DRIVER, his head turned to LEO, hands still on the wheel, says the line, amazed and warm; small nods on the stressed words. LEO keeps looking ahead, head straight"),
                   (5.7, 6.0, "DRIVER closes his mouth and keeps looking at him; LEO's smile grows a little at one corner of the mouth")])],
         els=["L6_JE", "M_OT"], falas=[("s02", 3, "DRIVER", "amazed, warm, hoarse")],
         reforcos=[("DRIVER", "Kdrv", "the same long narrow head, brown skin, big round nose, thick grey moustache, checked flat cap, brown cardigan", "m")]),
]
# Prompt mudou = letra nova (o take antigo nunca é apagado). Sem nada aqui, a letra é "a".
LETRA = {}      # ex.: {"P0010": "b"}

# ---------------------------------------------------------------- LEGENDA QUEIMADA NO VÍDEO BASE (apaga_legenda.py)
# faixas da altura em que ela aparece: (y0, y1, segundo inicial, segundo final). Branca ou quase: brilho mínimo LEGENDA_CLARA.
LEGENDA_BASE = [(.575, .665, 0, 1e9)]
LEGENDA_CLARA = 205

# ---------------------------------------------------------------- MONTAGEM
TROCAS = {"noventa e sete": "R$ 97"}      # como aparece na legenda o que foi cantado por extenso
CARTELA = None      # ex.: dict(t=9.2, linhas=[("Nome do produto", 150), ("Só o que o site promete", 62)]): cartela final sobre o último quadro desfocado
