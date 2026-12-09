# Prompt de um take no Seedance (prompt de animador)

O `plano_takes.py` do molde monta este texto sozinho a partir do roteiro. Aqui está a forma dele, para entender e para
escrever à mão no site, se quiser.

```
REFERENCE KEY: {EL:U_LUC} = Lucas (character sheet). {IMG:U_BANH} = the office restroom. {IMG:U_MANCHA} = the sweat
patch reference.
Soundtrack: {AUD} is the exact soundtrack of this scene in Brazilian Portuguese. From 1.0 to 4.8 s LUCAS (muttering to
himself) says: "Troquei de camisa duas vezes... e ainda tá fedendo." Lip-sync each line only on its speaker, from the
first word, said once; everyone else keeps the mouth closed. Vocal sounds (sniffs, coughs, breaths, laughs) happen only
where they are in {AUD}. Actions land on their sounds.
<REGRA DO LUGAR: posições fixas, quem está à direita de quem, o que está ligado ou aberto>
<BLOCO DE ESTADO, se houver: ex. suor e vapor só nas axilas, exatamente como em {IMG:U_MANCHA}>
A comedy scene in 3 shots with clean hard cuts:
[0.0-4.9s] Shot 1: medium close-up of LUCAS in the restroom mirror, the camera settled. He lifts one arm, stares at the
dark wet patch in his armpit and drops the arm again; he mutters his line to his reflection with a miserable face, eyes
rolling up to the ceiling.
[4.9-6.4s] Shot 2: close-up from the side: <ação com objeto, descrita como animador>.
[6.4-9.0s] Shot 3: <reação, com o cenário vivo ao fundo>.
After the last shot there is no new shot: it simply holds on the last framing with small natural movement until the end.
```

## O bloco de estilo do take (vai antes de tudo)
O do ia11 está no `ESTILO` do `plano_takes.py`. As partes que deram a qualidade:
- "REAL CHARACTER ANIMATION, not a moving picture: full-body cartoon acting with strong readable poses, anticipation
  before every big move, squash and stretch, overshoot and settle, follow-through…; 24 fps, never slow motion."
- "The camera … follows and frames the action, then settles before anyone speaks."
- "THE SET IS ALIVE: characters keep touching and using the props of the story…, the set reacts to the comedy…, in every
  shot something small keeps moving in the background."

## Regras
- 3 a 5 planos de 1,5 a 4 s por geração, cortes secos.
- Atuação descrita como animador ou diretor de atores: antecipação, pose, reação, olhar, gesto com objeto.
- Câmera parada quando alguém fala; movimento só nos planos sem fala.
- Só o positivo do que deve aparecer.
- Porta "já aberta" quando alguém entra; som de entrada coerente com a cena.
- Mudou imagem ou prompt? Id novo (u05 → u05b).
