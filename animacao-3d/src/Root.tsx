import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./exemplos/castelo/Bridge";
import { Scene5, SCENE5_FRAMES } from "./exemplos/gato/Cena";
import { VIDEOS } from "./videos/registro";

// Exemplos aprovados (vídeos em animacao-3d/exemplos/) e os vídeos dos seus projetos (src/videos/<nome>/, criados pelo kit/novo.py).
// Todos verticais 1080x1920, 30 quadros por segundo.
const V = { fps: 30, width: 1080, height: 1920 };
export const Root: React.FC = () => (
  <>
    <Composition id="exemplo-castelo" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} {...V} />
    <Composition id="exemplo-gato" component={Scene5} durationInFrames={SCENE5_FRAMES} {...V} />
    {VIDEOS.map((v) => (
      <Composition key={v.id} id={v.id} component={v.Cena} durationInFrames={v.frames} {...V} />
    ))}
  </>
);
