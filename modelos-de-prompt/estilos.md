# Blocos de estilo aprovados

Cada formato tem um bloco de estilo que vai no começo de **todo** prompt de imagem (e, no Seedance, de todo prompt de take).
Os três abaixo foram aprovados em vídeos reais. Troque o bloco e mantenha o resto do método.

O texto em inglês funciona melhor nos modelos de imagem e de vídeo. As partes em MAIÚSCULAS são as que o modelo precisa
levar mais a sério. As negações do fim ("NOT photorealistic") dizem o **estilo** a evitar, não um objeto: aí elas funcionam.

## Pixar "Up" (ia11, Seedance)
Personagem:
```
ART STYLE (most important): a frame from a 3D animated feature film in the art style of Pixar's "Up" (2009). Strongly
CARICATURED, graphic shape language: every character is designed from one or two bold simple shapes (square, rectangle,
circle, triangle) with pushed proportions: big expressive heads, chunky hands, small or stubby bodies where the design asks
for it, big noses and ears allowed; simple clean silhouettes readable in black. Smooth simplified stylised surfaces with a
soft painterly finish (no pores, no realistic skin, no plastic shine), slightly matte clay-like skin, hair as simple
sculpted shapes, simple fabric folds. Warm storybook colour palette, saturated but soft, cinematic soft key light with a
warm rim light. NOT realistic proportions, NOT photorealistic, NOT generic AI 3D, NOT anime, NOT 2D.
```
Lugar:
```
ART STYLE (most important): a background from a 3D animated feature film in the art style of Pixar's "Up" (2009):
stylised, slightly exaggerated and simplified shapes (chunky rounded furniture, playful proportions, a little crooked and
handmade), soft painterly textures, a warm storybook palette, soft cinematic light with colour in the shadows, gentle
atmosphere. Readable, uncluttered, like a set designed for animation, not a photo. NOT photorealistic, NOT generic AI 3D,
NOT 2D.
```

## Fotorrealista (ia6 / ia12 — Colab LTX-2.5 e Seedance 2.5)
Cena (imagem estática / referência):
```
RENDER STYLE (most important): an ULTRA-PHOTOREALISTIC still frame from a high-end live-action TV commercial, shot on an
ARRI Alexa cinema camera with a 35-50mm lens. Real people with natural skin texture: visible pores, fine lines, slight
redness, peach fuzz, realistic subsurface scattering, natural catchlights in the eyes, individual hair strands. For brown
and Black skin tones, use natural unretouched matte-satin skin with real pores and gentle realistic daylight shadows,
zero glossy shine. Natural motivated lighting, shallow depth of field with soft creamy background bokeh, realistic color
grading, very subtle film grain. It must look like a real photograph of real people, NOT CGI, NOT a 3D render, NOT an
illustration, NOT airbrushed, no plastic or waxy skin, no over-sharpening.
Characters must look exactly like their attached reference photos (same face, age, hair, beard, skin, body and clothes).
Only the people described are in sharp focus; background people (if any) are blurred and nobody else stands between the
camera and the main characters. Natural anatomy: exactly five fingers per hand. Keep faces and the key action in the upper
two thirds of the frame. No text, no letters, no logos, no team crests, no readable signs, no watermark. Vertical 9:16.
```
Estilo no prompt de vídeo do Seedance 2.5 (somente termos positivos):
```
Photorealistic Brazilian contemporary live-action cinema drama, shot on ARRI Alexa with 35mm and 85mm prime cinema lenses,
shallow depth of field (f/1.8) with soft creamy bokeh background, rich natural skin texture with visible pores and subtle
sheen, fine organic 35mm film grain, motivated natural sunlight or warm practical light matching the real environment behind
every character. Authentic human behavior at brisk true-to-life 24 fps speed (natural gentle blinking, soft chest breathing,
hands naturally holding real props, candid three-quarter eyelines toward scene partners or objects, soft breeze moving
hair and foliage). The camera moves gently only during silent action and settles rock-steady before every line; vertical
9:16 composition placing eyes and faces in the upper two-thirds, clean borderless picture, pure visual storytelling. Dry
un-scored on-set boom-mic production audio only: raw dialogue voices and realistic physical foley, natural outdoor or room
air between lines without any background music or musical score.
```
Ficha:
```
an ULTRA-PHOTOREALISTIC studio portrait photograph of a real person, shot on a full-frame camera with an 85mm lens, soft
even key light. Natural skin texture with visible pores (and natural matte-satin finish on brown/Black skin tones, zero
plastic sheen) and the real marks of the person's age and lifestyle (as described), individual hair strands, natural eyes
with catchlights. NOT CGI, NOT a 3D render, NOT an illustration, NOT airbrushed, no beauty filter.
```

> **Atenção:** no bloco de **imagem** (ChatGPT/Gemini), negações de estilo como `"NOT CGI, no watermark"` funcionam bem; já no **vídeo do Seedance 2.5**, evite qualquer frase negativa (`"never slow motion"`, `"no subtitles"`, `"never at the camera lens"`, `"eyes WIDE OPEN"`, `"luminous"` em pele escura) e escreva só o comportamento positivo desejado.

## Cutscene de PS2 (ia5)
O bloco completo (cena e ficha) está em `moldes/colab-ps2/modelos/imagens.json` (`estilo_cena`, `estilo_ficha`). O ponto
principal: descrever o PS2 em detalhe (low-poly, textura borrada esticada, cabelo em blocos, luz assada, serrilhado, 480i).
Anexar quadros de um jogo "3D moderno" como referência puxou o visual para longe do PS2.

## Outros estilos
Para anime, 2D ou VSL, escreva um bloco no mesmo molde: o que é (tipo de filme ou de foto), as formas, a superfície, a luz,
a paleta e, no fim, o que ele NÃO é. Teste com 3 retratos antes de gerar o resto (`receitas/seedance.md` §8).
