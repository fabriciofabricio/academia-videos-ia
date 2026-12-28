# Hook cinematográfico no Seedance: o método do hook 2 do ia12

> **Animação 3D estilo Pixar (desde 24/12/2026):** siga `receitas/animacao-pixar.md`, que vence esta receita onde as duas discordarem (tabela da §13 de lá): atuação contida, no máximo 3 planos por geração, sem quadro-chave.

> **Como ler esta receita:** ela conta como os vídeos de exemplo foram feitos, com os números reais. Onde aparece `projetos/<nome>/`, troque pelo seu projeto (criado com `python kit/novo.py`). `ia11`, `ia12`, `ia13` são os vídeos de exemplo do curso; os códigos de take (`t08g`, `h01b`) são casos reais que viraram regra.


Receita do hook 2 do ia12 ("Caridade e a Conta do Jantar", 13/12/2026), que o usuário aprovou como "muito melhor". O hook tem três
takes (h2_t01d, h2_t02c, h2_t03d), de 17 a 20 s, cada um com 5 planos, todos na mesma piscina. O código está em
`projetos/<nome>/ferramentas/plano_takes.py` (blocos `_H2_*` e a função `_h2`), e os blocos de texto genéricos estão em
`moldes/seedance/blocos_hook.py`.

Use para toda **abertura com conflito em grupo num lugar só**: flagra, humilhação, traição, revelação, alguém roubando a namorada.
Este guia se soma, sem substituir, a `receitas/seedance-direcao.md` (planta + CÂMERA/QUADRO/AÇÃO) e a
`receitas/seedance-erros.md`. Leia os dois antes.

---

## 1. Antes de escrever: a geografia e a continuidade dos takes

O hook é uma cena só, partida em três gerações. O Seedance não lembra nada de um take para o outro, então tudo o que liga um take ao
seguinte tem de estar escrito em cada um.

1. **Uma planta para os três takes**, repetida igual em todos (`_H2_PLANTA`):
   - a geografia: porta à ESQUERDA, deck no meio, piscina à DIREITA, jardim e palmeiras ao fundo;
   - a linha de 180° (porta ↔ piscina) e o lado em que a câmera fica;
   - o lado da TELA de cada um *quando divide o quadro* com o outro (o protagonista à esquerda, as mulheres à direita);
   - a ordem fixa do grupo: Vanessa mais perto da casa, Camila no meio, Larissa na beira da piscina.

   A regra de lado vale "quando dividem o quadro": se ela for absoluta, ela contradiz o plano da mulher de costas, que fica à
   esquerda.
2. **Um motivo físico para a cena funcionar.** A Vanessa fica de costas para a porta, e por isso não vê o Rafael chegando. A Camila
   fica de frente, e por isso o vê primeiro. Escreva o motivo na planta.
3. **Cada take começa onde o anterior terminou.** Abra o blocking com "It starts where the previous scene ended: ..." e diga o estado
   de cada pessoa e de cada objeto. Exemplo: o t01 termina com o sorriso do Rafael sumindo e a caixinha na cintura, e o t02 começa
   "the last trace of his hopeful smile is gone ... the ring box at his waist".
4. **Objetos têm trajeto completo:** onde estão, onde caem, onde ficam e quem pega, em todos os takes. *Erro achado na revisão:* a
   caixinha caía na porta e rolava até a Vanessa, e no take seguinte o Rafael a pegava "na porta". Agora ela cai entre os pés dos
   dois, ao lado da sandália dela, e ele se ajoelha ali.
5. **Confronto de perto:** a um braço de distância. Assim o plano por cima do ombro sai natural, a humilhação é maior e o rival tem
   um espaço onde "se meter".
6. **A mesma roupa, escrita uma vez por pessoa na planta e igual nos três takes** (`_H2_ROUPA`). A chave de referências descreve o
   que distingue cada um (`_H2_CHAVE`). Com dois homens parecidos, o protagonista vem primeiro e a chave diz "a different man from
   Rafael: blond, clean-shaven".

## 2. A estrutura do hook (a decupagem que funcionou)

| Take | Função | Planos |
|---|---|---|
| 1. O comentário | Plantar a humilhação e mostrar que ele ouve | (1) Travelling lateral dentro da casa: o protagonista com a aliança, e o grupo visível pelo vão da porta (mostra a geografia em 2 s). (2) **De baixo para cima** por trás da mulher principal, de costas, revelando as amigas conversando de frente. (3) A fala da amiga por cima do ombro da outra. (4) Close da principal. (5) **Recuo que revela** o protagonista ouvindo no vão da porta, atrás dela, na frase de impacto |
| 2. O flagra | O confronto | (1) Close da reação, dentro da casa. (2) Plano aberto e baixo, do outro lado: ele sai, vai até ela e o objeto cai, no som da guia. (3) Por cima do ombro dela, a pergunta dele. (4) Close dela, no começo da resposta. (5) Por cima do ombro dele, ela e as amigas (uma gravando): a humilhação na frente de todos |
| 3. O golpe | O rival e o fecho | (1) Cochicho das amigas, com o rival entrando lá no fundo (a entrada fica plantada). (2) Plano aberto lateral da ação física, sem fala (o rival se mete na frente, beija e dá o tapa). (3) Por cima do ombro do rival, a fala ferida do protagonista. (4) Por cima do ombro do protagonista, a fala do rival. (5) Rente ao chão, com o objeto em primeiro plano: o protagonista ajoelha aos pés do casal, pega o objeto e vai embora |

Regras da decupagem:
- **Ação grande vai num plano sem fala**, e a fala vem no plano seguinte.
- **Fala longa vira dois planos, partidos na pausa real da gravação.** Pegue os tempos em `audio/palavras.json` (ex.: a Vanessa,
  "né?" termina 14,86 s e "Na" começa 15,10 s). A boca de quem fala aparece nos dois planos.
- **Nome no começo da fala** ("Bruno?!", "Rafael...", "Para, Camila!"): quem foi chamado fica só de nuca ou de ombro nesse plano.
- **A frase de impacto ganha ironia dramática:** o alvo dela aparece desfocado ao fundo, ouvindo.
- **Plano de corte que fecha o take:** gesto físico de derrota (ajoelhar, pegar, sair), sem fala.

## 3. Blocos fixos em todo take

Os textos prontos estão em `blocos_hook.py`. Troque só o lugar e os nomes.

1. **LUZ amarrada à imagem de referência:** "the same low warm golden late-afternoon sun as {IMG:...}, coming from one fixed
   direction for the whole scene". Não diga a direção (esquerda ou direita) se você não conferiu a imagem: o Seedance copia a luz
   da referência e brigaria com o texto. Diga o que tem de ficar igual de plano a plano: o lado iluminado do rosto, a luz de contorno,
   as sombras longas, o reflexo no vidro, o rebatimento do piso e o interior mais frio. Feche com o look (realces âmbar suaves, pele
   real, grão de 35mm).
2. **SOM:** diálogo limpo e cheio, piso de ruído quieto, só o ambiente nomeado (água da piscina, pássaros ao longe) e "zero wind
   noise, zero hiss, zero background music". **A imagem e o som têm de combinar:** palmeiras balançando na imagem viram "shhh" de
   vento no áudio (o problema de chiado do ia12, caso real de 12/12). Escreva "palm fronds barely stir in the still, windless air".
3. **OLHAR nas mulheres (pedido do usuário, vale para todo vídeo):** filme de glamour pelos olhos dos homens da cena:
   - câmera baixa, entre o joelho e o quadril, inclinada para cima;
   - corpo inteiro ou da coxa para cima, no lugar do close só de rosto;
   - a luz desenhando a silhueta e pose de modelo (peso numa perna, mão na cintura).

   Escreva sem as palavras que o filtro barra (curves, hips, glutes, tight, sultry, sexy). Use pernas, silhueta, cintura e "the high-cut
   line of her bodysuit". Para mostrar a parte de trás: "the whole back of her high-cut black bodysuit fully in frame from the top of
   her thighs up to the gold belt".
4. **CABEÇA inteira:** "whole head, hair and face inside the picture with clear headroom above, face in the upper third". Sem isso, o
   plano baixo de corpo cortou a cabeça da Larissa no meio da fala (16ad).
5. **CONVERSA da própria cena:** comportamento vivo de quem ouve, citando **só os objetos que existem na cena**. O bloco genérico
   `CONVERSA` cita copo, pente e alça de bolsa, e pode inventar esses objetos.

## 4. Câmera: o que funcionou e o que deu errado

- **De baixo para cima por trás da mulher:** câmera **a cinco passos**, bem atrás e centralizada nela, com 24mm. O plano começa no
  piso, com as sandálias e as pernas embaixo do quadro, e sobe por todo o corpo no primeiro segundo; depois a câmera assenta firme,
  em ângulo baixo. Peça "her ENTIRE body inside the frame from her sandals to the top of her head", "BOTH of her legs fully visible
  side by side, the left one and the right one" e uma faixa larga de chão entre ela e a borda.
  - Com "close behind" e "filling the left third", ela saiu cortada na borda (16ac).
  - Com três passos e "left half", ainda saiu só com uma perna (16ad).
- **Revelação por recuo:** close de 50-85mm, depois corte no mesmo eixo para 24-28mm, mostrando quem está ao fundo.
- **Por cima do ombro, com o rosto de quem ouve escondido:** "only the back of X's head and shoulder, soft, face hidden".
- **Plano rente ao chão** com o objeto da história em primeiro plano e as pernas do casal subindo pela borda.
- **Lentes:** 24-28mm para os planos abertos e baixos, 35mm médio, 50mm por cima do ombro, 85mm só para close de reação.
- **Movimento:** a câmera só se mexe em plano sem fala ou no primeiro segundo do plano, e "settled rock-steady" antes da fala.

## 5. Toque, beijo e tapa (escrita indireta)

- **Tapa:** "BRUNO's free hand lands one cheeky playful open-palm swat on the back of VANESSA's black bodysuit just below the gold
  belt (one crisp clap synced to {AUD})". Ponha o efeito na guia no segundo exato (`tapa_palma` no `filme.py`), escreva a reação dela
  ("rises onto her toes and laughs against his lips") e diga onde está o copo da outra mão.
- **Beijo:** "kisses VANESSA full on the lips", com os dois nomes e a roupa de quem toca (DIRECAO §5a).
- **Mão parada no corpo:** "his hand resting low on the back of her black bodysuit".
- **Quem se mete entre dois:**
  - por onde entra: "walks around VANESSA and cuts in right in FRONT of her, into the gap between her and RAFAEL";
  - o que faz com o terceiro: "his shoulder edging RAFAEL half a step back";
  - para onde todos ficam depois: "draws her a step to the RIGHT ... turns to face RAFAEL with VANESSA pressed to his side".

  Esse fim tem de bater com os planos seguintes. Se o take já gerado estava bom, mude só isso (`h2_t03d`).

## 6. Fluxo de trabalho

1. Escreva os takes com um construtor como `_h2(...)`. Ele junta a chave descritiva, o áudio, a planta com as posições, os blocos
   (luz, som, olhar, conversa) e os planos com `P(início, fim, tipo, câmera, quadro, ação)`.
2. Rode `python <projeto>/ferramentas/plano_takes.py` e depois `auditar_prompts.py <ids>`. Avisos falsos conhecidos neste tipo de
   cena:
   - "celular tocando": é a palavra "ring" da aliança;
   - plano longo: é o plano de grupo, como o de baixo para cima de 6,2 s;
   - "lugares diferentes": é a imagem do objeto.
3. Releia cada prompt inteiro, como ele vai para o canvas, e passe a lista de coerência da seção 7. No hook 2 essa leitura achou 9
   problemas que o auditor não pega.
4. Mande ao canvas com `python seedance/nova_versao.py <takes.json> antigo=novo --modelo seedance_2.5`. O
   hook vai em 720p, qualidade máxima, a pedido do usuário. Sem o perfil, dá o erro "canvas_read_denied".
5. **Conserto de take gerado:** `_derivar_final(antigo, novo, trocas)`, trocando só o trecho apontado. Take já gerado que o usuário
   ainda não avaliou fica como está: nada de trocar o prompt dele sem ele pedir.
6. Prompts de 12 a 13,5 mil caracteres foram aceitos e geraram bem.

## 7. Lista de coerência do hook (além do §7 da DIRECAO)

1. A planta é a mesma nos três takes, com a ordem do grupo e o lado da tela "quando dividem o quadro"?
2. Cada take abre com "It starts where the previous scene ended" e o estado de cada pessoa e objeto bate com o fim do anterior?
3. Todo objeto tem trajeto (cai onde, fica onde, é pego onde) igual em todos os takes?
4. A luz está amarrada à imagem e aparece o que tem de ficar igual de plano a plano? O som combina com a imagem (vento x palmeiras)?
5. Todo plano com mulher segue o OLHAR e a CABEÇA inteira, sobretudo os de fala?
6. Quem tem de aparecer inteiro: cinco passos, as duas pernas citadas e espaço até a borda?
7. A fala longa está partida na pausa real, com a boca visível nos dois planos? Quem é chamado pelo nome está sem rosto?
8. A ação física vai em plano sem fala, com o efeito na guia no segundo exato?
9. Quem se mete ou se move termina num lugar que os planos seguintes respeitam?
10. A frase de impacto tem ironia dramática (o alvo ao fundo, ouvindo)?
