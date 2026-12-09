"""Previz EM BLOCO para o Seedance 2.5: pilares (pessoas) e caixas (móveis), câmera animada, cortes secos. Sai um MP4 9:16.
Lição do Dan Keeft: previz detalhada estraga o take; o Seedance só aproveita o movimento da câmera e as posições.
    python seedance/previz.py <cena.json> <saida.mp4>
cena.json:
{"dur": 12.9, "fps": 24, "largura": 480, "altura": 854,
 "caixas": [{"pos": [x, y, z], "tam": [lx, ly, lz], "cor": "#887766"}],          # y = altura do centro
 "atores": {"JULIA": {"cor": "#c0504a", "kf": [[t, x, z, altura, yaw_graus], ...]}},  # yaw 0 = olhando para +z
 "planos": [{"ini": 0, "mao": 0.6, "passo": true,
             "kf": [[t, px, py, pz, alvo_x, alvo_y, alvo_z, fov_vertical], ...]}]}  # t absoluto; plano vale até o próximo
mao = intensidade do tremor de câmera na mão (0 = tripé/steadicam); passo = balanço do operador andando.
"""
import base64, json, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

THREE = Path(__file__).resolve().parent.parent / "app" / "node_modules" / "three" / "build"

PAGINA = """<!doctype html><html><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"http://previz.local/three/three.module.js"}}</script>
<script type="module">
import * as THREE from 'three';
const S = window.SPEC;
const r = new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true});
r.setSize(S.largura, S.altura); document.body.appendChild(r.domElement);
const cena = new THREE.Scene(); cena.background = new THREE.Color('#2a2a2a');
cena.add(new THREE.HemisphereLight(0xffffff, 0x444444, 1.6));
const sol = new THREE.DirectionalLight(0xffffff, 1.4); sol.position.set(3, 6, 2); cena.add(sol);
const chao = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshLambertMaterial({color:'#5c5c5c'}));
chao.rotation.x = -Math.PI/2; cena.add(chao);
const grade = new THREE.GridHelper(40, 80, 0x777777, 0x6a6a6a); grade.position.y = 0.002; cena.add(grade);
for (const c of S.caixas || []) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(...c.tam), new THREE.MeshLambertMaterial({color: c.cor || '#8a8a8a'}));
  m.position.set(...c.pos); cena.add(m);
}
const atores = {};
for (const [nome, a] of Object.entries(S.atores || {})) {
  const g = new THREE.Group(), mat = new THREE.MeshLambertMaterial({color: a.cor || '#aaaaaa'});
  const corpo = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.21, 1, 20), mat);
  const cabeca = new THREE.Mesh(new THREE.SphereGeometry(0.12, 20, 14), mat);
  const nariz = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.08), new THREE.MeshLambertMaterial({color:'#222'}));
  g.add(corpo, cabeca, nariz); cena.add(g); atores[nome] = {g, corpo, cabeca, nariz, kf: a.kf};
}
const suave = x => x * x * (3 - 2 * x);
function interp(kf, t) {
  if (t <= kf[0][0]) return kf[0].slice(1);
  for (let i = 0; i < kf.length - 1; i++) {
    const a = kf[i], b = kf[i + 1];
    if (t <= b[0]) { const u = suave((t - a[0]) / Math.max(b[0] - a[0], 1e-6)); return a.slice(1).map((v, j) => v + (b[j + 1] - v) * u); }
  }
  return kf[kf.length - 1].slice(1);
}
const cam = new THREE.PerspectiveCamera(50, S.largura / S.altura, 0.05, 100);
const ruido = (t, f) => Math.sin(t*f*1.0)*0.5 + Math.sin(t*f*2.3+1.7)*0.3 + Math.sin(t*f*4.1+0.4)*0.2;
window.quadro = (t) => {
  for (const a of Object.values(atores)) {
    const [x, z, alt, yaw] = interp(a.kf, t);
    a.g.position.set(x, 0, z); a.g.rotation.y = yaw * Math.PI / 180;
    const h = alt - 0.26; a.corpo.scale.y = h; a.corpo.position.y = h / 2;
    a.cabeca.position.y = alt - 0.13; a.nariz.position.set(0, alt - 0.13, 0.13);
  }
  let p = S.planos[0];
  for (const q of S.planos) if (t >= q.ini) p = q;
  const [px, py, pz, ax, ay, az, fov] = interp(p.kf, t);
  const m = p.mao || 0, bob = p.passo ? Math.abs(Math.sin(t * Math.PI * 1.9)) * 0.025 : 0;
  cam.position.set(px + ruido(t, 1.3) * 0.012 * m, py + ruido(t + 5, 1.1) * 0.01 * m + bob, pz);
  cam.lookAt(ax + ruido(t + 9, 0.9) * 0.02 * m, ay + ruido(t + 3, 1.2) * 0.015 * m, az);
  cam.fov = fov; cam.updateProjectionMatrix();
  r.render(cena, cam);
  return r.domElement.toDataURL('image/jpeg', 0.9);
};
window.pronto = true;
</script></body></html>"""


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    saida = Path(sys.argv[2]).resolve()
    spec.setdefault("fps", 24); spec.setdefault("largura", 480); spec.setdefault("altura", 854)
    tmp = Path(tempfile.mkdtemp(prefix="previz_"))
    with sync_playwright() as p:
        nav = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = nav.new_page(viewport={"width": spec["largura"], "height": spec["altura"]})

        def servir(rota):
            url = rota.request.url
            if url.startswith("http://previz.local/three/"):
                rota.fulfill(path=str(THREE / url.rsplit("/", 1)[1]), content_type="text/javascript")
            else:
                rota.fulfill(body=PAGINA, content_type="text/html")
        pg.route("http://previz.local/**", servir)
        pg.add_init_script(f"window.SPEC = {json.dumps(spec)};")
        pg.goto("http://previz.local/index.html")
        pg.wait_for_function("window.pronto === true", timeout=30000)
        n = int(round(spec["dur"] * spec["fps"]))
        for i in range(n):
            url = pg.evaluate(f"window.quadro({i / spec['fps']})")
            (tmp / f"q{i:05d}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))
        nav.close()
    saida.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(spec["fps"]), "-i", str(tmp / "q%05d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(saida)], check=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
    print(f"{saida.name}: {n} quadros, {spec['dur']} s")


if __name__ == "__main__":
    main()
