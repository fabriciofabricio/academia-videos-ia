// EXEMPLO "gato" (era o short5 "Ninguém em casa"): uma única cena three.js (world.ts) posada por frame, com a cadeia de pós do template:
// tinta (ink) -> bloom (só emissivo) + tone mapping + grade golden. Sem desfoque de lente (menos risco).
// Overlays em CSS: máscara do olho mágico (planos 0-75), flash branco da explosão e fade final.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../../base/ink";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "../../base/grade";
import { World5, Kit5, loadKit5 } from "./world";
import { TOTAL, flashAt, fadeOutAt, shotAt } from "./story";

export const SCENE5_FRAMES = TOTAL;

const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.55, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass;
  const setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

const useKit = () => {
  const [kit, setKit] = useState<Kit5 | null>(null);
  const [handle] = useState(() => delayRender("short5 kit"));
  useEffect(() => { loadKit5().then((k) => { setKit(k); continueRender(handle); }); }, [handle]);
  return kit;
};

/** Mesmo conserto do template: com frameloop "never" o 1º quadro do canvas saía vazio; avança de novo algumas vezes. */
const ReAdvance: React.FC = () => {
  const { advance } = useThree();
  const [handle] = useState(() => delayRender("short5 re-advance"));
  useEffect(() => {
    let n = 0, raf = 0, done = false, timer = 0;
    const finish = () => { if (!done) { done = true; clearTimeout(timer); continueRender(handle); } };
    const tick = () => { advance(performance.now()); if (++n < 3) raf = requestAnimationFrame(tick); else finish(); };
    raf = requestAnimationFrame(tick);
    timer = window.setTimeout(() => { cancelAnimationFrame(raf); while (n < 3) { advance(performance.now()); n++; } finish(); }, 1500);
    return () => { cancelAnimationFrame(raf); finish(); };
  }, [advance, handle]);
  return null;
};

const Inner: React.FC<{ kit: Kit5 }> = ({ kit }) => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new World5(kit), [kit]);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.golden, GRADE_STRENGTH.golden),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const post = useMemo(() => (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ink} dispose={null} />
      <primitive object={fx.bloom} dispose={null} />
      <primitive object={fx.tone} dispose={null} />
      <primitive object={fx.grade} dispose={null} />
    </EffectComposer>
  ), [fx]);
  world.update(f, camera as THREE.PerspectiveCamera, scene);
  noInkFallback(world.root);
  gradeFor(fx.grade, f >= 1020 ? "day" : "golden");
  return (
    <>
      <primitive object={world.root} dispose={null} />
      {post}
      <ReAdvance />
    </>
  );
};

const dprOverride = () => (getInputProps() as { post?: { dpr?: number } }).post?.dpr;

export const Scene5: React.FC = () => {
  const f = useCurrentFrame();
  const kit = useKit();
  if (!kit) return null;
  const peephole = shotAt(f).a === 0; // plano 1: olho mágico visto de dentro
  const flash = flashAt(f), fade = fadeOutAt(f);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} {...(dprOverride() ? { dpr: dprOverride() } : {})} gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 40, near: 0.2, far: 1500 }}>
        <Inner kit={kit} />
      </ThreeCanvas>
      {peephole && (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 0, rgba(0,0,0,0) 486px, rgba(34,22,14,1) 506px, #070403 530px)" }} />
      )}
      {flash > 0 && <AbsoluteFill style={{ background: "#fff6e6", opacity: flash }} />}
      {fade > 0 && <AbsoluteFill style={{ background: "#000", opacity: fade }} />}
    </AbsoluteFill>
  );
};
