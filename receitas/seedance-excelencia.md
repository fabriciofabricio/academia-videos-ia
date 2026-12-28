# Seedance no nível da referência: o que ela faz, o que fazemos, o que falta

> **Animação 3D estilo Pixar (desde 24/12/2026):** siga `receitas/animacao-pixar.md`, que vence esta receita onde as duas discordarem (tabela da §13 de lá): atuação contida, no máximo 3 planos por geração, sem quadro-chave.

06/12/2026. Referência: `m1707520464419296_E_vBcybCu38.mp4` (anúncio Pixar da Lymphoria, a mesma base do ia11).
Comparado com o nosso `projetos/<nome>/seedance/takes/t02_seedance_2.5_draft.mp4`, que o usuário reprovou: "animação e movimentos horríveis".
Material medido em `referencias/excelencia/` (cortes, folhas de quadros da referência e do t02).

## 1. O que a referência faz (medido, não opinião)

| Item | Referência | Nosso t02 |
|---|---|---|
| Duração | 9 min 14 s | 14 s |
| Planos | **192**, um a cada **2,3 s** (mediana). 63% entre 1 e 3 s | 3 planos de 4 a 5 s |
| Enquadramento | **Close e meio-close**: o rosto ocupa 40-60% da tela. Ombro do outro personagem desfocado em primeiro plano (OTS). Personagem fora do centro | Corpo inteiro ou plano médio, personagem **no centro**, simétrico, rosto pequeno |
| Atuação | Exagerada e legível no celular: olho revirando, careta, sobrancelha, boca torta, um gesto claro por plano | Rosto neutro ou sorriso duro, olhando para a lente, corpo travado |
| Câmera | **Quase parada.** Empurrão lento ou pan motivado pelo olhar (a avó vira e a câmera vai até o retrato do bebê). Nenhum "efeito" | Preset em todo plano (Head-on Follow, Truck Right, Rack Focus) e regra "nunca plano parado" |
| Fundo | Desfocado (profundidade de campo rasa), poucos figurantes, mas **cheio de objetos com história e personagens interagindo com eles** (ver 1.1) | Escritório lotado e nítido, figurantes genéricos, ninguém mexe em nada |
| Luz | Quente, suave, motivada (janela/abajur), luz de recorte nos cabelos, sombras ricas | Laranja de pôr do sol, chapada e saturada |
| Cobertura de diálogo | Campo e contracampo, OTS, **plano de reação mudo** depois da fala | Um plano por fala, sem reação |
| Piadas e lembranças | **Planos separados e literais**: pernas de cimento com cone, filho de óculos com drinque em Phoenix, gato com o chinelo, peru de Páscoa, lembrança subindo a escada | A piada (fumaça verde, suculenta murchando) dentro do plano de diálogo, pequena |
| Produto | Inserts limpos (frasco na mão, conta-gotas em macro), packshot, selo de garantia, cartão de oferta | Ainda não chegamos lá |
| Texto na tela | Legenda queimada curta (2-5 palavras) e cartelas de capítulo ("SUNDAY CHURCH", "WEEK 2") | "no subtitles" na geração (certo) e nada na montagem ainda |
| Resolução | **360x640** e muito melhor que o nosso: a qualidade não vem da resolução | 480x854 |

**Conclusão da análise:** o "cinematográfico" da referência vem de **montagem, enquadramento, atuação e luz**. A câmera é
quase parada. Fizemos o contrário: câmera sempre em movimento, cenário cheio e planos abertos e longos.

## 1.1 O cenário vivo (correção do usuário, 06/12): de onde vem a vida da referência

O usuário apontou que a diferença principal é o **cenário vivo, com várias interações com o cenário**. Revi 8 planos quadro a
quadro (`referencias/excelencia/ref1/folha_vivo.jpg`). A vida **não** vem de figurantes nem de câmera passeando; vem do
personagem **mexendo nas coisas do lugar o tempo todo**, e cada objeto conta a história:

1. **Mãos sempre ocupadas com um objeto do cenário, enquanto fala.** É a "tarefa de cena" do teatro.
   - Exemplos: a avó preenche a cruzadinha a lápis enquanto discute; tenta abotoar a blusa enquanto fala de não conseguir
     se vestir; gira a xícara de chá; apoia a mão na maca do médico; segura a Bíblia no colo; o andador tem bolinhas de tênis
     nos pés.
   - O objeto mostra o problema sem precisar dizer (mostrar, não contar).
2. **Reação em cadeia com objetos (piada física).** O chinelo escorrega da escada → quica → o gato pega no tapete → a
   cadeira-elevador fala "Please remain seated". Causa e efeito, com som em cada batida.
3. **O cenário reage ao personagem.** Coisas caem, rolam, balançam, o gato se mexe, o elevador de escada anda. Ninguém está
   "parado posando".
4. **Cenário cheio de objetos com história**, perto dos personagens e na frente da câmera:
   - porta-retratos de família na escada, tapete trançado, relógio, cafeteira, chinelos lilás, xícaras, fichas do consultório;
   - os objetos voltam em outras cenas (continuidade).
5. **Personagens de fundo reagem ao principal**, sem roubar a cena: a vizinha de banco na igreja se inclina para ouvir, a
   colega olha de lado. É uma reação, não "gente trabalhando".
6. **Corpo inteiro atuando junto com o objeto.** Tornozelos inchados e chinelos em quadro; pernas de cimento com cone
   (metáfora literal virando objeto).

**No nosso t02 faltou exatamente isso:**
- o Lucas anda com as mãos vazias;
- a Bia segura os copos parada;
- os colegas são figurantes genéricos ao fundo;
- não há nenhum objeto que cause, sofra ou mostre o cheiro.

**Como gerar (técnica para testar):**
- **Quadro-chave com o objeto na mão ou em contato** com o personagem. O vídeo só anima bem o que já está no quadro.
- **No prompt, uma tarefa contínua por personagem, ligada à fala.** Ela não para durante a fala. Exemplo: "while saying
  the line, Lucas keeps pressing his elbows to his ribs and sniffing his own collar".
- **Uma reação em cadeia por cena, com som em cada batida**: o cheiro → a folha da planta murcha → cai na mesa → o colega
  afasta a cadeira com o pé. Os sons ficam na trilha-guia.
- **Objetos da marca e da história no cenário** (desodorante velho na gaveta, camisa reserva, perfume da Bia), repetidos
  entre cenas.
- **Um personagem de fundo que reage**, nunca uma multidão.
- **Ficha do objeto** quando ele importa (como fazemos com o sabonete): forma e cor travadas.

## 2. O que a pesquisa diz (resumo; fontes no fim)

1. **Anúncios Pixar de alto desempenho** (Resilia, True Nutra, RYZE, Tradesman, Quasi):
   - planos de **1,9 a 2,2 s**;
   - 2 a 9 min;
   - gancho de vergonha ou humilhação na 1ª pessoa;
   - produto só depois de ~40% do vídeo;
   - legenda curta.
   O truque para cortar tanto: **10 clipes viram 24 planos** porque metade dos planos são **recortes 1,2-1,4x** do mesmo clipe
   (Ghostfeed).
2. **Fluxo dos profissionais:** **quadro perfeito primeiro, depois anima.** Um quadro inicial por clipe, clipe de 5 s em
   imagem-para-vídeo (o quadro É o primeiro quadro), voz no ElevenLabs, edição com recortes. Um criador usou Kling 3.0
   (primeiro + último quadro) no gancho e Seedance no resto.
3. **Atuação:** "o Seedance renderiza comportamento observável, não estado interno".
   - **Jogar uma ação, não um humor**: um gesto por plano.
   - Quem não fala mantém **micro-movimento** (não congela).
   - O rosto de quem fala fica estável; **a reação grande vai no plano mudo** depois da fala.
4. **Câmera em diálogo:** close a meio-close, na altura dos olhos, lente mais longa, **movimento mínimo**. "Câmera passeando e
   cobertura grande que quebram a intimidade" é o defeito típico (slop). **Um movimento por plano, e só com motivo**:
   empurrão = percepção; afastar = revelação; parado = segurar a respiração.
5. **Prompt:** "o menor prompt que especifica a produção". Ordem: formato, sujeito, ação, ambiente, câmera, visual, tempo,
   áudio e restrições. Ações observáveis em vez de adjetivos. Sem regras que se contradizem.
6. **Fala:** close ou meio-close, rosto de frente, sem nada na boca, frase curta, ~1 s de folga no fim, um falante por plano,
   cortar entre eles. Para boca exata na gravação: ferramenta de lip-sync depois (re-sincroniza o clipe aprovado).
7. **Draft:** é **pré-visualização**. O certo é escolher o take no draft e **finalizar o mesmo take em 1080p** (mesmo prompt,
   referências e seed; ~4,5x o preço). Prazo de 7 dias. Na referência a qualidade não vem da resolução, mas o draft pode
   perder detalhe de animação (não medido).
8. **Quadros Pixar:** "stylised 3D animated feature-film still", proporções de adulto ("not a child, not chibi"), olhos
   expressivos, luz principal quente + luz de recorte, profundidade de campo rasa, close. Varie um eixo por vez (ângulo OU luz).

## 3. O que já fazemos certo (manter)

- Fichas e elementos por personagem; quadros-chave por plano; uma imagem por cenário.
- Voz no ElevenLabs antes de tudo; trilha-guia; `conferir_take.py`.
- Um falante por plano; fala ≥1 s depois do corte; câmera assentada antes da fala.
- Paleta única; draft para testar.

## 4. O que fazemos errado ou deixamos de fazer (em ordem de impacto)

1. **Planos longos e poucos.** 3 planos de 4-5 s por geração. A referência corta a cada 2,3 s.
   → Montar com planos de 1,5-3 s: mais planos curtos e recortes 1,2-1,4x dos clipes bons.
2. **Enquadramento aberto e centralizado.** Os quadros Q* são planos médios com o personagem no meio.
   → Refazer os quadros-chave em **close/meio-close**, OTS com ombro desfocado, personagem fora do centro, ângulo levemente baixo.
3. **Atuação neutra.** O prompt descreve humor ("stiff forced smile").
   → Uma ação física por plano ("revira os olhos e solta o ar pelo nariz"), quadro-chave já com a expressão exagerada,
   **plano de reação mudo** para cada fala importante.
4. **Câmera forçada.** Preset em todo plano + "never a locked-off static frame" + "camera travels through layers". Isso gerou
   o movimento que o usuário chamou de horrível.
   → Fala com câmera **parada** ou empurrão mínimo; preset só em 1-2 momentos do filme inteiro (o PUFF do Dolly Zoom).
   **Tirar a regra "mundo vivo"** que entrou em 06/12.
5. **Fundo poluído e nítido.** 4-6 figurantes trabalhando, monitores e plantas passando na lente.
   → Fundo simples, **desfocado**, 1-2 figurantes no máximo e só quando contam a piada.
6. **Luz laranja chapada.** → Luz motivada suave: janela + luz de recorte, sombras com cor, sem "pôr do sol".
7. **Piada dentro do diálogo.** → Piadas e metáforas em **planos próprios**: fumaça verde envolvendo a câmera, a suculenta
   murchando em close, colega com a gola no nariz em close.
8. **Prompt de ~5.000 caracteres com dezenas de regras.** Várias se contradizem (câmera sempre em movimento x câmera assentada
   na fala). → Prompt curto por plano: quem, ação observável, enquadramento, luz e a fala.
9. **Takes de 3 planos com quadros "não fixos".** → **1 plano por geração, 4-6 s, quadro-chave como 1º quadro** (imagem-para-
   vídeo). É o fluxo dos anúncios que funcionam e dá controle total do enquadramento.
10. **Só draft.** → Draft para escolher; **finalizar em 1080p só os aprovados** (pedir ok do custo).
11. **Sem legenda e cartelas.** → Legenda queimada curta e cartelas na montagem (não na geração).

## 5. Receita nova proposta (para testar no t02 antes de mudar o resto)

1. **Decupagem em planos curtos, cada um com interação com o cenário (1.1).** O t02 vira 6 planos:
   - **Fumaça e reação em cadeia:** o Lucas passa e a fumaça verde vira a folha do calendário da mesa, derruba um porta-lápis
     e faz o ventilador de mesa engasgar.
   - **Close das mãos e axilas:** ele aperta os cotovelos nas costelas e cheira a própria gola de relance.
   - **Colega reage com o objeto da mesa:** puxa a gola até o nariz e empurra a cadeira de rodinhas para trás com o pé.
   - **Insert da suculenta:** a folha murcha, cai no teclado e a tecla repete letras na tela.
   - **OTS da Bia, câmera parada:** ela equilibra os dois cafés, encosta a porta de vidro com o quadril e oferece um (fala).
   - **Close do Lucas no "Valeu...":** pega o copo só com o antebraço, o café balança e respinga; segue a reação muda.
2. **Quadros-chave novos** (ChatGPT): close, fundo desfocado, luz de janela + recorte, expressão já exagerada no quadro.
3. **Gerar cada plano sozinho**, 4-6 s, quadro como 1º quadro, prompt curto, câmera parada ou empurrão mínimo, draft 480p.
4. **Montar** cortando a cada ~2 s (com recortes), voz do ElevenLabs, legenda curta.
5. **Mostrar ao usuário.** Se aprovar, finalizar em 1080p e aplicar no filme todo.

## Fontes

- [Ghostfeed: anúncios 3D estilo Pixar (21 anúncios, 7 marcas)](https://ghostfeed.ai/blog/pixar-style-3d-story-ads-with-ai)
- [Ghostfeed: anúncios de drama estilo Pixar](https://ghostfeed.ai/blog/pixar-drama-ads-with-ai)
- [Dreamina: guia de prompt do Seedance 2.5](https://dreamina.capcut.com/seedance/seedance-2-5-prompt)
- [OpenArt: guia do Seedance 2.5](https://openart.ai/blog/seedance-2-5-prompt-guide/)
- [Emily2040/seedance-2.0 (direção, atuação, áudio)](https://github.com/Emily2040/seedance-2.0)
- [WaveSpeed: diálogo com lip-sync no Seedance 2.5](https://wavespeed.ai/blog/ai-guides/ai-lip-sync-dialogue-scenes-with-seedance-2-5/)
- [seedance.tv: multi-shot](https://www.seedance.tv/blog/seedance-2-0-multi-shot)
- [MindStudio: timeline prompting](https://www.mindstudio.ai/blog/timeline-prompting-seedance-2-cinematic-ai-video-3)
- [Picsart: draft mode do Seedance 2.5](https://picsart.com/blog/seedance-2-5-draft-mode-explained/)
- [Lumetrify: anúncio Pixar com Kling 3.0 + Seedance](https://www.lumetrify.com/pixar-ad)
- [Comparativo de lip-sync em modelos de vídeo](https://maxfusion.ai/blog/ai-video-models-lip-sync-2026)

## 6. "Parecem imagens andando" (usuário, 06/12): estilo Up e animação de verdade

O usuário reprovou o caminho "quadro perfeito + câmera parada" antes de gerar ("parecem imagens andando, você está extraindo 0
capacidade do Seedance"). Ele pediu para refazer tudo no estilo de animação de **Up - Altas Aventuras**.

**Por que fica com cara de foto animada:**
- O quadro-chave entra como 1º quadro ("starts EXACTLY on {IMG}"), então o Seedance vira um animador de imagem: mexe pouco o
  que já está pronto.
- Somam-se câmera travada, gesto pequeno ("micro-movimento") e, talvez, o draft.
- O resultado é o personagem posando com um leve balanço.

**O que o Seedance faz de melhor:** **referência para vídeo** (multimodal). Ele monta a cena a partir das fichas e do cenário
e coreografa sozinho o corpo inteiro, a física, a câmera e os cortes de vários planos numa mesma geração.

**Receita nova:**
1. **Visual do zero no estilo de Up** (`projetos/<nome>/ferramentas/estilo_imagens.py`, imagens em `projetos/<nome>/seedance/imagens_up/`):
   caricatura com forma geométrica forte (Lucas = retângulo comprido e mole; Bia = círculos; Caio = quadrado/triângulo;
   Regina = retângulo de quinas), superfícies simples e pintadas, paleta quente de livro ilustrado.
2. **Sem quadro inicial.** Referências = fichas (elementos) + cenário + produto. Quadro-chave só como storyboard solto, se
   precisar de um enquadramento específico.
3. **Prompt de animador**, não de fotógrafo:
   - ação grande de corpo inteiro com os princípios de animação: antecipação, comprimir e esticar, passar do ponto e voltar,
     continuidade do movimento, ação secundária;
   - tempo de desenho animado: rápido entre poses fortes, com pausas para a piada;
   - a câmera acompanha a ação quando ela anda e para na fala.
4. **Vários planos curtos numa geração** (10-15 s, 4-6 planos, corte seco que o próprio Seedance faz), o diálogo em meio-close.
5. **Testar o modelo cheio contra o draft** num mesmo take antes de decidir. O draft pode estar tirando animação.
