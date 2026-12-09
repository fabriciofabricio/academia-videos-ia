// O MUNDO do vídeo: céu, chão, cenário com os modelos da Kenney e o personagem (cartão 2D num mundo 3D, como nos exemplos).
// update(f, câmera) posiciona tudo para o quadro f. Modelo copiado pelo kit/novo.py: adapte ao seu roteiro.
import * as THREE from "three";
import { ctex, grass, rep } from "../../base/paint";
import { NOINK } from "../../base/ink";
import { carregarModelos, carregarImagem, colocar } from "../../base/kenney";
import type { Mundo } from "../../base/palco";
import { FPS, MODELOS, CENARIO, ALTURA, PX, PZ, PY, SX, SY, sample, camEm } from "./story";

export const NOME = "__NOME__";   // o nome do projeto (kit/novo.py troca)

export type Kit = { modelos: Record<string, THREE.Object3D>; personagem: THREE.Texture | null };
let kitP: Promise<Kit> | null = null;
export const carregarKit = (): Promise<Kit> => {
  if (!kitP) {
    kitP = Promise.all([carregarModelos(MODELOS), carregarImagem(`videos/${NOME}/personagem.png`)])
      .then(([modelos, personagem]) => ({ modelos, personagem }));
  }
  return kitP;
};

class MundoVideo implements Mundo {
  root = new THREE.Group();
  private ceu: THREE.Texture;
  private pers = new THREE.Group();     // gira para olhar a câmera
  private corpo = new THREE.Group();    // estica e achata a partir dos pés
  private sombra: THREE.Mesh;

  constructor(kit: Kit) {
    // céu em degradê
    this.ceu = ctex("ceu-modelo", 4, 256, (g) => {
      const gr = g.createLinearGradient(0, 0, 0, 256);
      gr.addColorStop(0, "#6f8fd6"); gr.addColorStop(0.6, "#f2b48c"); gr.addColorStop(1, "#ffdcae");
      g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
    });
    // luz: céu + sol (o sol do lado de onde vem a luz da foto do personagem)
    this.root.add(new THREE.HemisphereLight("#ffe6c8", "#6e6a8a", 1.1));
    const sol = new THREE.DirectionalLight("#ffd0a0", 2.3); sol.position.set(-20, 24, 26); this.root.add(sol, sol.target);
    // chão
    const chao = new THREE.Mesh(new THREE.CircleGeometry(80, 64), new THREE.MeshLambertMaterial({ map: rep(grass(), 40, 40) }));
    chao.rotation.x = -Math.PI / 2; this.root.add(chao);
    // cenário
    for (const [nome, x, z, giro, tam] of CENARIO) {
      const m = colocar(kit.modelos[nome], tam);
      m.position.set(x, 0, z); m.rotation.y = (giro * Math.PI) / 180; this.root.add(m);
    }
    // personagem: imagem recortada num cartão; sem a imagem, um boneco provisório
    let cartao: THREE.Object3D;
    if (kit.personagem) {
      const img = kit.personagem.image as { width: number; height: number };
      const mat = new THREE.MeshBasicMaterial({ map: kit.personagem, transparent: true, alphaTest: 0.04, side: THREE.DoubleSide });
      cartao = new THREE.Mesh(new THREE.PlaneGeometry(ALTURA * (img.width / img.height), ALTURA), mat);
      cartao.position.y = ALTURA / 2; cartao.layers.set(NOINK);
    } else {
      cartao = new THREE.Mesh(new THREE.CapsuleGeometry(0.35, ALTURA - 0.7, 6, 16), new THREE.MeshLambertMaterial({ color: "#e07a5f" }));
      cartao.position.y = ALTURA / 2;
    }
    this.corpo.add(cartao); this.pers.add(this.corpo); this.root.add(this.pers);
    this.sombra = new THREE.Mesh(new THREE.CircleGeometry(1, 28), new THREE.MeshBasicMaterial({ color: "#2a1a1a", transparent: true, opacity: 0.32, depthWrite: false }));
    this.sombra.rotation.x = -Math.PI / 2; this.sombra.layers.set(NOINK); this.root.add(this.sombra);
  }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS;
    scene.background = this.ceu;
    const c = camEm(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.updateProjectionMatrix();
    // personagem
    const x = sample(PX, t), z = sample(PZ, t), y = sample(PY, t);
    let sy = sample(SY, t);
    const anda = Math.abs(sample(PX, t + 0.03) - sample(PX, t - 0.03)) / 0.06;
    let gira = 0;
    if (anda > 0.4) { const w = Math.sin(t * 2 * Math.PI * 2.2); sy *= 1 - 0.03 * Math.abs(w); gira = 0.05 * w; }   // ginga ao andar
    sy *= 1 + 0.012 * Math.sin(t * 2 * Math.PI * 0.8);                                                             // respiração
    this.pers.position.set(x, y, z);
    this.pers.rotation.y = Math.atan2(cam.position.x - x, cam.position.z - z);
    this.corpo.scale.set(sample(SX, t), sy, 1); this.corpo.rotation.z = gira;
    const sobe = 1 / (1 + y * 0.6);
    this.sombra.position.set(x + 0.2, 0.02, z); this.sombra.scale.set(0.7 * sobe, 0.35 * sobe, 1);
  }
}

export const criarMundo = (kit: Kit): Mundo => new MundoVideo(kit);
