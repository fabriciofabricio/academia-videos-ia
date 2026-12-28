"""Exemplo (herói realista): os 3 primeiros takes de um vídeo do lote. Mostra ESTILO, elenco, lugares, planta (mapa) e planos no formato do motor_takes.py.
No seu projeto, ponha os dois arquivos em projetos/<nome>/ferramentas/ e troque tudo."""
from pathlib import Path
from motor_takes import P, T, gerar
ESTILO = ("Photorealistic live-action superhero feature with an entirely original cast and world, 35mm and 50mm anamorphic-style lenses, real skin, real fabric, real weight and momentum in every hit, "
  "practical dust, sparks and debris, storm-blue shadows against amber energy, fine film grain, true-to-life brisk 24 fps, vertical 9:16, faces in the upper third with headroom, locked screen direction.")
G = "matte GRAPHITE suit with thin COPPER seam lines"
EL = {"EL_CAIO_A": ("CAIO", "F_CAIO_ANTES", f"28, light-brown skin, shapeless overgrown dark hair on the forehead, patchy beard, slumped shoulders, one-piece {G}"),
 "EL_CAIO_D": ("CAIO", "F_CAIO_DEPOIS", f"28, short tapered sides with volume on top, clean defined short beard, upright posture, one-piece {G}"),
 "EL_CAIO7": ("SEVEN", "F_CAIO7", "28, same face as CAIO, short tapered sides with volume on top, clean defined short beard, upright, BONE-WHITE suit with thin COPPER seam lines"),
 "EL_LUM": ("LUMEEIRA", "F_LUMEEIRA", "25, deep-brown skin, long dark braids gathered high, WINE-RED combat suit with ivory side panels"),
 "EL_SINO": ("SINO", "F_SINO", "45, huge man, shaved head, salt-and-pepper beard, OLIVE sleeveless suit, big aged-BRONZE bell-shaped forearm gauntlets"),
 "EL_APAG": ("THE ERASER", "F_APAGADOR", "2.3 m tall, smooth blank white porcelain oval head with cobalt glowing cracks, long torn cloak of pale ash"),
 "EL_DANI": ("DANI", "F_DANI", "27, freckles, wavy auburn hair, MUSTARD jacket, white top, plain black microphone")}
IMG = {"IMG_VIA": ("VIADUTO", "the elevated viaduct at stormy dusk, overturned bus on the LEFT, sky broken into glass-like plates with cobalt light"),
 "IMG_DIA": ("VIADUTO_DIA", "the viaduct on a golden morning, crowd behind barriers at the back, plain city bus on the LEFT"),
 "IMG_BASE": ("BASE", "the brick warehouse locker room, steel lockers on the LEFT, long bench in the middle, tall windows on the RIGHT"),
 "IMG_BARB": ("BARBEARIA", "the small warm barbershop, one leather chair facing the camera, green tiles")}
LUGAR = {"VIA": "the same stormy dusk as {IMG:IMG_VIA}: cobalt light from the broken sky, amber glow only from CAIO's and SEVEN's energy, drifting dust.",
 "DIA": "the same golden morning as {IMG:IMG_DIA}: warm low sun, clear air. BACKGROUND LIFE: ordinary people of all ages behind the barriers at the back wave and lift their arms, staying in their area.",
 "BASE": "the same late afternoon as {IMG:IMG_BASE}: warm hanging lamps, soft window light from the RIGHT.",
 "BARB": "the same morning as {IMG:IMG_BARB}: soft window light, warm wood and green tiles."}
VIA = "the viaduct of {IMG:IMG_VIA} runs away from the camera; overturned bus on the LEFT, guardrail on the RIGHT, abandoned plain cars between. "
ARC = "When a blow lands on a forearm, its force bends along a thin AMBER arc of light and is thrown back as a pulse of air and dust. "
TAKES = [
 T("t01", "HOOK", "o duelo do mesmo rosto", "VIA", ["EL_CAIO_A", "EL_CAIO7"], ["IMG_VIA"], VIA + ARC + "CAIO always on the LEFT, SEVEN always on the RIGHT.", [
  P("Wide tracking shot, already mid-fight at the first frame", "beside them at chest height, 28mm, travelling with them", "CAIO on the LEFT and SEVEN on the RIGHT full body, the bus behind", "CAIO drives a fast right hook; SEVEN slips under it, turns on his heel and answers with an elbow; CAIO catches it on his forearm and an amber arc cracks across the frame", dur=2.2, som=[["golpe", 0.5], ["arco", 1.5]]),
  P("Low medium shot", "near the asphalt, 35mm, tilted up at both", "both men from the knees up, the broken sky above", "CAIO sweeps a low kick, SEVEN vaults over it with one hand on a car hood and lands facing him; both launch a straight punch at the same instant", dur=2.0, som=[["golpe", 0.4], ["passo_pesado", 1.3]]),
  P("Wide shot", "far back at standing height, 35mm", "CAIO on the LEFT and SEVEN on the RIGHT, their fists meeting in the centre, cars around them", "the fists collide; a ring of amber light and dust bursts outward and shoves the cars sideways on their tires", dur=1.8, som=[["onda", 0.1]]),
  P("Close-up of CAIO", "over SEVEN's bone-white shoulder at eye height, 85mm", "CAIO's face sharp, dust in his overgrown hair, SEVEN only as a soft shoulder on the RIGHT", "CAIO pants and his eyes widen as the dust clears", "t01_01", "CAIO"),
  P("Close-up of SEVEN", "over CAIO's graphite shoulder at eye height, 85mm", "SEVEN's face sharp, neat hair, CAIO only as a soft shoulder on the LEFT", "SEVEN brushes dust from his chest and lifts one eyebrow", "t01_02", "SEVEN")]),
 T("t02", "FERIDA", "quem e voce mesmo", "DIA", ["EL_CAIO_A", "EL_DANI", "EL_LUM", "EL_SINO"], ["IMG_DIA"], "the viaduct of {IMG:IMG_DIA}; the bus on the LEFT; LUMEEIRA and SINO stand together at the back RIGHT; CAIO by the bus on the LEFT.", [
  P("Low wide shot", "near the ground, 28mm, pointing up at the bus", "CAIO full body on the LEFT, both hands under the tilted bus bumper", "CAIO strains, amber arcs run down his arms, and he lowers the bus onto its wheels with a heavy bounce", dur=2.6, som=[["onibus", 1.6]]),
  P("Medium tracking shot of DANI", "in front of her, moving back, 35mm", "DANI from the waist up running toward the RIGHT, microphone in hand, crowd behind", "DANI runs with a huge smile, eyes on the two heroes ahead at the RIGHT", "t02_01", "DANI"),
  P("Medium close-up of CAIO", "beside the bus at eye height, 50mm", "CAIO sharp, the bus door behind him, DANI's mustard sleeve soft on the RIGHT", "CAIO raises one hand shyly as she passes", "t02_02", "CAIO"),
  P("Two-shot in profile", "side on at eye height, 50mm", "CAIO on the LEFT facing RIGHT, DANI on the RIGHT facing LEFT, her face clear, crowd behind", "DANI turns back for a second, gives a quick polite smile", "t02_03", "DANI", depois=1.4)]),
 T("t02p", "FERIDA", "Dani em foco (so a fala 1)", "DIA", ["EL_DANI", "EL_LUM", "EL_SINO"], ["IMG_DIA"], "the viaduct of {IMG:IMG_DIA}; DANI runs toward the camera in the middle of the road; crowd behind barriers at the back.", [
  P("ONE continuous medium shot of DANI", "in front of her at chest height, 35mm, gliding backward at her exact speed so the distance never changes, deep focus", "DANI from the waist up, her face in crisp sharp focus from first to last frame, microphone at chin height, crowd behind", "DANI jogs forward with a huge smile, eyes on the two heroes just past the RIGHT edge of the frame", "t02_01", "DANI", antes=0.3, depois=0.5)])]

if __name__ == "__main__":
    gerar(Path(__file__).resolve().parents[1], "o-mesmo-rosto", ESTILO, EL, IMG, LUGAR, TAKES, "A cinematic live-action original superhero")
