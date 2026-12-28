"""Fichas do elenco: monta o lote de imagens com o pedido aprovado -> seedance/lote-fichas.json
  python fichas.py luz 12.5       tira do vídeo base um quadro com a luz e o material que queremos -> seedance/imagens/LUZ.jpg
  python fichas.py                grava o lote;  depois, na raiz:  python chatgpt/chatgpt.py lote projetos/NOME/seedance/lote-fichas.json
Sem vídeo base, ponha em seedance/imagens/LUZ.jpg um quadro de animação com a luz que você quer: só a luz é copiada, a pessoa não.
PARE e peça aprovação das fichas antes de qualquer take. O rosto, o cabelo e a roupa do vídeo inteiro saem daqui."""
import sys
from comum import B, FPS, gravar
import blocos_pixar as BP

# código -> quem é, cabelo, barba, roupa, expressão neutra. Proporção humana e cor de cabelo de verdade.
NOVAS = {
    "LEO7": "LEO, 28, adult man, lean build, warm brown skin, oval face, normal-size dark-brown eyes, natural eyebrows, short fine dark-brown curls with soft caramel tips, "
            "thin moustache, short patchy beard. OUTFIT: plain deep-TEAL button shirt. Calm neutral look.",
    "DUDA4": "DUDA, 25, adult woman, golden-tan skin, long dark hair with honey-caramel front ribbons, small gold hoops. OUTFIT: glossy CERISE turtleneck. Confident neutral look.",
    "HOST": "HOST, 35, slim adult man, neat short black hair, clean-shaven. OUTFIT: royal-BLUE sequin blazer over a white T-shirt. Pleasant neutral look.",
    "M_OT": "DRIVER, 62, man, long narrow head, big round nose, thick grey moustache, checked flat cap, grey hair. OUTFIT: brown knitted cardigan over a cream shirt. Calm look.",
}
# mesma pessoa com outra roupa ou visual: SEMPRE edição da ficha aprovada (nunca do zero). código -> (ficha de origem, nome, o que muda, expressão)
EDICOES = {"L6_JE": ("LEO7", "LEO", "dark DENIM jacket over a black T-shirt; NEW LOOK: clean skin fade on the sides, neat short full beard with a crisp jaw line", "Calm small smile.")}


def main():
    I = B / "seedance/imagens"; I.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["luz"]:
        import cv2
        c = cv2.VideoCapture(str(B / "fontes/ref/ref.mp4")); k = round(float(sys.argv[2]) * FPS); Q = []
        for j in range(max(0, k - 2), k + 3): c.set(1, j); ok, q = c.read(); ok and Q.append((cv2.Laplacian(cv2.cvtColor(q, 6), cv2.CV_64F).var(), j, q))
        cv2.imwrite(str(I / "LUZ.jpg"), max(Q)[2], [1, 95]); print("olhe:", I / "LUZ.jpg", "(escolha um rosto bem iluminado, sem legenda por cima)"); return
    if not (I / "LUZ.jpg").exists(): raise SystemExit("falta seedance/imagens/LUZ.jpg (veja o topo deste arquivo)")
    im = [dict(codigo=k, prompt=BP.ficha(d), anexos=["imagens/LUZ.jpg"], formato="4:5") for k, d in NOVAS.items()]
    ed = [dict(codigo=k, prompt=BP.ficha(BP.MESMA_PESSOA.format(nome=n, roupa=r, expressao=e)), anexos=[o, "imagens/LUZ.jpg"], formato="4:5") for k, (o, n, r, e) in EDICOES.items()]
    gravar("seedance/lote-fichas.json", dict(saida="imagens", chats=[dict(nome="fichas", imagens=im + ed)]))
    print(len(im), "fichas novas e", len(ed), "edições em seedance/lote-fichas.json. As edições usam a ficha de origem: gere as novas primeiro (--so)")


if __name__ == "__main__": main()
