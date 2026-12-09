# Seedance 2.5: Style, Camera motion e Palette (ferramentas de consistência do canvas)

Levantado em 05/12/2026, lendo o código do site e o endpoint `generation_specs` da sua conta, **sem gerar nada**. Catálogo e
prévias oficiais: `python seedance/presets_dreamina.py` → `referencias/dreamina-presets/` (`camera_mosaico.mp4` mostra os
20 movimentos lado a lado; `estilo/*.mp4` são as prévias dos estilos).

## 1. O que são (confirmado no código)

| Ferramenta | Quantos por geração | O que entra no pedido | Para que serve |
|---|---|---|---|
| **Camera motion** | **até 5** | nó "Camera motion {nome}" ligado ao vídeo + marca `{{motion:N}}` **dentro do prompt**, no ponto do texto em que é citada | movimento de câmera pronto e calibrado; cada marca vale para o trecho onde está, ou seja, **um movimento por plano** |
| **Style** | 1 | nó "Style {nome}" ligado ao vídeo | "aplica a mesma estética em todos os planos" |
| **Palette** | 1 | nó "Palette {nome}" (paleta oficial ou **criada a partir de uma imagem**, até 8 cores, a 1ª é a principal) | "mantém todos os planos na mesma paleta" |

- Valem no **Seedance 2.5, 2.5 Flash e 2.5 Draft**, em todos os modos, inclusive o `multi_modal` (o nosso, com fichas + quadros + trilha).
- **Só pelo site.** O `dreamina-canvas` não cria nós de ferramenta nem aplica presets diretamente pelo CLI. Pelo canvas no navegador (`seedance/movimentos_web.py` + `seedance/gerar_web.py`) é possível adicionar os marcadores no prompt.
- O servidor transforma o preset por dentro (o mesmo preset vale para outros modelos do canvas, como Seedance, LTX e Wan). **Não dá para ver** o texto ou a
  referência que ele injeta, então o efeito real só se conhece testando.

### Os 20 Camera motion
`lead_follow` Head-on Follow · `side_tracking` Side Tracking · `truck_left` / `truck_right` · `pedestal_up` / `pedestal_down` ·
`rapid_dolly_in` / `rapid_dolly_out` · `fpv_drone` · `oner` One Take · `orbit_rise` Ascending Orbit · `handheld` ·
`low_angle_orbit` · `pov` · `dolly_zoom` · `bullet_time` · `whip_pan` · `stop_motion` · `rack_focus` · `robotic_arm`
(não existe "parado" nem dolly lento: plano fixo ou empurrão suave continuam no texto).

### Os 10 Style
`3d_animation` (3D cartoon, texturas finas, luz de cinema): **o único que serve ao Pixar**. Os outros (Retro Symmetry,
Japanese/Cozy Anime, Hong Kong Night, Gothic Horror, Shaw Brothers, Zombie Train, Psychedelic Youth, Taiwanese Idol Drama,
Liminal Space) são looks fechados de gênero.

## 2. Como usar para ficar cinematográfico (regras nossas, a validar no teste)

1. **Um movimento por plano, só onde a câmera realmente se move.** A marca vai na frase do plano, no lugar da descrição de
   câmera. O texto **não pode contradizer** o preset: o preset diz o movimento, o texto diz lente, enquadramento e o ponto onde
   para ("Rack Focus" + "100 mm macro, from his fingertips to his face").
2. **Plano com fala: sem preset**, ou só um que termine antes da fala (regra §4.6: a câmera assenta antes da 1ª palavra). Handheld
   e Side Tracking contínuos atrapalham o lip-sync.
3. **Evitar no nosso formato**: `oner` (impede os cortes do take), `fpv_drone`, `bullet_time`, `stop_motion`, `pov`. São efeitos
   de vitrine que inventam espaço e quebram a continuidade das fichas.
4. **Movimentos-assinatura, poucos e em momentos-chave**: `dolly_zoom` (o personagem percebe o desastre), `rapid_dolly_in` (soco
   cômico), `rack_focus` (revelação), `low_angle_orbit` (herói), `robotic_arm` (produto em motion control).
5. **`whip_pan` como ponte entre takes** (fim de um, começo do outro), não como efeito de editor: é a "transição dentro da filmagem"
   que já usamos.
6. **Rima visual:** o mesmo preset no plano de abertura e no espelho dele (ex.: ia11 t01 e t10).
7. **Style `3d_animation` + fichas**: só adotar se o teste mostrar que os rostos das fichas continuam iguais. Risco: puxar para
   "3D anime" genérico.
8. **Palette criada da nossa imagem** (quadro aprovado do filme) e a **mesma em todos os takes**: segura a cor de um take para o
   outro. A cor principal tem de ser a neutra do cenário, nunca o verde neon (senão tudo fica esverdeado); o verde da fumaça entra
   como cor de destaque.

## 3. Mapa sugerido para o ia11 (a confirmar no teste A/B)

| Take/plano | Preset | Por quê |
|---|---|---|
| t01 P1 | `handheld` | vergonha secreta, câmera na mão |
| t01 P2 | `rack_focus` | dedos verdes → rosto (já é o texto) |
| t02 P1 | `lead_follow` | steadicam recuando à frente dele andando |
| t03 P2 | `dolly_zoom` | o PUFF: ele percebe que todos vão sentir |
| t04 P2 | `truck_right` | acompanha as rodinhas da cadeira fugindo |
| t04 P3 | `rack_focus` | Bia → Lucas (o foco muda antes da fala dele) |
| t09 P2 | `pedestal_up` | grua sobe com as folhas no lugar da fumaça |
| t10 P1 / P2 | `handheld` / `rack_focus` | rima com t01 |
| t11 P1 | `low_angle_orbit` | plano de herói, braço no alto |
| t11 P2 | `side_tracking` | segue até a mesa |
| t13 P1 | `side_tracking` | casal andando até o carro |
| t14 P1 | `robotic_arm` | packshot do desodorante |

Os planos com fala ficam sem preset. Style: `3d_animation` só se passar no teste. Palette: uma única, criada de um quadro aprovado.

## 4. Teste antes de adotar (rascunho 480p, 1 geração por vez)

Mesmo take, mesmo prompt, mesma trilha, em 480p:
- **A** = como está hoje;
- **B** = + Camera motion nos planos;
- **C** = B + Palette;
- **D** = C + Style.

Takes: **t03** (dolly_zoom) e **t01** (handheld + rack_focus). São 4 a 8 gerações. Fica o que melhorar sem perder o rosto das
fichas, a fala nem a continuidade.

## 5. Como aplicar no site (validado em 06/12, ia11 t01)

- **Camera motion:** `[[MOV:Nome]]` no texto do plano (`plano_seedance.py`, dicionário `MOV`) → `python seedance/movimentos_web.py <plano> <take>`
  seleciona cada marcador no editor, abre o seletor, escolhe o preset, dá Confirm e confere recarregando a página. O CLI
  não mostra o prompt, então a conferência é no site.
- **Palette:** botão Palette → Create palette → From image (envia uma imagem) → as cores são extraídas (até 11) → dá para
  editar o hex de cada uma (`Edit Colour N`, campo `Hex colour`) → Create → selecionar → Confirm. Fica salva na conta e é
  reaplicável em qualquer nó. A do ia11 é **"ia11 Frescor da Mata"**: extraída de `projetos/<nome>/seedance/imagens/PALETA_FONTE.jpg`
  (mosaico BANH/OPEN/REUN/APTO), principal #A69E97, azulejo #5A6A5F, fumaça neon #7FE34A. A extração pura saiu sem
  nenhum verde e com marrom-escuro como cor principal.
- Paleta e movimentos ficam no nó (sobrevivem a reload e a `preparar`? **não testado**: rodar `preparar` de novo reescreve
  o prompt pelo CLI e apaga os chips; reinserir com `movimentos_web.py`).
