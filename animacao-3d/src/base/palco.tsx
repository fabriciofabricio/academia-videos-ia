// O "palco" de toda cena 3D: canvas three.js dentro do Remotion + a cadeia de pós dos exemplos aprovados
// (contorno de tinta -> bloom só no que brilha -> tone mapping -> correção de cor da luz da cena).
// A cena só precisa dizer como carregar os modelos e como montar o mundo; o mundo posiciona tudo para cada quadro.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "./ink";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "./grade";
import type { Light } from "./tipos";

/** O mundo de uma cena: um grupo three.js e a função que posiciona tudo (câmera inclusive) no quadro f. */
export type Mundo = { root: THREE.Object3D; update: (f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) => void };

type Props<K> = {
  nome: string;                         // só para as mensagens de espera do Remotion
  carregar: () => Promise<K>;           // modelos, imagens, texturas
  criar: (kit: K) => Mundo;             // monta o mundo uma vez
  luz?: (f: number) => Light;           // "day" | "golden" | "night" (correção de cor)
  tinta?: boolean;                      // contorno de desenho animado (padrão: sim)
  fov?: number;
  children?: React.ReactNode;           // camadas 2D por cima (CSS): flash, fade, textos
};

const bloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.55, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

/** Com frameloop "never" o 1º quadro do canvas saía vazio: avança algumas vezes antes de liberar o render. */
const Reavancar: React.FC<{ nome: string }> = ({ nome }) => {
  const { advance } = useThree();
  const [h] = useState(() => delayRender(`${nome}: reavançar`));
  useEffect(() => {
    let n = 0, raf = 0, feito = false, timer = 0;
    const fim = () => { if (!feito) { feito = true; clearTimeout(timer); continueRender(h); } };
    const tick = () => { advance(performance.now()); if (++n < 3) raf = requestAnimationFrame(tick); else fim(); };
    raf = requestAnimationFrame(tick);
    timer = window.setTimeout(() => { cancelAnimationFrame(raf); while (n < 3) { advance(performance.now()); n++; } fim(); }, 1500);
    return () => { cancelAnimationFrame(raf); fim(); };
  }, [advance, h]);
  return null;
};

function Dentro<K>({ kit, criar, luz, tinta, nome }: { kit: K; criar: (k: K) => Mundo; luz?: (f: number) => Light; tinta: boolean; nome: string }) {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const mundo = useMemo(() => criar(kit), [kit, criar]);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    bloom: bloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.golden, GRADE_STRENGTH.golden),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const pos = useMemo(() => (
    <EffectComposer multisampling={4}>
      {tinta ? <primitive object={fx.ink} dispose={null} /> : <></>}
      <primitive object={fx.bloom} dispose={null} />
      <primitive object={fx.tone} dispose={null} />
      <primitive object={fx.grade} dispose={null} />
    </EffectComposer>
  ), [fx, tinta]);
  mundo.update(f, camera as THREE.PerspectiveCamera, scene);
  noInkFallback(mundo.root);
  gradeFor(fx.grade, luz ? luz(f) : "day");
  return (
    <>
      <primitive object={mundo.root} dispose={null} />
      {pos}
      <Reavancar nome={nome} />
    </>
  );
}

const dpr = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;

export function Palco<K>({ nome, carregar, criar, luz, tinta = true, fov = 40, children }: Props<K>) {
  const [kit, setKit] = useState<K | null>(null);
  const [h] = useState(() => delayRender(`${nome}: carregar modelos`));
  useEffect(() => { carregar().then((k) => { setKit(k); continueRender(h); }); }, [carregar, h]);
  if (!kit) return null;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} {...(dpr() ? { dpr: dpr() } : {})}
        gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov, near: 0.2, far: 1500 }}>
        <Dentro kit={kit} criar={criar} luz={luz} tinta={tinta} nome={nome} />
      </ThreeCanvas>
      {children}
    </AbsoluteFill>
  );
}
