"""Varre o takes.json (molde do Seedance; nasceu no ia12) atrás dos erros que já apareceram nos takes gerados, antes de mandar ao canvas.
    python projetos/<nome>/ferramentas/auditar_prompts.py [t04b,v01b ...]     (sem ids = todos)
Checa, plano a plano:
  - plano que não cita ninguém do elenco do take (o Seedance tira o personagem: v01, Rafael sumiu da cadeira);
  - giro de cadeira / de costas / sair de quadro (mesmo motivo);
  - plano com mais de 5,3 s numa pessoa só (decupagem: cortar para a reação de quem escuta);
  - "slow"/"slowly" (câmera lenta), "frozen"/"freezes", "stares"/"staring", "reflection" (rosto-fantasma);
  - frases negativas ("never", "without");
  - voz fora de quadro sem tempo final ("until it ends");
  - numeração dos planos, buracos ou sobreposição de tempo;
  - take sem SET MAP e plano sem CAMERA / IN FRAME / ACTION (direção completa, receitas/seedance-direcao.md);
  - figurante de trabalho (barman, barista) citado sem a área dele (t13c: barman fora do bar);
  - close com mais de 3 personagens citados (t12e: quem está em outro lugar da sala acaba sentado no lugar errado);
  - contato físico (mão dada, beijo, abraço) sem as DUAS pessoas citadas no plano (t14b: a mão saiu com a Vanessa);
  - porta (elevador, carro) que fecha sem ninguém cruzar em quadro no mesmo plano (r06: ele "apareceu" dentro do elevador);
  - olhar ou fala para a lente (t18: quebra da quarta parede, o usuário não quer);
  - take com imagens de lugares diferentes (r02: café e buteco pareceram o mesmo lugar; um lugar por take);
  - objeto de cena que passa de um plano para outro na mão (t07f: o celular "erguido" no close do Gabriel virou o Rafael
    filmando o Gabriel à toa). Todo objeto pego tem de ser largado no plano em que o uso acaba, por escrito.
Saída: "OK" ou a lista do que corrigir. Não corrige nada sozinho.
"""
import json, re, sys
from pathlib import Path

TAKES = Path(__file__).resolve().parent.parent / "seedance" / "takes.json"
RISCO = [
    (r"\b(flush\w*|blush\w*|turns? (red|pale)|goes? (red|pale))\b", "cor na pele (flush/blush/red/pale): no 720p vira máscara pintada no rosto (t13i, catálogo 16ab); mostre a emoção em gesto"),
    (r"\bspins?\b|turns? away|back (faces|to) the camera|with (his|her) back to|out of (the )?frame", "some de quadro / de costas"),
    (r"\bslow(ly)?\b", "slow (câmera lenta)"),
    (r"\bfrozen?\b|\bfreezes\b", "frozen (troque por gesto físico)"),
    (r"\bstar(es|ing)\b", "stares (troque por gesto físico)"),
    (r"reflection", "reflection (câmera no lugar do espelho)"),
    # t14c: "VANESSA stands ALONE" x3 -> o Seedance esvaziou o restaurante atrás dela e a Camila sumiu
    (r"\balone\b|\bempty (room|restaurant|bistro|bar|aisle|street|hallway|place|office|caf\w*)\b|\bby (herself|himself)\b", "alone/empty esvazia o cenário; diga quem está perto e onde"),
    (r"\bnever\b|\bwithout\b", "frase negativa"),
    (r"until it ends", "voz fora de quadro sem tempo final"),
    # t13e (12/12): a fala do Rafael continuava fora de quadro sobre o close da Vanessa e a 2ª fala foi partida em dois planos ->
    # sem a boca na tela o Seedance inventou a voz: embolou e repetiu a frase "em grego". Fala inteira com o rosto de quem fala.
    (r"voice[^.;]{0,40}off-screen|off-screen (voice|line)|finishes (his|her) line", "fala fora de quadro ou partida em dois planos: o Seedance inventa a voz (t13e); a fala inteira fica com o rosto de quem fala em quadro"),
    # v01d: "behind his right shoulder" (= ESQUERDA da tela com a câmera de frente) misturado com "on the RIGHT" -> barbeiro trocou de lado
    (r"\b(his|her)\s+(right|left)\s+(shoulder|ear|side)\b|\bto (his|her) (right|left)\b", "lado do CORPO; escreva o lado da TELA (\"on the RIGHT side of the frame\")"),
]
# Figurante de trabalho só existe na área dele; todo plano que o cita repete onde ele está.
ZONAS = {"BARTENDER": r"behind (the|that|his) (bar )?counter|behind the bar", "BARISTA": r"behind the (kiosk |coffee )?counter|behind the kiosk",
         "BAR OWNER": r"behind the counter|BAR OWNER's hand|sets .{0,40}on the table"}
# 11/12: contato físico, portas, quarta parede (t14b, r06, t18)
CONTATO = r"hand in hand|holding hands|holds? (his|her) hand|laces? (his|her) fingers|fingers lace|\bkiss(es)?\b|\bhugs?\b|\bembrac"
PORTA = r"doors? (start|begin)s? to (close|glide|slide)|doors? (are |is )?(closing|slid(e|ing) shut)|doors? close\b"
# 11/12 (t11): celular "chimes and lights up" + pegar = virou LIGAÇÃO; "screen angled away" = a tela trocou de lado no meio do plano
FONE = r"\b(smart)?phone\b"
TELA_LADO = (r"screen (is |stays |still )?(fac\w+|angled|toward|turned)|face (up|down)|screen toward|back of (the|his|her) phone|"
             r"below (the )?frame|screen (glow|light)|chroma-green|in (his|her) (trouser |jeans )?pocket")
TOQUE = r"\b(rings?|ringing|buzz(es|ing)?|chimes?|lights? up|vibrat\w+|notification)\b"
MSG = r"\b(text )?message|whatsapp|\btext\b|notification banner|video plays|alarm"
CRUZA = r"cross(es)? the threshold|steps? (in|inside|out)|walks? (in|inside)|gets? (in|into)|slides? into|reaches the doorway|steps? through"
LENTE = r"(look\w*|gaz\w*|eyes|talk\w*|speak\w*|smil\w*|smirk\w*|line)[^.;]{0,45}\b(into|at|to|straight to|with) (the )?(lens|camera)\b"
OBJETOS = r"\b((smart)?phone|clippers|check folder|ring box)\b"
PEGA = r"\b(picks? (it )?up|raises?|raised|lifts?|holds?|holding|held|takes? .{0,25}out|grips?|turns? (it|his|her) .{0,20}over)\b"
LARGA = (r"\b(lays?|puts?|sets?|slips?|pockets?|places?|drops?|rests?|resting|hands? (it )?over|slides? .{0,30}(back|across)|face down|lying|lies|"
         r"into (his|her|the) pocket|lowers? .{0,30}\b(to|onto|on|into)\b|(in|on) the (cup holder|counter|table|console|center console))")


def objetos(shots):
    """Estado de cada objeto plano a plano: na mão desde o plano N até alguém largar por escrito."""
    achados, mao = [], {}
    for k, p in enumerate(shots, 1):
        for m in re.finditer(OBJETOS, p, re.I):
            obj = m.group(0).lower().replace("smartphone", "phone")
            perto = p[max(0, m.start() - 70):m.end() + 70]
            ult = p[m.start():]
            if re.search(LARGA, ult[:120], re.I) or re.search(LARGA + r".{0,40}$", p[max(0, m.start() - 50):m.start()], re.I):
                mao.pop(obj, None)
            elif re.search(PEGA, perto, re.I):
                mao.setdefault(obj, k)
        for obj, desde in mao.items():
            if desde < k:
                achados.append(f"shot {k}: {obj} segue na mão desde o shot {desde}; se o uso acabou, faça largar no shot {k - 1} (e diga onde fica)")
    for obj, desde in mao.items():
        achados.append(f"fim: {obj} na mão desde o shot {desde} até o fim do take (confirme que é de propósito)")
    return achados


def auditar(s, elementos):
    els = [elementos[e]["nome"].split(" (")[0] for e in s["elementos"]]
    shots = [p for p in s["prompt"] if p.startswith("[")]
    achados, prev = [], None
    for k, p in enumerate(shots, 1):
        m = re.match(r"\[([\d.]+)-([\d.]+)s\] (?:Shot|Beat) (\d+)", p)  # Beat = trecho de um plano contínuo (pov01)
        a, b, n = float(m.group(1)), float(m.group(2)), int(m.group(3))
        if n != k:
            achados.append(f"shot {k}: numerado como {n}")
        if prev is not None and abs(a - prev) > 0.01:
            achados.append(f"shot {k}: tempo não emenda ({prev} -> {a})")
        prev = b
        if b - a > 5.3:
            achados.append(f"shot {k}: {b - a:.1f} s numa tomada (cortar para a reação)")
        if not any(x in p for x in els):
            achados.append(f"shot {k}: não cita ninguém do elenco {els}")
        # t12e: close com o casal "na beirada" + cinco amigos atrás -> o Rafael apareceu sentado à mesa e a Vanessa trocou de cadeira
        if re.search(r"close-up", p[:120], re.I) and not re.search(r"two-shot|three-shot", p[:120], re.I):
            nomes = sorted({x for x in els if re.search(r"\b" + re.escape(x) + r"\b", p)})
            if len(nomes) > 3:
                achados.append(f"shot {k}: close com {len(nomes)} personagens {nomes}; no close só a pessoa e o vizinho de lugar, "
                               "o resto em plano próprio")
        if re.search(CONTATO, p, re.I):
            nomes = {x for x in els if re.search(r"\b" + re.escape(x) + r"\b", p)}
            if len(nomes) < 2:
                achados.append(f"shot {k}: contato físico sem as duas pessoas por nome ({sorted(nomes)}); diga de quem é cada mão e a "
                               "roupa de quem toca, e ocupe as mãos de quem está perto e não participa (t14b)")
        if re.search(PORTA, p, re.I) and not re.search(CRUZA, p, re.I):
            achados.append(f"shot {k}: porta fechando sem ninguém cruzar em quadro; diga a distância, quanto a porta fechou e quando a "
                           "pessoa cruza (r06)")
        if re.search(FONE, p, re.I):
            if not re.search(TELA_LADO, p, re.I):
                achados.append(f"shot {k}: celular sem o lado da tela; diga em TODO plano para onde a tela está virada (para ele, para "
                               "a câmera, face up/down na mesa) e mantenha igual entre os planos (t11)")
            if re.search(TOQUE, p, re.I) and not re.search(MSG, p, re.I):
                achados.append(f"shot {k}: celular tocando/acendendo sem dizer que é mensagem; o Seedance desenha uma LIGAÇÃO (t11)")
            if re.search(r"screen angled away|angled away", p, re.I):
                achados.append(f"shot {k}: \"angled away\" faz a tela trocar de lado no plano (t11)")
        if re.search(LENTE, p, re.I):
            achados.append(f"shot {k}: olhar/fala para a lente (quarta parede, t18); o usuário não quer, nem no CTA")
    # 11/12 (t12f): a VANESSA falou a linha da CAMILA. A fala começa com o nome de quem OUVE ("Vanessa... olha quem tá ali"), a
    # Vanessa estava de rosto no quadro da fala e uma revisão liberou "freely moving mouths ... in shots 1 to 3" sobre o plano da fala.
    texto = " ".join(s["prompt"])
    falas = [(float(m.group(1)), float(m.group(2)), m.group(3), m.group(4)) for m in
             re.finditer(r'From ([\d.]+) to ([\d.]+) s ([A-Z][A-Z ]+?) \([^)]*\) says: "([^"]*)"', texto)]
    tempos = [(float(m.group(1)), float(m.group(2)), p) for p in shots for m in [re.match(r"\[([\d.]+)-([\d.]+)s\]", p)]]
    for fa, fb, quem, frase in falas:
        noplano = [(k, p) for k, (a, b, p) in enumerate(tempos, 1) if a <= fa < b]
        for nome in els:
            if nome != quem.strip() and re.match(r"\W*" + re.escape(nome) + r"\b", frase, re.I):
                for k, p in noplano:
                    if re.search(r"\b" + re.escape(nome) + r"\b", p) and not re.search(r"face (is )?hidden|face hidden", p):
                        achados.append(f"shot {k}: a fala de {quem.strip()} começa com \"{nome}\" e {nome} está no quadro: o Seedance pode "
                                       f"dar a fala a {nome}. Esconda o rosto de {nome} e escreva que só {quem.strip()} mexe a boca (t12f)")
        for m in re.finditer(r"(freely moving mouths|mouths move freely|keep chatting)[^.]*?shots? (\d+) (?:to|and|-) (\d+)", texto, re.I):
            for k, (a, b, p) in enumerate(tempos, 1):
                if int(m.group(2)) <= k <= int(m.group(3)) and a <= fa < b:
                    achados.append(f"boca livre liberada nos shots {m.group(2)}-{m.group(3)}, que inclui o shot {k} da fala de "
                                   f"{quem.strip()}: outro personagem pode falar a linha (t12f)")
    achados += objetos(shots)
    lugares = {i.replace("IMG_", "").split("_")[0] for i in s.get("imagens", [])}
    if len(lugares) > 1:
        achados.append(f"imagens de lugares diferentes {sorted(s.get('imagens', []))}: se não for o mesmo lugar visto de outro "
                       "ângulo, um lugar por take (r02); se for, a planta diz que plano fica em cada um")
    # 11/12 (t13c): direção completa obrigatória -> planta do lugar no blocking e ficha CÂMERA / QUADRO / AÇÃO em cada plano
    if not any("SET MAP" in p for p in s["prompt"]):
        achados.append("sem SET MAP (planta do lugar: onde cada pessoa fica, inclusive fora de quadro, e a área de cada figurante)")
    # 14/12 (ia13 hook): lugar social sem gente fica falso (terraço de festa só com os 4 no sofá). Lugar público = bloco
    # "BACKGROUND LIFE" com figurantes de área e ação fixas, e cenário de referência povoado (*_VIVO), não vazio.
    bloco = " ".join(x for x in s["prompt"] if x.startswith("Blocking:") or x.startswith("REFERENCE KEY:"))
    social = re.search(r"\b(party|bar|lounge|rooftop|cafe|café|coffee shop|restaurant|salon|store|shop|bookstore|street|sidewalk|"
                       r"club|gym|mall|market|beach|square|office floor|waiting room|lobby)\b", bloco, re.I)
    if social and not any("BACKGROUND LIFE" in x for x in s["prompt"]):
        achados.append(f"lugar social (\"{social.group(0)}\") sem BACKGROUND LIFE: ponha figurantes com área e ação fixas e use o "
                       "cenário povoado (*_VIVO); lugar público vazio parece falso (ia13 h01)")
    for k, p in enumerate(shots, 1):
        falta = [x for x in ("CAMERA:", "IN FRAME:", "ACTION:") if x not in p]
        if falta:
            achados.append(f"shot {k}: falta {' / '.join(falta)} (de onde a câmera filma, para onde aponta, o que aparece em cada camada)")
        for quem, zona in ZONAS.items():
            if re.search(r"\b" + quem + r"\b", p) and not re.search(zona, p, re.I):
                achados.append(f"shot {k}: {quem} citado sem a área de trabalho (\"{zona}\"); t13c: o barman fez coquetel fora do bar")
    for p in s["prompt"]:
        for r, nome in RISCO:
            for m in re.finditer(r, p, re.I):
                achados.append(f"{nome}: …{p[max(0, m.start() - 60):m.end() + 40]}…")
    return achados


def main():
    plano = json.loads(TAKES.read_text(encoding="utf-8"))
    so = {x for a in sys.argv[1:] for x in a.split(",")}
    for s in plano["sequencias"]:
        if so and s["id"] not in so:
            continue
        ach = auditar(s, plano["elementos"])
        print(f"{s['id']:6s} " + ("OK" if not ach else "\n       - " + "\n       - ".join(ach)))


if __name__ == "__main__":
    main()
