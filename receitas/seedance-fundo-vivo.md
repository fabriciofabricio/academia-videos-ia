# Fundo vivo e transição dentro do take (consulta)

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11` a `ia22` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.

Duas técnicas que nasceram num hook 3D de 15 s (ia22) e continuam valendo: no modo B da animação Pixar (`receitas/animacao-pixar.md` §7B) e em qualquer cena com
gente ao fundo no Seedance.

> **O que ficou para trás:** aquele hook também usava câmera sempre no ombro, uma reação a cada meio segundo e imagem de começo e de fim de gesto. Aplicado ao vídeo
> inteiro, isso saiu agitado e artificial e foi reprovado. Em animação Pixar, siga a receita `receitas/animacao-pixar.md`.

## 1. Fundo vivo (o defeito que mais escapa)
O Seedance congela a plateia na pose do quadro-chave, e "everybody moves" vira papel de parede. O que resolveu:
1. **Alguém cruza o quadro logo atrás do casal**, já no primeiro quadro: "two people are already squeezing along the row right behind LEO, from left to right, crossing the whole frame".
2. **Três ou mais pessoas nomeadas pela roupa**, cada uma com ação de começo e fim: "the man in green bends over laughing, straightens up and slaps his neighbour".
3. "No two people move together" e as fileiras deslizando com paralaxe.
4. **Plano aberto em que a câmera pousa:** um quadro só, pedido como "the place, clothes and composition of {IMG}, everybody already in full motion when the camera lands". "Lands on A, then becomes B", com a plateia igual nos dois quadros, congelou.
5. **Close:** fundo escuro e muito desfocado, só vultos de cabeça e ombro passando e três ou quatro luzes fracas. Mão, rosto ou luz grande atrás vira defeito.

Só citar "somebody squeezes past the row" não bastou no hG4b. No hG4d a frase dizia **quem, atrás de quem e em que sentido**; no hG7g, também **quando**
("in the very first frame"). E o mesmo prompt varia de uma tentativa para outra: por isso são duas por take, e o fundo é medido em cada uma.

Em outro lugar, troque as pessoas: no café, garçom que cruza com bandeja; na rua, pedestres; no escritório, colega que passa com papéis.

**Como conferir:** `python projetos/<nome>/ferramentas/vida.py fundo P0030a 2.4 4.2 0 0 100 30` (molde `pixar`) mede só a faixa do fundo e salva a tira do recorte.
Em plano aberto, os aprovados mediram 19%, 28% e 44% da área se mexendo; os reprovados, de 0% a 14%.
O número engana em dois casos: plateia vista de muito longe mede baixo mesmo viva, e no close o cabelo e o rosto entram na faixa e inflam. Olhe sempre a tira: alguém tem de
mudar de lugar entre os quadros.

## 2. Transição dentro do take
É um plano de 0,3 a 0,5 s. Fórmula: **"ONE very fast ..., a third of a second long" + borrão descrito + "small overshoot when it lands".** O destino vai descrito em texto.

| Passagem | Texto | Take real |
|---|---|---|
| casal → rosto dela | push in, "everything smears with motion blur" | hG1a |
| arena → telão | zoom, "lamps stretch into radial streaks" | hG2b |
| arquibancada → casal | zoom, "phone lights stretch into radial streaks" | hG3b |
| costas do apresentador → casal | "swings round the HOST's shoulder" | hG4d |
| arena → banheiro (outro lugar) | whip pan, "out of the same streaks comes a bright bathroom" | hG6b |
| telão → escada | tilt down, "vertical streaks" | hG7g |

O corte da montagem cai no meio do borrão. Nunca zoom, tremor ou dissolução de editor. Se o take pousa parado e só depois ganha vida, salte do quadro mais borrado
direto para o trecho vivo.

## 3. Sintoma → conserto
| Sintoma | Take | Conserto |
|---|---|---|
| Pessoas atrás "parecem apenas uma imagem"; quadro largo demais | hG5a | fundo escuro e desfocado com vultos passando; "her FACE alone fills the middle of the frame, the frame ends at her collar" |
| Mãos estranhas e retângulos brancos no fundo do close | hG5c | "only heads and shoulders"; "three or four tiny faint round lights" |
| Olhos virados para cima na fala | hG5e | "lids half lowered, brows down, eyes locked on the lens" no lugar de "eyes open wide" |
| Fundo clareou para violeta e parou | hG5f | "a night-time DARK NAVY, darker than her sweater and as dark as in {IMG}" |
| Plateia parada depois do zoom | hG3a, hG3c | pular a parte morta no borrão e usar o trecho vivo de outro take |
| Plateia parada atrás do casal | hG4b → hG4d | "two people squeeze along the row"; "everybody in motion" no lugar de "like {IMG}" |
| Plateia parada depois do tilt | hG7b → hG7g | tirar o quadro do fim com a plateia igual; gente já cruzando no 1º quadro |
| Cabelo cobriu o rosto | hG7c | "long hair hanging down her back and swinging softly" no lugar de "hair flying" |
