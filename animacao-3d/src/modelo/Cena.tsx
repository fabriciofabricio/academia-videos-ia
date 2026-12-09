// A cena do vídeo: o palco (canvas + pós) com o mundo deste projeto e as camadas 2D por cima.
// Convenção: todo vídeo exporta Cena e FRAMES (o ferramentas/registrar.py registra no Remotion).
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Palco } from "../../base/palco";
import { carregarKit, criarMundo, NOME } from "./world";
import { TOTAL, luzEm, escurecerEm } from "./story";

export const FRAMES = TOTAL;

export const Cena: React.FC = () => {
  const f = useCurrentFrame();
  const escuro = escurecerEm(f);
  return (
    <Palco nome={NOME} carregar={carregarKit} criar={criarMundo} luz={luzEm}>
      {escuro > 0 && <AbsoluteFill style={{ background: "#000", opacity: escuro }} />}
    </Palco>
  );
};
