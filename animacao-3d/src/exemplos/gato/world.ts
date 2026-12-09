// short5: o mundo inteiro numa cena three.js. update(f, câmera) posiciona tudo para o quadro f (função pura do frame).
// Grupos: `ground` (a casa e o quintal) e `space` (o planetinha, a partir de T_SPACE). O gato é um "cartão" com a foto do usuário,
// sempre virado para a câmera, animado por código (faixas em story.ts). Textos da cena em RUSSO (bilhete, capacho, caixa de correio).
import * as THREE from "three";
import { staticFile } from "remotion";
import { carregarModelos } from "../../base/kenney";
import { ctex, rng, grass, planks, roof, rep } from "../../base/paint";
import { NOINK } from "../../base/ink";
import {
  FPS, V3, SPACE, sample, smooth, easeOut, clamp01, X, Z, Y, SX, SY, ROLL, HOT, HIDDEN, NO_WADDLE, WOBBLES, camAt, shakeAt,
  PEEP_HIT, HITS, T_TILE, T_NOTE, T_MAIL, T_FENCE, T_CART, T_TREE, T_JUMP, T_BLAST1, T_LAND, T_OPEN, T_STUCK, T_LINTEL, T_FRAME, T_BOOM,
  T_SPACE, T_CRACK, T_PLANET, MAILBOX, FENCE_X0, CART, TREE, FLOWER_X,
} from "./story";

// ---------------- assets ----------------
// modelos da Kenney: "kit/modelo" (baixe os kits em kenney.nl/assets e importe com ferramentas/importar_kenney.py)
const MODELS = ["nature-kit/tree_oak", "nature-kit/tree_fat", "nature-kit/tree_default", "nature-kit/plant_bushLarge",
  "nature-kit/plant_bushDetailed", "nature-kit/flower_redA", "nature-kit/flower_yellowA", "nature-kit/flower_purpleA",
  "fantasy-town-kit/cart", "fantasy-town-kit/wheel", "fantasy-town-kit/fence"];
export type Kit5 = { models: Record<string, THREE.Object3D>; cat: THREE.Texture };
let kitP: Promise<Kit5> | null = null;
export const loadKit5 = (): Promise<Kit5> => {
  if (!kitP) {
    const cat = new THREE.TextureLoader().loadAsync(staticFile("exemplos/gato/gato.png")).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; });
    kitP = Promise.all([carregarModelos(MODELS), cat]).then(([models, c]) => ({ models, cat: c }));
  }
  return kitP;
};

// ---------------- materiais e texturas ----------------
const gradMap = (() => { const t = new THREE.DataTexture(new Uint8Array([85, 165, 255]), 3, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (color: THREE.ColorRepresentation, map?: THREE.Texture | null) => new THREE.MeshToonMaterial({ color, map: map ?? null, gradientMap: gradMap });
const boxMesh = (w: number, h: number, d: number, m: THREE.Material | THREE.Material[]) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
const HAND = "'Segoe Print','Comic Sans MS',cursive";
const BLOCK = "'Arial Black','Segoe UI Black',Arial,sans-serif";
const fitFont = (g: CanvasRenderingContext2D, text: string, maxW: number, size: number, fam: string) => {
  let s = size; g.font = `bold ${s}px ${fam}`;
  while (g.measureText(text).width > maxW && s > 12) { s -= 2; g.font = `bold ${s}px ${fam}`; }
};
/** nuvem de poeira: vários círculos macios sobrepostos (forma irregular), borda que some */
const puffTex = (seed: number) => {
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d")!; const r = rng(seed);
  for (let i = 0; i < 9; i++) {
    const x = 64 + (r() - 0.5) * 52, y = 64 + (r() - 0.5) * 40, rad = 20 + r() * 26;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, "rgba(255,255,255,0.6)"); gr.addColorStop(0.6, "rgba(255,255,255,0.28)"); gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }
  g.globalCompositeOperation = "destination-in";
  const m = g.createRadialGradient(64, 64, 26, 64, 64, 63); m.addColorStop(0, "rgba(0,0,0,1)"); m.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = m; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const glowTex = (stops: [number, number][]) => {
  const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d")!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 63);
  for (const [p, a] of stops) gr.addColorStop(p, `rgba(255,255,255,${a})`);
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
// cores do planeta (continentes, mar, gelo nos polos)
const PC = { snow: new THREE.Color("#f4f6fa"), sand: new THREE.Color("#d9c27a"), g1: new THREE.Color("#5f9e45"), g2: new THREE.Color("#7bb455"),
  g3: new THREE.Color("#4f8a3c"), w1: new THREE.Color("#2f62b8"), w2: new THREE.Color("#4f8fdc") };
const planetColor = (n: THREE.Vector3): THREE.Color => {
  const f = Math.sin(3.1 * n.x + 1.3) + 0.8 * Math.sin(2.7 * n.y + 0.4) + 0.7 * Math.sin(3.9 * n.z + 2.1) + 0.5 * Math.sin(7 * n.x + 5 * n.z) + 0.3 * Math.sin(11 * n.y + 4 * n.x);
  if (Math.abs(n.y) > 0.86) return PC.snow;
  if (f > 0.45) return f > 1.5 && Math.abs(n.y) < 0.35 ? PC.sand : f > 1.0 ? PC.g2 : f > 0.7 ? PC.g1 : PC.g3;
  return f > 0.2 ? PC.w2 : PC.w1;
};

// ---------------- partes (peças que podem voar) ----------------
type Pose = { p: V3; r: V3; s: V3; vis: boolean };
type Kin = (t: number) => Partial<Pose>;
type Launch = { t: number; v: V3; w: V3 };
type Part = { obj: THREE.Object3D; p0: V3; r0: V3; gy: number; launches: Launch[]; kin?: Kin };
const G = 16;

const kinPose = (pt: Part, t: number): Pose => { const k = pt.kin ? pt.kin(t) : {}; return { p: k.p ?? pt.p0, r: k.r ?? pt.r0, s: k.s ?? [1, 1, 1], vis: k.vis ?? true }; };
type St = { p: V3; v: V3; r: V3; w: V3; rest: boolean };
const advance = (s: St, dt: number, gy: number) => {
  let rem = dt;
  for (let k = 0; k < 5 && rem > 1e-6; k++) {
    if (s.rest) {
      const e = Math.exp(-5 * rem);
      s.p[0] += (s.v[0] * (1 - e)) / 5; s.p[2] += (s.v[2] * (1 - e)) / 5; s.v[0] *= e; s.v[2] *= e; return;
    }
    const disc = s.v[1] * s.v[1] + 2 * G * (s.p[1] - gy);
    const tHit = (s.v[1] + Math.sqrt(Math.max(0, disc))) / G;
    const t1 = Math.min(tHit, rem);
    s.p[0] += s.v[0] * t1; s.p[2] += s.v[2] * t1; s.p[1] += s.v[1] * t1 - 0.5 * G * t1 * t1; s.v[1] -= G * t1;
    s.r[0] += s.w[0] * t1; s.r[1] += s.w[1] * t1; s.r[2] += s.w[2] * t1;
    rem -= t1;
    if (t1 < tHit) return; // ainda no ar
    s.p[1] = gy; s.v[1] = -s.v[1] * 0.38; s.v[0] *= 0.7; s.v[2] *= 0.7; s.w = [s.w[0] * 0.5, s.w[1] * 0.5, s.w[2] * 0.5];
    if (s.v[1] < 2.2) { s.v[1] = 0; s.rest = true; s.w = [0, 0, 0]; }
  }
};
const partPose = (pt: Part, t: number): Pose => {
  const now = kinPose(pt, t);
  let i0 = -1;
  for (let i = 0; i < pt.launches.length; i++) if (pt.launches[i].t <= t) i0 = i;
  if (i0 < 0) return now;
  const first = kinPose(pt, pt.launches[0].t);
  const s: St = { p: [...first.p], v: [...pt.launches[0].v], r: [...first.r], w: [...pt.launches[0].w], rest: false };
  let tc = pt.launches[0].t;
  for (let i = 1; i <= i0; i++) {
    const L = pt.launches[i];
    advance(s, L.t - tc, pt.gy); tc = L.t; s.v = [...L.v]; s.w = [...L.w]; s.rest = false;
  }
  advance(s, t - tc, pt.gy);
  return { p: s.p, r: s.r, s: first.s, vis: now.vis };
};

// ---------------- poeira (nuvens translúcidas no ponto de contato e nos pés) ----------------
type Burst = { t: number; p: V3; n: number; spread: number; up: number; s0: number; s1: number; life: number; col: string; a: number };
const B = (t: number, p: V3, n: number, spread: number, up: number, s0: number, s1: number, life: number, a = 0.5, col = "#e0c49a"): Burst => ({ t, p, n, spread, up, s0, s1, life, col, a });
const BURSTS: Burst[] = [
  ...HITS.flatMap((t, i) => [B(t, [0.3, 0.9, 1.3], 8 + i * 4, 1.4 + i * 0.4, 0.7, 0.35, 1.0 + i * 0.25, 0.9), B(t, [1.5, 0.12, 1.6], 6 + i * 2, 1.6, 0.4, 0.3, 0.9, 0.8, 0.45, "#d8b88c")]),
  B(HITS[2] + 0.03, [0, 2.35, 0.3], 9, 0.7, -0.8, 0.2, 0.75, 1.3, 0.5, "#cfae80"),           // pó caindo do batente
  B(14.5, [MAILBOX[0], 0.2, MAILBOX[2]], 10, 1.6, 0.8, 0.35, 1.2, 0.9),                        // caixa de correio
  B(T_FENCE + 0.45, [FENCE_X0 + 2, 0.15, MAILBOX[2] + 0.6], 16, 3.0, 0.5, 0.35, 1.2, 1.0),    // cerca
  B(T_CART, [CART[0] - 0.8, 0.4, CART[2]], 16, 2.4, 1.2, 0.45, 1.6, 1.1),                     // carroça
  B(T_TREE + 0.8, [TREE[0] + 3.4, 0.2, TREE[2]], 14, 3.0, 0.8, 0.5, 1.8, 1.1),               // árvore cai
  B(T_JUMP, [0, 0.15, 7.0], 12, 2.2, 0.8, 0.4, 1.5, 1.0),                                       // pulo
  B(T_BLAST1, [0, 1.5, -2.8], 60, 6, 2.5, 1.0, 4.0, 2.0, 0.5, "#d6bb92"),                       // casa explode
  B(T_LAND, [0, 0.15, 3.8], 12, 2.2, 0.7, 0.45, 1.5, 1.0),                                      // cai no gramado
  B(T_STUCK, [0, 1.0, 0.5], 7, 1.0, 0.3, 0.25, 0.8, 0.8, 0.35),                                 // entala
  B(T_LINTEL, [0, 2.6, 0.5], 10, 1.2, 1.0, 0.3, 1.1, 1.0, 0.35),                                      // verga estoura
  B(T_FRAME, [0, 1.2, 0.5], 14, 2.2, 0.8, 0.4, 1.4, 1.0, 0.35),                                       // batentes estouram
  B(T_BOOM, [0, 1, 0], 44, 26, 5, 3, 12, 2.0, 0.42, "#f2d6ae"),                                // o gato explode
];
type Particle = { b: Burst; v: V3; ph: number; k: number; rot: number; spin: number };

// ---------------- o mundo ----------------
export class World5 {
  root = new THREE.Group();
  private ground = new THREE.Group();
  private space = new THREE.Group();
  private parts: Part[] = [];
  private kit: Kit5;
  private skyTex: THREE.CanvasTexture;
  private fogGround = new THREE.Fog("#f0b08a", 45, 210);
  private spaceBg = new THREE.Color("#04050c");
  // gato
  private catRoot = new THREE.Group(); private catSq = new THREE.Group(); private catPivot = new THREE.Group();
  private catMat: THREE.MeshBasicMaterial; private catH = 3.0; private catAspect = 1;
  private shadow: THREE.Mesh; private shadowMat: THREE.MeshBasicMaterial;
  // casa
  private leaf!: THREE.Group;
  private note!: THREE.Mesh;
  // efeitos
  private dust: THREE.Sprite[] = []; private parti: Particle[] = [];
  private ring: THREE.Mesh; private fire: THREE.Sprite;
  // espaço
  private planet = new THREE.Group(); private smoothPlanet!: THREE.Mesh;
  private shards: { m: THREE.Mesh; c: V3; d0: V3; dir: V3; sp: number; w: V3 }[] = [];
  private shardMat = new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradMap });
  private magmaMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.0, 0.28, 0.05), side: THREE.DoubleSide });
  private halo!: THREE.Sprite; private core!: THREE.Sprite; private magmaCore!: THREE.Mesh;

  constructor(kit: Kit5) {
    this.kit = kit;
    const img = kit.cat.image as { width: number; height: number } | undefined;
    this.catAspect = img ? img.width / img.height : 1;
    // céu em degradê (fundo)
    this.skyTex = ctex("sky5", 4, 256, (g) => {
      const gr = g.createLinearGradient(0, 0, 0, 256);
      gr.addColorStop(0, "#5f5fa8"); gr.addColorStop(0.45, "#e58f86"); gr.addColorStop(0.7, "#f7b784"); gr.addColorStop(1, "#ffd9a3");
      g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
    });
    this.skyTex.wrapS = this.skyTex.wrapT = THREE.ClampToEdgeWrapping;
    // luzes: o sol vem da ESQUERDA e da frente (combina com a luz da foto do gato)
    this.root.add(new THREE.HemisphereLight("#ffe2c0", "#7a6a8a", 1.05));
    const sun = new THREE.DirectionalLight("#ffc690", 2.4); sun.position.set(-30, 26, 32); this.root.add(sun, sun.target);
    this.root.add(this.ground, this.space);

    const puffs = [puffTex(3), puffTex(8), puffTex(15)];
    this.buildGround();
    this.catMat = new THREE.MeshBasicMaterial({ map: kit.cat, transparent: true, alphaTest: 0.04, side: THREE.DoubleSide });
    this.buildCat();
    this.shadowMat = new THREE.MeshBasicMaterial({ color: "#2a1a1a", transparent: true, opacity: 0.35, depthWrite: false });
    this.shadow = new THREE.Mesh(new THREE.CircleGeometry(1, 28), this.shadowMat);
    this.shadow.rotation.x = -Math.PI / 2; this.shadow.layers.set(NOINK); this.ground.add(this.shadow);
    // poeira
    const r = rng(33);
    BURSTS.forEach((b) => {
      for (let i = 0; i < b.n; i++) {
        const ang = r() * Math.PI * 2, sp = b.spread * (0.3 + 0.7 * r());
        const col = new THREE.Color(b.col).multiplyScalar(0.9 + 0.2 * r());
        const mat = new THREE.SpriteMaterial({ map: puffs[i % 3], color: col, transparent: true, depthWrite: false, opacity: 0, fog: false });
        const s = new THREE.Sprite(mat); s.visible = false; s.layers.set(NOINK); this.ground.add(s); this.dust.push(s);
        this.parti.push({ b, v: [Math.cos(ang) * sp, b.up * (0.4 + 0.8 * r()), Math.sin(ang) * sp * 0.8], ph: r(), k: 2 + r() * 2, rot: r() * 6.28, spin: (r() - 0.5) * 1.2 });
      }
    });
    const glow = glowTex([[0, 1], [0.35, 0.8], [1, 0]]);
    this.ring = new THREE.Mesh(new THREE.RingGeometry(0.92, 1, 64), new THREE.MeshBasicMaterial({ color: "#fff4e0", transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    this.ring.rotation.x = -Math.PI / 2; this.ring.layers.set(NOINK); this.ground.add(this.ring);
    this.fire = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: new THREE.Color(3.2, 1.6, 0.45), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false }));
    this.fire.layers.set(NOINK); this.ground.add(this.fire);
    this.buildSpace(glow);
    this.assignLaunches();
  }

  // ----- helpers de construção -----
  private prop(name: string, size: number): THREE.Group {
    const g = this.kit.models[name].clone(true);
    const box = new THREE.Box3().setFromObject(g);
    const sz = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
    const k = size / Math.max(sz.x, sz.y, sz.z);
    g.position.set(-c.x, -box.min.y, -c.z);
    const inner = new THREE.Group(); inner.add(g); inner.scale.setScalar(k);
    const holder = new THREE.Group(); holder.add(inner); return holder;
  }
  /** roda com a origem no CENTRO (para girar rolando) e o eixo ao longo de z */
  private wheel(d: number): THREE.Group {
    const w = this.prop("wheel", d); w.rotation.y = Math.PI / 2; w.position.y = -d / 2;
    const h = new THREE.Group(); h.add(w); return h;
  }
  private addPart(obj: THREE.Object3D, p: V3, r: V3 = [0, 0, 0], gy = 0.3, kin?: Kin, parent: THREE.Object3D = this.ground): Part {
    obj.position.set(...p); obj.rotation.set(...r); parent.add(obj);
    const pt: Part = { obj, p0: p, r0: r, gy, launches: [], kin };
    this.parts.push(pt); return pt;
  }
  private hop = (t: number, times: number[], h: number) =>
    times.reduce((a, x) => { const d = t - x; return d > 0 && d < 0.7 ? a + h * Math.exp(-d * 5) * Math.abs(Math.sin(d * 16)) : a; }, 0);

  private buildGround() {
    const gm = toon("#ffffff", rep(grass(), 4, 4));
    // chão em ladrilhos (para a explosão arrancar o mundo)
    for (let ix = -4; ix <= 4; ix++) for (let iz = -4; iz <= 4; iz++) this.addPart(boxMesh(15, 1, 15, gm), [ix * 15, -0.5, iz * 15], [0, 0, 0], -400);
    // colinas ao fundo
    const hm = [toon("#6f8f4a"), toon("#5e7c45"), toon("#7a9a52")];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + 0.2, rd = 95 + (i % 3) * 8;
      const h = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), hm[i % 3]); h.scale.set(34, 16 + (i % 4) * 4, 34);
      this.addPart(h, [Math.cos(a) * rd, -2, Math.sin(a) * rd - 10], [0, 0, 0], -400);
    }
    // caminho de terra até a porta + capacho "ДОБРО ПОЖАЛОВАТЬ" (bem-vindo)
    this.addPart(boxMesh(2.6, 0.05, 11, toon("#b58f62")), [0, 0.03, 5.5], [0, 0, 0], 0.03);
    const matTex = ctex("mat5", 512, 288, (g) => {
      g.fillStyle = "#7a3b2a"; g.fillRect(0, 0, 512, 288); g.strokeStyle = "#e8c48a"; g.lineWidth = 10; g.strokeRect(18, 18, 476, 252);
      g.fillStyle = "#f3dcae"; g.textAlign = "center"; g.textBaseline = "middle";
      fitFont(g, "ДОБРО", 400, 96, BLOCK); g.fillText("ДОБРО", 256, 104);
      fitFont(g, "ПОЖАЛОВАТЬ", 440, 72, BLOCK); g.fillText("ПОЖАЛОВАТЬ", 256, 196);
    });
    const matSide = toon("#6a3224");
    this.addPart(boxMesh(1.6, 0.04, 0.9, [matSide, matSide, toon("#ffffff", matTex), matSide, matSide, matSide]), [0, 0.08, 0.8], [0, 0, 0], 0.05);
    this.buildHouse();
    // árvores e arbustos de fundo (longe dos caminhos da câmera)
    const trees: [string, number, V3][] = [["tree_oak", 7, [-9, 0, -6]], ["tree_fat", 6.5, [10, 0, -8]], ["tree_default", 8, [-15, 0, 8]], ["tree_oak", 7.5, [21, 0, -2]],
      ["tree_fat", 8, [-20, 0, -14]], ["tree_default", 8, [24, 0, -16]], ["tree_oak", 6.5, [-13, 0, 14]], ["tree_fat", 6, [27, 0, 10]]];
    trees.forEach(([n, s, p]) => this.addPart(this.prop(n, s), p, [0, 0, 0], 0.2));
    const bushes: [string, number, V3][] = [["plant_bushLarge", 1.8, [-5.0, 0, 0.9]], ["plant_bushDetailed", 1.6, [6.6, 0, 0.6]], ["plant_bushLarge", 2.0, [-5.8, 0, -3]],
      ["plant_bushDetailed", 1.9, [5.9, 0, -4]], ["plant_bushLarge", 1.5, [-3.4, 0, 1.0]], ["plant_bushDetailed", 1.4, [13.5, 0, -1.2]]];
    bushes.forEach(([n, s, p]) => this.addPart(this.prop(n, s), p, [0, 0, 0], 0.2));
    // árvore que tomba para a direita (o gato se esfrega nela)
    this.addPart(this.prop("tree_oak", 5.5), TREE, [0, 0, 0], 0.2, (t) => {
      const u = clamp01((t - T_TREE) / 0.8);
      const fall = u < 1 ? u ** 2 : 1 + 0.04 * Math.exp(-(t - T_TREE - 0.8) * 8) * Math.sin((t - T_TREE - 0.8) * 30);
      return { r: [0, 0, -1.45 * fall] };
    });
    // flores: achatam quando a bola passa por cima
    const fl = ["flower_redA", "flower_yellowA", "flower_purpleA"];
    FLOWER_X.forEach((x, i) => {
      let tf = 99;
      for (let t = 17.0; t < 20; t += 0.01) if (sample(X, t) >= x - 1.2) { tf = t; break; }
      this.addPart(this.prop(fl[i % 3], 0.9), [x, 0, CART[2] + (i % 2) * 0.35 - 0.15], [0, 0, 0], 0.1, (t) => ({ s: [1, 1 - 0.88 * smooth((t - tf) / 0.12), 1] }));
    });
    // carroça (comprida ao longo de z) + duas rodas que se soltam
    this.addPart(this.prop("cart", 3.6), CART, [0, 0, 0], 0.2).launches.push({ t: T_CART, v: [5, 6.5, -1], w: [1.2, 2.0, 3.0] });
    this.addPart(this.wheel(1.4), [CART[0] - 0.2, 0.7, CART[2] + 0.6], [0, 0, 0], 0.7, (t) => ({ vis: t >= T_CART })).launches.push({ t: T_CART, v: [2.5, 7, 1.5], w: [2.5, 1, 4] });
    this.addPart(this.wheel(1.4), [CART[0], 0.7, CART[2] + 0.5], [0, 0, 0], 0.7, (t) => { // a roda que sai rolando sozinha
      const tt = t - (T_CART + 0.05);
      if (tt < 0) return { vis: false };
      const x = Math.min(CART[0] + 5.2 * tt, CART[0] + 30);
      return { vis: true, p: [x, 0.7 + (tt < 0.5 ? 2.4 * Math.sin((tt / 0.5) * Math.PI) : 0), CART[2] + 0.5], r: [0, 0, -(x - CART[0]) / 0.7] };
    });
    // caixa de correio "ПОЧТА" (amassa quando o gato senta; a bandeirinha voa)
    const mailTex = ctex("mail5", 256, 114, (g) => {
      g.fillStyle = "#c8452f"; g.fillRect(0, 0, 256, 114); g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle";
      fitFont(g, "ПОЧТА", 210, 64, BLOCK); g.fillText("ПОЧТА", 128, 60);
    });
    const red = toon("#c8452f"), side = toon("#ffffff", mailTex);
    const mb = new THREE.Group();
    const post = boxMesh(0.16, 1.0, 0.16, toon("#7a5a3a")); post.position.y = 0.5;
    const body = boxMesh(0.55, 0.38, 0.85, [side, side, red, red, red, red]); body.position.y = 1.15;
    mb.add(post, body);
    this.addPart(mb, MAILBOX, [0, 0, 0], 0.3, (t) => { const c = 1 - 0.86 * smooth((t - T_MAIL) / 0.1); return { s: [1 + (1 - c) * 0.5, c, 1 + (1 - c) * 0.3] }; });
    this.addPart(boxMesh(0.06, 0.3, 0.18, toon("#f2c230")), [MAILBOX[0] + 0.31, 1.3, MAILBOX[2] - 0.1], [0, 0, 0], 0.1)
      .launches.push({ t: T_MAIL + 0.08, v: [1.5, 5.5, 1.2], w: [8, 2, 6] });
    // cerca (cai em dominó na direção da câmera)
    for (let i = 0; i < 5; i++) {
      const f = this.prop("fence", 1.0); f.rotation.y = Math.PI / 2; const fh = new THREE.Group(); fh.add(f);
      const t0 = T_FENCE + 0.14 * i;
      this.addPart(fh, [FENCE_X0 + 0.5 + i, 0, MAILBOX[2]], [0, 0, 0], 0.2, (t) => ({ r: [(Math.PI / 2) * 0.96 * clamp01((t - t0) / 0.35) ** 2, 0, 0] }));
    }
    // vaso à ESQUERDA da porta (pula nas batidas)
    const vase = new THREE.Group();
    const vs = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.2, 0.55, 14), toon("#c0643a")); vs.position.y = 0.28;
    const vb = this.prop("plant_bushLarge", 0.8); vb.position.y = 0.5; vase.add(vs, vb);
    this.addPart(vase, [-1.6, 0, 0.7], [0, 0, 0], 0.3, (t) => ({ p: [-1.6, this.hop(t, [PEEP_HIT, ...HITS], 0.35), 0.7] }));
    // bilhete em russo: "Saímos de férias! Voltamos em 15 dias :)"
    const nc = ctex("note5ru", 512, 640, (g) => {
      g.fillStyle = "#f6edd0"; g.fillRect(0, 0, 512, 640); g.strokeStyle = "#cdb98a"; g.lineWidth = 8; g.strokeRect(6, 6, 500, 628);
      g.fillStyle = "#2b2b3a"; g.textAlign = "center"; g.textBaseline = "middle";
      fitFont(g, "УЕХАЛИ", 440, 86, HAND); g.fillText("УЕХАЛИ", 256, 120);
      fitFont(g, "В ОТПУСК!", 450, 76, HAND); g.fillText("В ОТПУСК!", 256, 225);
      fitFont(g, "ВЕРНЁМСЯ ЧЕРЕЗ", 460, 60, HAND); g.fillText("ВЕРНЁМСЯ ЧЕРЕЗ", 256, 350);
      fitFont(g, "15 ДНЕЙ :)", 450, 74, HAND); g.fillText("15 ДНЕЙ :)", 256, 450);
      g.fillStyle = "#c8452f"; g.beginPath(); g.arc(256, 565, 14, 0, 7); g.fill();
    });
    this.note = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.125), new THREE.MeshBasicMaterial({ map: nc, side: THREE.DoubleSide }));
    this.root.add(this.note);
  }

  private buildHouse() {
    const wallM = toon("#ecd2a8", rep(planks(), 1, 1)), roofM = toon("#ffffff", rep(roof("#b5543b"), 1.5, 1));
    const woodM = toon("#a8683f", rep(planks(), 1, 1)), frameM = toon("#f3e4c6"), brickM = toon("#9b5a46");
    const house: Part[] = [];
    const cell = (c: V3, w: number, h: number, d: number, m: THREE.Material = wallM) => { const p = this.addPart(boxMesh(w, h, d, m), c, [0, 0, 0], 0.35); house.push(p); return p; };
    // parede da frente (esquerda e direita do batente)
    const colsL = [-4.5, -3.283, -2.067, -0.85];
    for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) {
      const w = colsL[i + 1] - colsL[i];
      const xl = (colsL[i] + colsL[i + 1]) / 2, y = 0.75 + j * 1.5;
      const pl = cell([xl, y, 0], w, 1.5, 0.3);
      cell([-xl, y, 0], w, 1.5, 0.3);
      if (i === 1 && j === 1) { // janela escura (não tem ninguém em casa)
        const win = new THREE.Group();
        const fr = boxMesh(0.95, 0.95, 0.07, frameM), gl = boxMesh(0.75, 0.75, 0.08, toon("#1a2233"));
        const shL = boxMesh(0.38, 0.95, 0.06, toon("#4f7a6b")), shR = boxMesh(0.38, 0.95, 0.06, toon("#4f7a6b"));
        shL.position.x = -0.68; shR.position.x = 0.68; win.add(fr, gl, shL, shR); win.position.set(0, 0, 0.17); pl.obj.add(win);
      }
    }
    // paredes laterais e de trás, piso
    for (const sx of [-4.5, 4.5]) for (let k = 0; k < 4; k++) for (let j = 0; j < 2; j++) cell([sx, 0.75 + j * 1.5, -0.75 - k * 1.5], 0.3, 1.5, 1.5);
    for (let k = 0; k < 6; k++) for (let j = 0; j < 2; j++) cell([-3.75 + k * 1.5, 0.75 + j * 1.5, -6], 1.5, 1.5, 0.3);
    this.addPart(boxMesh(9.4, 0.15, 6.4, toon("#8d6a4a")), [0, 0.075, -3], [0, 0, 0], 0.1);
    // telhado de 2 águas (cumeeira paralela à fachada), cumeeira, oitões, chaminé
    const th = Math.atan2(2.35, 3.5), L = Math.hypot(2.35, 3.5);
    for (const sd of [1, -1]) for (let k = 0; k < 6; k++) house.push(this.addPart(boxMesh(1.6, 0.2, L, roofM), [-4 + k * 1.6, 4.03, sd === 1 ? -1.25 : -4.75], [sd * th, 0, 0], 0.3));
    house.push(this.addPart(boxMesh(9.8, 0.22, 0.5, toon("#8c4332")), [0, 5.27, -3], [0, 0, 0], 0.3));
    const shape = new THREE.Shape(); shape.moveTo(-3, 3); shape.lineTo(3, 3); shape.lineTo(0, 5.2); shape.closePath();
    for (const sx of [-4.35, 4.65]) {
      const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.3, bevelEnabled: false }); geo.rotateY(-Math.PI / 2); geo.translate(sx, 0, -3);
      geo.computeBoundingBox(); const c = geo.boundingBox!.getCenter(new THREE.Vector3()); geo.translate(-c.x, -c.y, -c.z);
      house.push(this.addPart(new THREE.Mesh(geo, wallM), [c.x, c.y, c.z], [0, 0, 0], 0.5));
    }
    house.push(this.addPart(boxMesh(0.7, 1.6, 0.7, brickM), [2.4, 4.4, -2.0], [0, 0, 0], 0.4));
    // telha solta acima de onde o gato bate (cai depois da 2ª batida)
    this.addPart(boxMesh(0.9, 0.12, 0.6, roofM), [1.3, 3.1, 0.45], [th, 0, 0], 0.1).launches.push({ t: T_TILE, v: [0.6, 1.4, 2.6], w: [2.4, 0.5, 1.6] });
    // explosão da casa (24 s): cada peça voa para longe do centro (pouco na direção da câmera)
    const r = rng(11);
    for (const p of house) {
      const dx = p.p0[0], dy = p.p0[1] - 2.0, dz = p.p0[2] + 2.5, d = Math.hypot(dx, dy, dz) || 1;
      const sp = 7 + r() * 10;
      const vz = Math.min(4, (dz / d) * sp * 0.8);
      p.launches.push({ t: T_BLAST1, v: [(dx / d) * sp * 1.1, 11 + r() * 13, vz], w: [(r() - 0.5) * 14, (r() - 0.5) * 14, (r() - 0.5) * 14] });
    }
    // o batente e a porta sobrevivem (a verga estoura em 30,45 s, os batentes e a folha em 31,7 s)
    const door = (parent: THREE.Object3D, rel: V3, mk: (o: THREE.Object3D, p: V3, which: string) => void) => {
      mk(boxMesh(0.3, 2.2, 0.3, frameM), [-0.7 + rel[0], 1.1 + rel[1], rel[2]], "jamb");
      mk(boxMesh(0.3, 2.2, 0.3, frameM), [0.7 + rel[0], 1.1 + rel[1], rel[2]], "jamb");
      mk(boxMesh(1.7, 0.8, 0.3, frameM), [rel[0], 2.6 + rel[1], rel[2]], "lintel");
      const leaf = new THREE.Group();
      const slab = boxMesh(1.1, 2.2, 0.1, woodM); slab.position.set(0.55, 1.1, 0);
      const knob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), toon("#e2b13c")); knob.position.set(0.95, 1.05, 0.09); leaf.add(slab, knob);
      leaf.position.set(-0.55 + rel[0], rel[1], rel[2]); parent.add(leaf);
      return leaf;
    };
    this.leaf = door(this.ground, [0, 0, 0], (o, p, which) => {
      const pt = this.addPart(o, p, [0, 0, 0], 1.1);
      if (which === "lintel") pt.launches.push({ t: T_LINTEL, v: [0.6, 9, 5], w: [5, 1, 2] });
      else pt.launches.push({ t: T_FRAME, v: [Math.sign(p[0]) * 9, 8 + r() * 4, 3], w: [(r() - 0.5) * 8, (r() - 0.5) * 8, (r() - 0.5) * 8] });
    });
    const leafPart: Part = { obj: this.leaf, p0: [-0.55, 0, 0], r0: [0, 0, 0], gy: 0.1, launches: [{ t: T_FRAME, v: [-6, 7, 4], w: [3, 4, 2] }], kin: (t) => ({ r: [0, this.doorAngle(t), 0] }) };
    this.parts.push(leafPart);
  }

  /** ângulo da folha da porta: enverga a cada batida e abre para dentro aos 26,6 s */
  private doorAngle(t: number): number {
    const bend = t < T_BLAST1 ? HITS.reduce((a, h, i) => { const d = t - h; if (d < 0) return a; return a + [0.03, 0.045, 0.06][i] + (d < 0.6 ? 0.05 * (i + 1) * Math.exp(-d * 7) * Math.sin(d * 28) : 0); }, 0) : 0;
    const open = smooth((t - T_OPEN) / 0.8) * 1.4 + (t > T_OPEN ? 0.03 * Math.exp(-(t - T_OPEN) * 4) * Math.sin((t - T_OPEN) * 22) : 0);
    return bend + open;
  }

  private buildCat() {
    const H = this.catH, W = H * this.catAspect;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(W, H), this.catMat); mesh.layers.set(NOINK);
    this.catPivot.position.y = H / 2; this.catPivot.add(mesh);
    this.catSq.add(this.catPivot); this.catRoot.add(this.catSq); this.ground.add(this.catRoot);
  }

  private buildSpace(glow: THREE.Texture) {
    // estrelas
    const n = 700, pos = new Float32Array(n * 3), r = rng(21);
    for (let i = 0; i < n; i++) {
      const a = r() * Math.PI * 2, b = Math.acos(2 * r() - 1), rd = 800;
      pos[i * 3] = SPACE[0] + rd * Math.sin(b) * Math.cos(a); pos[i * 3 + 1] = SPACE[1] + rd * Math.cos(b); pos[i * 3 + 2] = SPACE[2] + rd * Math.sin(b) * Math.sin(a);
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    const stars = new THREE.Points(geo, new THREE.PointsMaterial({ color: "#ffffff", size: 3, sizeAttenuation: false, fog: false }));
    stars.layers.set(NOINK); this.space.add(stars);
    // planeta inteiro (liso, com continentes)
    const sg = new THREE.IcosahedronGeometry(40, 5), spa = sg.getAttribute("position"), cols = new Float32Array(spa.count * 3), nv = new THREE.Vector3();
    for (let i = 0; i < spa.count; i++) { const c = planetColor(nv.fromBufferAttribute(spa, i).normalize()); cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b; }
    sg.setAttribute("color", new THREE.BufferAttribute(cols, 3));
    this.smoothPlanet = new THREE.Mesh(sg, new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradMap }));
    this.planet.add(this.smoothPlanet);
    // cacos (uma pirâmide por face): por fora a superfície, por dentro lava brilhando
    const ico = new THREE.IcosahedronGeometry(40, 2), pa = ico.getAttribute("position");
    const dirt = new THREE.Color("#8a5a3a");
    for (let f = 0; f < pa.count / 3; f++) {
      const v = [0, 1, 2].map((i) => new THREE.Vector3().fromBufferAttribute(pa, f * 3 + i));
      const c = v[0].clone().add(v[1]).add(v[2]).multiplyScalar(1 / 3);
      const top = planetColor(c.clone().normalize());
      const O = c.clone().multiplyScalar(0.8); // casca rasa (8 m), não uma pirâmide até o centro
      const verts = [v[0], v[1], v[2], v[0], v[1], O, v[1], v[2], O, v[2], v[0], O];
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(verts.flatMap((p) => [p.x - c.x, p.y - c.y, p.z - c.z]), 3));
      g.setAttribute("color", new THREE.Float32BufferAttribute(verts.flatMap((_, i) => (i < 3 ? [top.r, top.g, top.b] : [dirt.r, dirt.g, dirt.b])), 3));
      g.computeVertexNormals(); g.addGroup(0, 3, 0); g.addGroup(3, 9, 1);
      const m = new THREE.Mesh(g, [this.shardMat, this.magmaMat]); m.position.copy(c); m.visible = false; this.planet.add(m);
      const d0 = c.clone().normalize();
      this.shards.push({ m, c: [c.x, c.y, c.z], d0: [d0.x, d0.y, d0.z], dir: [d0.x + (r() - 0.5) * 0.5, d0.y + (r() - 0.5) * 0.5, d0.z + (r() - 0.5) * 0.5], sp: 8 + r() * 24, w: [(r() - 0.5) * 6, (r() - 0.5) * 6, (r() - 0.5) * 6] });
    }
    this.magmaCore = new THREE.Mesh(new THREE.SphereGeometry(33.5, 28, 18), this.magmaMat); this.magmaCore.visible = false; this.planet.add(this.magmaCore);
    this.planet.position.set(...SPACE); this.space.add(this.planet);
    // atmosfera (brilho azul em volta) e o núcleo que estoura
    this.halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex([[0, 1], [0.62, 0.9], [0.68, 0.55], [1, 0]]), color: "#6fa8ff", blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false, opacity: 0.55 }));
    this.halo.scale.set(120, 120, 1); this.halo.position.set(...SPACE); this.halo.layers.set(NOINK); this.space.add(this.halo);
    this.core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: new THREE.Color(3.0, 1.4, 0.4), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false }));
    this.core.position.set(...SPACE); this.core.layers.set(NOINK); this.space.add(this.core);
  }

  // ----- explosão do mundo (32 s): tudo é arremessado para longe do gato -----
  private assignLaunches() {
    const r = rng(77);
    for (const p of this.parts) {
      const x = p.p0[0], z = p.p0[2];
      const d = Math.hypot(x, z) || 1;
      const tile = p.gy < -100;
      const sp = tile ? 14 + r() * 14 : 22 + r() * 24;
      const spin = tile ? 1.2 : 9;
      p.launches.push({ t: T_BOOM, v: [(x / d) * sp + (r() - 0.5) * 8, (tile ? 14 : 16) + r() * 22, (z / d) * sp * 0.7 - 4 + (r() - 0.5) * 8], w: [(r() - 0.5) * spin, (r() - 0.5) * spin, (r() - 0.5) * spin] });
    }
    this.parts.forEach((p) => p.launches.sort((a, b) => a.t - b.t));
  }

  // ---------------- o quadro ----------------
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene): THREE.Vector3 {
    const t = f / FPS;
    const inSpace = t >= T_SPACE;
    this.ground.visible = !inSpace; this.space.visible = inSpace;
    scene.background = inSpace ? this.spaceBg : this.skyTex;
    scene.fog = inSpace ? null : this.fogGround;

    // câmera (+ tremor)
    const c = camAt(f), sh = shakeAt(f);
    cam.position.set(c.pos[0] + sh[0], c.pos[1] + sh[1], c.pos[2] + sh[2]);
    cam.up.set(0, 1, 0); cam.lookAt(c.look[0] + sh[0] * 0.6, c.look[1] + sh[1] * 0.6, c.look[2]);
    if (c.roll || sh[0]) cam.rotateZ(c.roll + sh[0] * 0.02);
    cam.fov = c.fov; cam.updateProjectionMatrix();

    if (!inSpace) this.poseGround(t, cam);
    else this.poseSpace(t);
    return new THREE.Vector3(...c.look);
  }

  private poseGround(t: number, cam: THREE.PerspectiveCamera) {
    for (const p of this.parts) {
      const o = partPose(p, t);
      p.obj.visible = o.vis;
      p.obj.position.set(...o.p); p.obj.rotation.set(...o.r); p.obj.scale.set(...o.s);
    }
    this.poseCat(t, cam);
    // bilhete: alguém (ou o vento) o empurra por baixo da porta, em 3 empurrões, até o capacho
    const sl = smooth((t - T_NOTE) / 0.45) * 0.34 + smooth((t - T_NOTE - 0.7) / 0.45) * 0.38 + smooth((t - T_NOTE - 1.4) / 0.5) * 0.28;
    this.note.visible = t >= T_NOTE && t < T_BLAST1;
    this.note.position.set(0.22 * sl, 0.115, -0.6 + 1.55 * sl);
    this.note.rotation.set(-Math.PI / 2, 0, 0.12 * sl + 0.015 * Math.sin((t - T_NOTE) * 9) * (1 - sl));
    // poeira
    this.parti.forEach((q, i) => {
      const s = this.dust[i], dt = t - q.b.t;
      if (dt < 0 || dt > q.b.life) { s.visible = false; return; }
      const u = dt / q.b.life, e = (1 - Math.exp(-q.k * dt)) / q.k;
      s.visible = true;
      s.position.set(q.b.p[0] + q.v[0] * e, Math.max(0.1, q.b.p[1] + q.v[1] * e + 0.25 * dt), q.b.p[2] + q.v[2] * e);
      const sz = (q.b.s0 + (q.b.s1 - q.b.s0) * (1 - (1 - u) ** 2)) * (0.75 + 0.5 * q.ph);
      s.scale.set(sz, sz, 1);
      const m = s.material as THREE.SpriteMaterial;
      m.opacity = q.b.a * (1 - u) ** 1.5 * Math.min(1, dt / 0.08); m.rotation = q.rot + q.spin * dt;
    });
    // onda de choque e bola de fogo do gato
    const bu = (t - T_BOOM) / 2.0;
    this.ring.visible = bu >= 0 && bu < 1;
    if (this.ring.visible) { const s = 1 + 130 * easeOut(bu); this.ring.position.set(0, 0.15, 0); this.ring.scale.set(s, s, 1); (this.ring.material as THREE.MeshBasicMaterial).opacity = 0.85 * (1 - bu); }
    const fd = t - T_BOOM;
    this.fire.visible = fd >= 0 && fd < 1.6;
    if (this.fire.visible) { const s = 3 + 15 * easeOut(fd / 0.9); this.fire.position.set(0, 2.0, 0.3); this.fire.scale.set(s, s, 1); (this.fire.material as THREE.SpriteMaterial).opacity = 1 - smooth(fd / 1.6); }
  }

  private poseCat(t: number, cam: THREE.PerspectiveCamera) {
    const hidden = HIDDEN.some(([a, b]) => t >= a && t < b);
    this.catRoot.visible = !hidden; this.shadow.visible = !hidden;
    if (hidden) return;
    let x = sample(X, t), y = sample(Y, t), rz = 0;
    const z = sample(Z, t);
    const sx = sample(SX, t);
    let sy = sample(SY, t);
    // andar gingando (só quando anda devagar, nunca rolando nem no ar)
    const dx = sample(X, t + 0.03) - sample(X, t - 0.03), dz = sample(Z, t + 0.03) - sample(Z, t - 0.03);
    const speed = Math.hypot(dx, dz) / 0.06;
    if (speed > 0.6 && speed < 9 && !NO_WADDLE.some(([a, b]) => t >= a && t < b)) {
      const w = Math.sin(t * 2 * Math.PI * 2.3), k = Math.min(1, speed / 2);
      y += 0.1 * Math.abs(w) * k; rz += 0.05 * w * k; sy *= 1 - 0.03 * Math.abs(w) * k;
    }
    sy *= 1 + 0.012 * Math.sin(t * 2 * Math.PI * 0.8); // respiração
    for (const w of WOBBLES) if (t >= w.a && t < w.b) {
      const u = (t - w.a) / (w.b - w.a), amp = w.env === "grow" ? u : w.env === "decay" ? 1 - u : Math.sin(Math.PI * u);
      rz += w.rz * amp * Math.sin(t * 2 * Math.PI * w.hz); x += w.x * amp * Math.sin(t * 2 * Math.PI * w.hz * 0.9 + 1);
    }
    // o gato olha para a câmera (só gira em Y)
    this.catRoot.position.set(x, y, z);
    this.catRoot.rotation.y = Math.atan2(cam.position.x - x, cam.position.z - z);
    this.catSq.scale.set(sx, sy, 1);
    this.catPivot.rotation.z = rz + sample(ROLL, t);
    const hot = clamp01(sample(HOT, t));
    this.catMat.color.setRGB(1, 1 - 0.5 * hot, 1 - 0.58 * hot);
    // sombra: jogada para a DIREITA (a luz da foto vem da esquerda); encolhe quando ele sobe
    const lift = 1 / (1 + y * 0.25);
    this.shadow.position.set(x + 0.45 * sx, 0.12, z);
    this.shadow.scale.set(1.9 * sx * lift, 0.8 * lift, 1);
    this.shadowMat.opacity = 0.34 * lift;
  }

  private poseSpace(t: number) {
    const tp = t - T_PLANET, tc = t - T_CRACK, fr = Math.round(t * FPS);
    const hash = (i: number, k: number) => { const q = Math.sin(i * 12.9898 + k * 78.233 + fr * 3.17) * 43758.5453; return q - Math.floor(q) - 0.5; };
    this.planet.rotation.set(0.35, 0.6 + 0.05 * (t - T_SPACE), 0);
    this.smoothPlanet.visible = t < T_CRACK;
    // racha (lava aparece nas frestas) e explode
    const u = clamp01(tc / (T_PLANET - T_CRACK));
    this.shards.forEach((s, i) => {
      s.m.visible = t >= T_CRACK;
      if (!s.m.visible) return;
      if (tp < 0) {
        const d = 0.25 + 1.2 * u * u, j = 0.25 * u;
        s.m.position.set(s.c[0] + s.d0[0] * d + hash(i, 1) * j, s.c[1] + s.d0[1] * d + hash(i, 2) * j, s.c[2] + s.d0[2] * d + hash(i, 3) * j);
        s.m.rotation.set(0, 0, 0);
      } else {
        const d = 1.45 + s.sp * tp;
        s.m.position.set(s.c[0] + s.dir[0] * d, s.c[1] + s.dir[1] * d, s.c[2] + s.dir[2] * d);
        s.m.rotation.set(s.w[0] * tp, s.w[1] * tp, s.w[2] * tp);
      }
    });
    // núcleo de lava: aparece nas frestas, esfria e some depois da explosão
    this.magmaCore.visible = t >= T_CRACK && tp < 0.9;
    this.magmaCore.scale.setScalar(Math.max(0.01, 1 - smooth(tp / 0.9)));
    const cool = smooth(tp / 1.6);
    this.magmaMat.color.setRGB(1.0 - 0.75 * cool, 0.28 - 0.18 * cool, 0.05);
    this.halo.visible = tp < 0.3;
    (this.halo.material as THREE.SpriteMaterial).opacity = 0.55 * (1 - smooth(tp / 0.3));
    this.core.visible = t >= T_CRACK && tp < 1.6;
    if (this.core.visible) {
      const s = tp < 0 ? 60 : 60 + 90 * easeOut(tp);
      this.core.scale.set(s, s, 1); (this.core.material as THREE.SpriteMaterial).opacity = tp < 0 ? 0.9 * u : 1 - smooth(tp / 1.6);
    }
    this.note.visible = false;
  }
}
