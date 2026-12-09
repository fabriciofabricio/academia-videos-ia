// short5 "Ninguém em casa": linha do tempo (gato, câmera, tremores, flash). Tudo é função pura do tempo/frame.
// Coordenadas em metros. A casa tem a porta em (0,0,0) virada para +z; o sol vem da ESQUERDA e da frente (a foto do gato é iluminada assim).
// Rodada 2 (2026-11-05): o gato bate na porta DE LADO (vindo da direita, câmera de frente), anticipação/impacto/recuo mais naturais,
// quintal reorganizado (tudo o que quebra fica à direita da porta), câmera que segue a bola, entalado visto de DENTRO da casa,
// explosão vista do alto, planeta com continentes.
export const FPS = 30;
export const TOTAL = 1110; // 37 s
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (x: number) => 1 - (1 - clamp01(x)) ** 3;

// ---------- tempos-chave (s) — base também para o som (Etapa 6) ----------
export const PEEP_HIT = 2.4;            // cara no olho mágico
export const HITS = [3.6, 5.0, 6.6];    // as três batidas de lado na porta
export const T_TILE = 5.15;             // telha cai
export const T_NOTE = 8.1;              // bilhete desliza para fora, por baixo da porta
export const T_MAIL = 14.4;             // pula na caixa de correio (amassa em 14,5)
export const T_FENCE = 15.5;            // bundada na cerca (dominó)
export const T_ROLL = 17.3;             // começa a rolar
export const T_CART = 18.9;             // atropela a carroça
export const T_TREE = 20.15;            // árvore tomba (cai no chão em ~20,95)
export const T_JUMP = 22.2;             // pula
export const T_BLAST1 = 24.0;           // cai no telhado: casa explode
export const T_LAND = 24.7;             // quica e cai no gramado
export const T_NUDGE = 26.5;            // empurra a porta
export const T_OPEN = 26.62;            // porta abre (rangido até ~27,4)
export const T_STUCK = 27.95;           // entala
export const T_LINTEL = 30.45;          // a verga do batente estoura
export const T_FRAME = 31.7;            // os batentes estouram
export const T_BOOM = 32.0;             // o gato explode
export const T_SPACE = 34.0;            // corte para o espaço (o vídeo termina com o planeta explodindo)
export const T_CRACK = 34.35;           // o planeta racha (brilho de lava)
export const T_PLANET = 34.8;           // o planeta explode
export const T_CLOSE = 35.4;            // corte para a porta flutuando
export const T_DOOR_SPACE = 36.2;       // a porta abre no espaço
export const T_MEOW = 36.45;            // miau fininho (gatinho na porta)

// ---------- lugares ----------
export const MAILBOX: V3 = [5.4, 0, 2.6];
export const FENCE_X0 = 7.4;            // 5 tábuas de 0,8 m até x = 11,4 (z = 2,6)
export const CART: V3 = [11.8, 0, 5.4];
export const TREE: V3 = [16.6, 0, 4.4];
export const FLOWER_X = [6.2, 6.68, 7.16, 7.64, 8.12, 8.6];

// ---------- faixas de animação (interpolação entre chaves; chaves com o mesmo tempo = salto) ----------
export type Ease = "lin" | "smooth" | "in" | "out";
export type K = [t: number, v: number, e?: Ease];
const ease = (e: Ease | undefined, u: number) =>
  e === "in" ? u ** 2.4 : e === "out" ? 1 - (1 - u) ** 2.4 : e === "lin" ? u : u * u * (3 - 2 * u);
export const sample = (keys: K[], t: number): number => {
  if (t < keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t < keys[i][0]) {
      const [t0, v0] = keys[i - 1];
      const [t1, v1, e] = keys[i];
      return v0 + (v1 - v0) * ease(e, (t - t0) / (t1 - t0));
    }
  }
  return keys[keys.length - 1][1];
};

// Batidas: o gato fica à DIREITA da porta (z 1,6) e se joga de lado para a esquerda: recua, rebola (antecipação), dispara,
// achata contra a parede (borda esquerda parada na porta), quica de volta. Três vezes, cada vez mais forte.
export const X: K[] = [[0, 0], [2.5, 0],
  [2.5, 1.45], [2.8, 2.3, "out"], [3.2, 3.4], [3.42, 3.5], [3.6, 1.75, "in"], [3.63, 1.42, "out"], [3.7, 1.45], [3.95, 2.3, "out"],
  [4.4, 3.6], [4.77, 3.7], [5.0, 1.78, "in"], [5.03, 1.4, "out"], [5.1, 1.43], [5.35, 2.4, "out"],
  [5.9, 3.9], [6.37, 4.0], [6.6, 1.85, "in"], [6.63, 1.3, "out"], [6.72, 1.33], [7.1, 2.6, "out"], [7.5, 2.5], [8.0, 2.5],
  [8.0, -14], [10.9, -14],
  [10.9, 1.2], [11.3, 1.2], [11.6, 0.95], [12.2, 0.95], [12.5, 1.2], [13.5, 1.2],
  [14.05, 4.6], [14.25, 5.15, "out"], [14.4, 5.4], [15.05, 5.4],
  [15.35, 5.9], [15.5, 6.4, "in"], [15.62, 6.1, "out"], [16.99, 6.1],
  [17.0, 4.6], [17.3, 4.6], [18.9, 9.4, "in"], [19.0, 9.8, "out"], [19.95, 14.8], [20.1, 15.1, "out"], [20.99, 15.1],
  [21.0, 0], [32, 0]];
export const Z: K[] = [[0, 9], [1.6, 3.3, "out"], [2.1, 3.3], [2.38, 1.05, "in"], [2.5, 0.95],
  [2.5, 1.6], [8.0, 1.6], [8.0, 4], [10.9, 4], [10.9, 2.4], [13.5, 2.4], [14.05, 2.6], [16.99, 2.6],
  [17.0, 5.4], [20.99, 5.4],
  [21.0, 7.0], [22.75, 7.0], [22.75, -2.8], [24.0, -2.8], [24.7, 3.8, "lin"], [25.6, 3.8], [26.4, 1.6], [26.5, 1.35, "out"], [26.62, 1.6, "out"], [27.0, 1.6], [27.4, 1.45],
  [27.95, 0.06, "in"], [28.02, 0.16, "out"], [28.12, 0.06], [31.7, 0.06], [32.0, 0.3]];
export const Y: K[] = [[0, 0], [14.05, 0], [14.25, 1.6, "out"], [14.4, 1.3, "in"], [14.5, 0.2, "in"], [14.85, 0.2], [15.05, 0],
  [22.2, 0], [22.75, 16, "out"], [23.7, 16], [24.0, 5.3, "in"], [24.35, 7.5, "out"], [24.7, 0, "in"]];
export const SX: K[] = [[0, 1], [1.6, 1], [1.95, 1.06], [2.1, 1.06], [2.38, 0.96, "in"], [2.45, 1.28, "out"], [2.5, 1.2],
  [2.5, 0.85], [2.8, 1, "out"], [3.2, 1], [3.3, 1.06], [3.42, 1.08], [3.6, 1.14, "in"], [3.63, 0.8, "out"], [3.7, 0.82], [3.95, 1.04, "out"], [4.2, 1],
  [4.6, 1.07], [4.77, 1.1], [5.0, 1.16, "in"], [5.03, 0.76, "out"], [5.1, 0.78], [5.35, 1.05, "out"], [5.6, 1],
  [6.2, 1.1], [6.37, 1.12], [6.6, 1.2, "in"], [6.63, 0.7, "out"], [6.72, 0.72], [7.1, 1.06, "out"], [7.4, 1],
  [12.9, 1], [13.1, 1.06], [13.5, 1.04], [13.8, 1], [14.05, 1], [14.15, 1.08], [14.25, 0.92, "out"], [14.4, 0.95], [14.5, 1.35, "out"], [14.85, 1.3], [15.05, 1],
  [15.35, 1], [15.5, 1.2, "out"], [15.7, 1],
  [17.0, 1], [17.15, 1.06], [17.3, 1], [18.9, 1], [19.0, 1.15, "out"], [19.4, 1], [19.95, 1], [20.05, 1.12, "out"], [20.3, 1],
  [21.6, 1], [22.0, 1.15], [22.2, 0.85, "in"], [22.6, 0.9], [23.7, 0.9], [24.0, 0.9], [24.06, 1.45, "out"], [24.2, 0.95], [24.6, 0.95], [24.7, 1.4, "out"], [25.0, 1],
  [26.4, 1], [26.5, 0.95], [26.62, 1], [27.4, 1], [27.95, 0.78, "in"], [28.02, 0.82], [28.12, 0.78], [29.5, 0.8],
  [30.4, 1.05], [30.45, 1.08, "out"], [31.7, 1.35], [32.0, 1.8, "in"]];
export const SY: K[] = [[0, 1], [1.6, 1], [1.95, 0.9], [2.1, 0.9], [2.38, 1.06, "in"], [2.45, 0.78, "out"], [2.5, 0.82],
  [2.5, 1.12], [2.8, 1, "out"], [3.2, 1], [3.3, 0.92], [3.42, 0.9], [3.6, 0.9, "in"], [3.63, 1.15, "out"], [3.7, 1.13], [3.95, 0.97, "out"], [4.2, 1],
  [4.6, 0.9], [4.77, 0.88], [5.0, 0.88, "in"], [5.03, 1.2, "out"], [5.1, 1.18], [5.35, 0.96, "out"], [5.6, 1],
  [6.2, 0.86], [6.37, 0.84], [6.6, 0.86, "in"], [6.63, 1.3, "out"], [6.72, 1.28], [7.1, 0.95, "out"], [7.4, 1],
  [12.9, 1], [13.1, 1.12], [13.5, 1.1], [13.8, 1], [14.05, 1], [14.15, 0.9], [14.25, 1.1, "out"], [14.4, 1.05], [14.5, 0.6, "out"], [14.85, 0.62], [15.05, 1],
  [15.35, 1], [15.5, 0.85, "out"], [15.7, 1],
  [17.0, 1], [17.15, 0.92], [17.3, 1], [18.9, 1], [19.0, 0.85, "out"], [19.4, 1], [19.95, 1], [20.05, 0.9, "out"], [20.3, 1],
  [21.6, 1], [22.0, 0.7], [22.2, 1.25, "in"], [22.6, 1.18], [23.7, 1.18], [24.0, 1.2], [24.06, 0.55, "out"], [24.2, 1.1], [24.6, 1.1], [24.7, 0.62, "out"], [25.0, 1],
  [26.4, 1], [26.5, 1.06], [26.62, 1], [27.4, 1], [27.95, 1.02, "in"], [29.5, 1.02],
  [30.4, 1.04], [30.45, 1.1, "out"], [31.7, 1.45], [32.0, 1.9, "in"]];
// giro no centro do cartão (rad): inclinações de cabeça, quadril na cerca, rolar como bola (4π... aqui 2π = volta inteira, em pé de novo)
export const ROLL: K[] = [[0, 0], [11.3, 0], [11.6, 0.07], [12.2, 0.07], [12.5, 0],
  [15.3, 0], [15.45, -0.12], [15.6, 0.05], [15.8, 0],
  [17.0, 0], [17.3, 0.15], [18.9, -2.9, "in"], [19.95, -6.2832, "out"], [19.95, 0],
  [25.0, 0], [25.2, 0.08], [25.5, 0.08], [25.6, 0]];
export const HOT: K[] = [[29.5, 0], [30.45, 0.45], [31.7, 0.85], [32.0, 1]]; // fica vermelho
export const HIDDEN: [number, number][] = [[8.0, 10.9], [22.75, 23.7], [T_BOOM, 1e9]]; // gato fora de quadro / explodiu
export const NO_WADDLE: [number, number][] = [[17.3, 19.95], [22.2, 25.0]];
// tremidas: envelope "bell" (sobe e desce), "grow" (cresce) ou "decay" (cai)
export type Env = "bell" | "grow" | "decay";
export const WOBBLES: { a: number; b: number; rz: number; x: number; hz: number; env: Env }[] = [
  { a: 3.2, b: 3.42, rz: 0.06, x: 0, hz: 7, env: "bell" },       // rebola antes de cada batida
  { a: 4.4, b: 4.77, rz: 0.08, x: 0, hz: 7, env: "bell" },
  { a: 5.9, b: 6.37, rz: 0.1, x: 0, hz: 7, env: "bell" },
  { a: 7.1, b: 8.0, rz: 0.1, x: 0, hz: 2.2, env: "decay" },      // tonto depois da 3ª batida
  { a: 12.9, b: 13.5, rz: 0.03, x: 0.05, hz: 14, env: "grow" },  // treme de raiva
  { a: 19.95, b: 20.4, rz: 0.08, x: 0.1, hz: 4, env: "bell" },   // se esfrega na árvore
  { a: 27.95, b: 29.5, rz: 0.1, x: 0.05, hz: 5, env: "grow" },   // esperneia entalado
  { a: 29.5, b: 31.98, rz: 0.1, x: 0.12, hz: 13, env: "grow" },  // incha e treme
];

// ---------- câmera ----------
export const SPACE: V3 = [0, 3000, 0]; // origem da cena do espaço
export const doorSpace = (t: number): V3 => [SPACE[0] + 30 - 0.8 * (t - T_SPACE), SPACE[1] + 8 + 0.25 * (t - T_SPACE), SPACE[2] + 62 - 0.5 * (t - T_SPACE)];
type Shot = { a: number; b: number; p: [V3, V3]; l: [V3, V3]; fov: [number, number]; lin?: boolean; roll?: number; rel?: boolean; follow?: boolean };
const S = (p: V3): V3 => [SPACE[0] + p[0], SPACE[1] + p[1], SPACE[2] + p[2]];
const Z3: V3 = [0, 0, 0];
export const SHOTS: Shot[] = [
  { a: 0, b: 75, p: [[0, 1.5, -0.12], [0, 1.5, -0.12]], l: [[0, 2.0, 6], [0, 2.0, 1.5]], fov: [100, 100], lin: true },          // 1 olho mágico (de dentro)
  { a: 75, b: 123, p: [[-2.0, 2.4, 19], [-1.6, 2.3, 17.8]], l: [[1.2, 2.0, 1.0], [1.2, 2.0, 1.0]], fov: [42, 42] },           // 2a geral: 1ª batida
  { a: 123, b: 190, p: [[-0.8, 1.8, 12.5], [-0.5, 1.8, 11.8]], l: [[1.4, 1.6, 1.0], [1.4, 1.6, 1.0]], fov: [48, 48] },        // 2b médio: 2ª
  { a: 190, b: 240, p: [[0.2, 0.5, 9.0], [0.4, 0.55, 8.4]], l: [[1.4, 2.1, 1.0], [1.4, 2.1, 1.0]], fov: [56, 54], roll: 0.035 }, // 2c baixo: 3ª
  { a: 240, b: 330, p: [[-1.5, 3.0, 7.5], [0.6, 3.4, 3.7]], l: [[0, 1.7, 0], [0.2, 0.1, 0.95]], fov: [42, 38] },              // 3 bilhete no capacho
  { a: 330, b: 405, p: [[2.3, 1.9, 11], [1.6, 2.2, 7.6]], l: [[1.2, 2.3, 2.4], [1.2, 2.3, 2.4]], fov: [38, 38] },              // 4 close no rosto
  { a: 405, b: 452, p: [[3.4, 1.7, 10.5], [3.7, 1.7, 10.0]], l: [[5.0, 1.4, 2.6], [5.1, 1.4, 2.6]], fov: [42, 42] },          // 5a caixa de correio
  { a: 452, b: 510, p: [[6.2, 1.7, 12.0], [6.6, 1.7, 11.4]], l: [[7.8, 1.2, 2.6], [8.0, 1.2, 2.6]], fov: [46, 46] },          // 5b cerca
  { a: 510, b: 630, p: [Z3, Z3], l: [Z3, Z3], fov: [46, 46], follow: true },                                                   // 6 segue a bola
  { a: 630, b: 750, p: [[-4.0, 1.6, 18], [-3.2, 1.8, 16.2]], l: [[0, 3.2, 0], [0, 3.2, 0]], fov: [50, 50] },                  // 7 clímax
  { a: 750, b: 822, p: [[-4.6, 1.2, 8.5], [-4.0, 1.3, 7.6]], l: [[0, 1.3, 1.4], [0, 1.3, 1.4]], fov: [42, 42] },              // 8a a porta sozinha
  { a: 822, b: 885, p: [[0.4, 1.55, -6.8], [0.3, 1.6, -6.2]], l: [[0, 1.7, 0.4], [0, 1.7, 0.4]], fov: [40, 40] },             // 8b entala (de dentro)
  { a: 885, b: 960, p: [[0.3, 1.7, -6.0], [0.1, 2.0, -3.4]], l: [[0, 1.9, 0.4], [0, 2.25, 0.4]], fov: [40, 36] },             // 9 incha
  { a: 960, b: 1020, p: [[0, 52, 30], [0, 70, 44]], l: [[0, 0, -4], [0, 0, -6]], fov: [56, 56], roll: 0.03 },                 // 10 BOOM visto do alto
  { a: 1020, b: 1110, p: [S([0, 10, 330]), S([0, 8, 480])], l: [S([0, 0, 0]), S([0, 0, 0])], fov: [36, 36] },                // 11 planeta: racha e explode (fim do vídeo)
];
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
export const camAt = (f: number): Cam => {
  const s = shotAt(f);
  const u0 = clamp01((f - s.a) / (s.b - s.a));
  const u = s.lin ? u0 : smooth(u0);
  const t = f / FPS;
  let pos = lerp3(s.p[0], s.p[1], u), look = lerp3(s.l[0], s.l[1], u);
  if (s.follow) { // segue o gato com um pouco de atraso (média dos últimos 0,4 s), abrindo à direita no fim para mostrar a árvore caindo
    let lx = 0;
    for (let k = 0; k < 6; k++) lx += sample(X, Math.max(s.a / FPS, t - 0.08 * k));
    lx /= 6;
    const lead = 1.8 * smooth((t - 19.8) / 0.8);
    pos = [lx - 2.0 + lead * 0.5, 3.0, 19.5]; look = [lx + lead, 1.4, 5.2];
  }
  if (s.rel) { const d = doorSpace(t); pos = [pos[0] + d[0], pos[1] + d[1], pos[2] + d[2]]; look = d; }
  return { pos, look, fov: s.fov[0] + (s.fov[1] - s.fov[0]) * u, roll: s.roll ?? 0 };
};

// ---------- tremores da câmera (impactos) ----------
export const SHAKES: { t: number; amp: number; dur: number }[] = [
  { t: PEEP_HIT, amp: 0.35, dur: 0.5 }, { t: HITS[0], amp: 0.08, dur: 0.35 }, { t: HITS[1], amp: 0.14, dur: 0.4 }, { t: HITS[2], amp: 0.26, dur: 0.6 },
  { t: 14.5, amp: 0.05, dur: 0.3 }, { t: T_FENCE, amp: 0.06, dur: 0.35 }, { t: T_CART, amp: 0.16, dur: 0.5 }, { t: T_TREE + 0.8, amp: 0.1, dur: 0.3 },
  { t: T_JUMP, amp: 0.06, dur: 0.3 }, { t: T_BLAST1, amp: 0.6, dur: 1.2 }, { t: T_LAND, amp: 0.15, dur: 0.4 }, { t: T_STUCK, amp: 0.06, dur: 0.3 },
  { t: T_LINTEL, amp: 0.12, dur: 0.35 }, { t: T_FRAME, amp: 0.25, dur: 0.4 }, { t: T_BOOM, amp: 1.0, dur: 1.8 },
  { t: T_CRACK, amp: 0.15, dur: 0.45 }, { t: T_PLANET, amp: 0.7, dur: 1.4 },
];
export const shakeAt = (f: number): V3 => {
  const t = f / FPS;
  let x = 0, y = 0, z = 0;
  for (const s of SHAKES) {
    const dt = t - s.t;
    if (dt < 0 || dt > s.dur) continue;
    const k = s.amp * (1 - dt / s.dur) ** 2;
    x += k * Math.sin(f * 7.31 + s.t * 3); y += k * Math.sin(f * 9.17 + s.t * 5); z += k * 0.4 * Math.sin(f * 5.3 + s.t);
  }
  return [x, y, z];
};
/** flash branco da tela inteira (0..1): curto, para a explosão do mundo aparecer logo depois */
export const flashAt = (f: number): number => {
  const t = f / FPS;
  if (t >= T_BOOM && t < T_BOOM + 0.067) return smooth((t - T_BOOM) / 0.067);
  if (t >= T_BOOM + 0.067 && t < T_BOOM + 0.17) return 1;
  if (t >= T_BOOM + 0.17 && t < T_BOOM + 0.6) return 1 - smooth((t - T_BOOM - 0.17) / 0.43);
  if (t >= T_PLANET && t < T_PLANET + 0.04) return 0.5 * smooth((t - T_PLANET) / 0.04);
  if (t >= T_PLANET + 0.04 && t < T_PLANET + 0.25) return 0.5 * (1 - smooth((t - T_PLANET - 0.04) / 0.21));
  return 0;
};
/** escurece nos últimos quadros */
export const fadeOutAt = (f: number) => clamp01((f - (TOTAL - 8)) / 8);
