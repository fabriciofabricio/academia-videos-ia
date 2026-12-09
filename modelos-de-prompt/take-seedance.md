# Prompt de um take no Seedance 2.5 (padrão validado)

O `plano_takes.py` do molde monta este texto sozinho a partir do roteiro. Aqui está a forma atualizada para entender ou escrever à mão no Dreamina sem cair em câmera lenta, olhar travado nem trilha musical indesejada.

## 1. Modelo para diálogo / comédia / drama falado (áudio seco, sem trilha inventada)

```
<BLOCO DE ESTILO do formato (sem palavras negativas — ver §3)>
REFERENCE KEY: {EL:U_LUC} = Lucas. {IMG:U_BANH} = the office restroom. {IMG:U_MANCHA} = the sweat patch reference.
Production Audio: {AUD} is the exact dry un-scored Brazilian Portuguese boom-mic location recording of this scene (raw dialogue voices and realistic physical foley, natural room air between lines without any background music or musical score). From 1.0 to 4.8 s LUCAS (muttering to himself) says: "Troquei de camisa duas vezes... e ainda tá fedendo." Lip-sync each line strictly on its assigned speaker from the very first word, spoken smoothly once with natural jaw and lip articulation; everyone else keeps lips softly closed with gentle micro-breathing. Vocal sounds happen strictly where they occur in {AUD}. Actions land on their sounds.
<REGRA DO LUGAR: marcos físicos visíveis no cenário vazio — ex. porta à ESQUERDA, espelho à DIREITA; posições fixas e ordem 1º/2º/3º>
<BLOCO DE ESTADO positivo, se houver: ex. suor só nas axilas em {IMG:U_MANCHA}>
A scene in 3 shots with clean hard cuts:
[0.0-4.9s] Shot 1: medium close-up of LUCAS in the restroom mirror, the camera settled. He lifts one arm smoothly checking the wet patch, drops his arm tapping the sink edge, and mutters his line to his reflection with an expressive frustrated grimace.
[4.9-6.4s] Shot 2: close-up from the side (OTS keeping sink and wall tiles visible): <ação física contínua com objeto>.
[6.4-9.0s] Shot 3: <reação no tempo certo, mantendo movimento no cenário ao fundo>.
After the last shot holds, keep subtle natural breathing and gentle ambient life until the very end.
```

## 2. Variante para história cantada (Suno / música já pronta)

Quando `{AUD}` já é a música cantada do Suno, troque a linha de áudio por `Audio Track:` e informe os **segundos exatos de cada frase cantada** (sem colar letras sensíveis de moderação em cenas de cama/romance):

```
Audio Track: {AUD} is the sung narrator soundtrack in Brazilian Portuguese. Characters on screen keep lips silent for singing (moving mouths only for soft breaths, surprise, or yawns). Hit each physical beat right on the vocal phrasing of {AUD}: Beat 1 (0.28–3.38 s), Beat 2 (3.76–6.06 s), Beat 3 (6.18–9.16 s), Beat 4 (9.34–10.60 s).
```

## 3. O bloco de estilo do take (100% POSITIVO)

As palavras que dão vida real ao movimento (nunca escreva negativas aqui — o Seedance obedece às palavras citadas mesmo negadas):

- **Animação 3D:**
  `"Lively animator acting at brisk real-world 24 fps timing: crisp anticipation, expressive brow and eye squash-and-stretch, physical follow-through on hair and clothes, secondary actions, and snappy rhythmic beats. Keep the exact set alive in every shot using real objects from the room (oscillating fan, curtain breeze, flickering lamp, moving props). Vertical 9:16 composition, clean borderless animation frame, pure visual storytelling."`
- **Fotorrealista (live-action):**
  `"Shot on ARRI Alexa with 35mm and 85mm prime cinema lenses, f/1.8 shallow depth of field, rich natural skin texture with visible pores, fine 35mm film grain, motivated natural sunlight. Authentic human behavior at brisk true-to-life 24 fps speed (natural blinking, gentle chest breathing, hands occupied with real props, candid 3/4 eyelines toward scene partners or objects). Camera settles steady before every line. Vertical 9:16 composition placing eyes in upper two-thirds, clean borderless picture, pure visual storytelling."`

## 4. Regras obrigatórias (anti-travamento e anti-erro)

1. **PROIBIDO usar frases negativas no prompt de vídeo:** nunca escreva `"never slow motion"`, `"slowly"` (em ação de ator), `"never looking into the camera lens"`, `"eyes WIDE OPEN"`, `"no subtitles"`, `"no on-screen text"`, `"no music"` ou `"no green / no smoke"`. Negar uma palavra atrai câmera lenta, olhar fixo para a lente, congelamento, legenda falsa ou fumaça verde. Descreva só o positivo.
2. **PROIBIDO escrever `"Soundtrack:"` em takes de diálogo:** `"Soundtrack:"` faz o Seedance compor música dramática por cima da fala. Use sempre **`Production Audio:`** + *"dry un-scored boom-mic location recording only ... without any background music or musical score"*.
3. **Plano 1 sempre com ação contínua desde 0.0 s:** nunca descreva só pose estática (*"sits looking at him"*), porque gera quadros congelados. Dê gestos concretos contínuos + elementos vivos do cenário já visível na foto (ventilador oscilando, xícara, celular, cortina).
4. **Reação dentro do mesmo plano + close ancorado:** em humor/drama, quem sofre a ação já começa a reagir antes do corte seguinte; nos closes de reação, ancore com **OTS** (ombro desfocado do outro personagem ou parte da cama/mesa) para não flutuar num fundo vazio.
5. **Cenários vazios e zero reflexo em vidro:** nunca anexe cenário com pessoas posando nem peça `"reflection in glass"` em tomada aberta (cria rosto fantasma). Trave esquerda/direita e ordem `1st/2nd/3rd` por marcos físicos da foto e repita quem está atrás nos planos médios.
6. **Mãos livres, piscina parada e pele natural:** copo/celular sempre na **mão externa** (sem tampar corpo/decote na câmera); para pele negra/morena use *"natural unretouched matte-satin skin, zero glossy shine"* (nunca `"luminous"`); piscina sem gente = *"completely still mirror-like water"*; abaixar no chão = lente `28mm` + *"generous headroom"* + levantar girando no mesmo plano.
7. **Filtro de moderação (erro 20114 / Community Guidelines):** evite palavras ou trechos de letra sobre tirar roupa/camisa ou beijo em cena de cama; descreva gestos leves com roupa completa e, se um nó cair na moderação, crie um id novo.
8. **Tempos reais:** câmera assenta `>= 0,3 s` antes de cada fala; 3 a 5 planos de ~1,5 a 4 s com cortes secos; mudou imagem ou prompt, id novo (`u01e` → `u01f`).
