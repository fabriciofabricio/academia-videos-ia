// Modelos 3D da Kenney (kenney.nl/assets, licença CC0): baixados pelo aluno e importados com
//   python animacao-3d/ferramentas/importar_kenney.py
// que copia os .glb de cada kit para public/assets/<kit>/ e escreve o catálogo (public/assets/catalogo.json).
// Nas cenas, cada modelo é chamado por "kit/modelo", ex.: "nature-kit/tree_oak", "fantasy-town-kit/cart".
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";

const loader = new GLTFLoader();

/** "nature-kit/tree_oak" -> "tree_oak" (a chave usada no objeto de modelos) */
export const nomeModelo = (ref: string) => ref.split("/").pop() as string;

/** Carrega a lista "kit/modelo". Se faltar um, o erro diz qual kit baixar. */
export function carregarModelos(refs: string[]): Promise<Record<string, THREE.Object3D>> {
  return Promise.all(refs.map((ref) => {
    const [kit] = ref.split("/");
    return loader.loadAsync(staticFile(`assets/${ref}.glb`)).then(
      (g) => [nomeModelo(ref), g.scene] as const,
      () => {
        throw new Error(`Modelo "${ref}" não encontrado em public/assets/. Baixe o kit "${kit}" em https://kenney.nl/assets, `
          + `salve o .zip em assets/3d/ e rode: python animacao-3d/ferramentas/importar_kenney.py`);
      });
  })).then((lista) => Object.fromEntries(lista));
}

/** Carrega um .glb opcional de public/ (ex.: o modelo real de um produto). Sem o arquivo, devolve null. */
export function carregarArquivo(caminho: string): Promise<THREE.Object3D | null> {
  return loader.loadAsync(staticFile(caminho)).then((g) => g.scene, () => null);
}

/** Carrega uma imagem de public/ como textura (ex.: personagem recortado em PNG). Sem o arquivo, devolve null. */
export function carregarImagem(caminho: string): Promise<THREE.Texture | null> {
  return new THREE.TextureLoader().loadAsync(staticFile(caminho)).then((t) => {
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  }, () => null);
}

/** Cópia do modelo apoiada no chão (y = 0), centrada em x/z e com a MAIOR medida igual a `tamanho` metros. */
export function colocar(modelo: THREE.Object3D, tamanho: number): THREE.Group {
  const g = modelo.clone(true);
  const box = new THREE.Box3().setFromObject(g);
  const sz = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
  g.position.set(-c.x, -box.min.y, -c.z);
  const dentro = new THREE.Group(); dentro.add(g); dentro.scale.setScalar(tamanho / Math.max(sz.x, sz.y, sz.z));
  const fora = new THREE.Group(); fora.add(dentro); return fora;
}
