// LINHA DO TEMPO do vídeo: tempos, cenário, personagem e câmera. Tudo é função pura do quadro (frame), então qualquer
// quadro sai igual no estúdio, no still e no render. Coordenadas em metros; y para cima; a câmera olha, em geral, para -z.
// Este arquivo é o MODELO copiado pelo kit/novo.py: troque os valores pelo roteiro do seu vídeo.
import type { Light } from "../../base/tipos";

export const FPS = 30;
// Duração total. Com narração: use o "total" de projetos/<nome>/tempos.json (python elevenlabs/eleven.py colar <nome>).
export const TOTAL = 12 * FPS;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };

// ---------- faixas de animação: [tempo em s, valor, curva]; duas chaves no mesmo tempo = salto ----------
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

// ---------- tempos-chave (s): a mesma lista serve para o som (efeitos no tempo certo) ----------
export const T_ENTRA = 0.5;   // o personagem entra andando
export const T_PULO = 5.0;    // pula de alegria
export const T_FIM = 11.0;    // começa o escurecimento final

// ---------- cenário: modelos da Kenney ("kit/modelo"; lista completa em assets/3d/CATALOGO.md) ----------
export const MODELOS = [
  "nature-kit/tree_oak", "nature-kit/tree_default", "nature-kit/plant_bushLarge", "nature-kit/flower_redA",
  "fantasy-town-kit/cart", "fantasy-town-kit/fence",
];
// [modelo, x, z, giro em graus, maior medida em metros]
// O quadro é vertical: a 20 m da câmera ele só mostra uns 8 m de largura. Deixe o que importa entre x = -3 e x = 3.
export const CENARIO: [string, number, number, number, number][] = [
  ["tree_oak", -2.4, -6, 0, 5.5],
  ["tree_default", 2.8, -9, 30, 6.5],
  ["plant_bushLarge", -1.9, -1.6, 0, 1.4],
  ["flower_redA", 1.0, 0.9, 0, 0.45],
  ["flower_redA", 1.5, 0.4, 40, 0.4],
  ["cart", 2.3, -2.8, -25, 2.2],
  ["fence", -0.6, -3.4, 0, 1.2],
  ["fence", 0.6, -3.4, 0, 1.2],
];

// ---------- personagem: imagem PNG recortada (public/videos/<nome>/personagem.png), sempre virada para a câmera ----------
export const ALTURA = 1.7;                                             // metros
export const PX: K[] = [[0, -6], [T_ENTRA, -6], [3.5, 0, "out"]];       // anda da esquerda até o centro
export const PZ: K[] = [[0, 1.5]];
export const PY: K[] = [[0, 0], [T_PULO, 0], [T_PULO + 0.3, 0.9, "out"], [T_PULO + 0.6, 0, "in"]];
// estica e achata (desenho animado): antecipação antes do pulo, esticado no ar, achatado no pouso
export const SX: K[] = [[0, 1], [T_PULO - 0.25, 1], [T_PULO, 1.12, "in"], [T_PULO + 0.15, 0.9, "out"], [T_PULO + 0.6, 0.9], [T_PULO + 0.68, 1.15, "out"], [T_PULO + 0.9, 1]];
export const SY: K[] = [[0, 1], [T_PULO - 0.25, 1], [T_PULO, 0.88, "in"], [T_PULO + 0.15, 1.12, "out"], [T_PULO + 0.6, 1.1], [T_PULO + 0.68, 0.85, "out"], [T_PULO + 0.9, 1]];

// ---------- câmera: um plano por trecho; p = posição (início, fim), l = para onde olha (início, fim), fov em graus ----------
// Câmera parada quando alguém fala; movimento só com motivo (seguir quem entra, revelar o lugar).
export type Plano = { a: number; b: number; p: [V3, V3]; l: [V3, V3]; fov: [number, number] };
export const PLANOS: Plano[] = [
  { a: 0, b: 4 * FPS, p: [[0, 3.2, 15], [0, 2.6, 12]], l: [[0, 1.4, 0], [0, 1.3, 0]], fov: [42, 40] },       // 1 geral: o lugar
  { a: 4 * FPS, b: 8 * FPS, p: [[2.6, 1.6, 7], [2.4, 1.6, 6.6]], l: [[0, 1.1, 1.5], [0, 1.1, 1.5]], fov: [36, 36] }, // 2 médio: o pulo
  { a: 8 * FPS, b: TOTAL, p: [[0.8, 1.5, 5.6], [0.7, 1.5, 5.2]], l: [[0, 1.2, 1.5], [0, 1.2, 1.5]], fov: [32, 32] }, // 3 mais perto
];
export const planoEm = (f: number) => PLANOS.find((s) => f >= s.a && f < s.b) ?? PLANOS[PLANOS.length - 1];
const lerp3 = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
export const camEm = (f: number) => {
  const s = planoEm(f), u = smooth((f - s.a) / (s.b - s.a));
  return { pos: lerp3(s.p[0], s.p[1], u), look: lerp3(s.l[0], s.l[1], u), fov: s.fov[0] + (s.fov[1] - s.fov[0]) * u };
};

// ---------- luz e camadas 2D ----------
export const luzEm = (_f: number): Light => "golden";            // "day" | "golden" | "night"
export const escurecerEm = (f: number) => clamp01((f / FPS - T_FIM) / (TOTAL / FPS - T_FIM));
