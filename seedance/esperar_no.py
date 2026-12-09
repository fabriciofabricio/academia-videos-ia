"""Espera um nó de vídeo do canvas terminar (pelo `node show`, serve para gerações feitas no SITE) e baixa o vídeo.
    python seedance/esperar_no.py <plano.json> <id@modelo> [--max-min 45]
Grava resourceId no estado.json e baixa para <pasta do plano>/takes/<id>_<modelo>.mp4 (via dreamina.py baixar).
"""
import json, os, subprocess, sys, time
from pathlib import Path

EXE = os.environ.get("DREAMINA_EXE") or __import__("shutil").which("dreamina-canvas") or str(Path.home() / "bin" / "dreamina-canvas.exe")
plano_p = Path(sys.argv[1]).resolve()
chave = sys.argv[2]
maxmin = float(sys.argv[sys.argv.index("--max-min") + 1]) if "--max-min" in sys.argv else 45
plano = json.loads(plano_p.read_text(encoding="utf-8"))
perfil = plano.get("perfil") or "default"
est_p = plano_p.parent / "estado.json"
no = json.loads(est_p.read_text(encoding="utf-8"))["nos"][chave]["nodeId"]
t0 = time.time()
while True:
    p = subprocess.run([EXE, "--format", "json", "--profile", perfil, "node", "show", "--project-id", plano["projeto"],
                        "--node-id", no], capture_output=True, text=True, encoding="utf-8")
    recs = json.loads(p.stdout)["data"]["nodes"][0]["node"].get("resources") or []
    v = sorted([r for r in recs if r.get("type") == "video"], key=lambda r: int(r.get("createdAt") or 0))  # a API lista do mais novo ao mais velho
    st = v[-1]["status"] if v else "sem recurso"
    print(f"{(time.time() - t0) / 60:5.1f} min  {st}", flush=True)
    if st in ("success", "failed", "canceled"):
        break
    if time.time() - t0 > maxmin * 60:
        sys.exit("tempo esgotado")
    time.sleep(30)
if st != "success":
    sys.exit(f"geração terminou como {st}")
est = json.loads(est_p.read_text(encoding="utf-8"))
est["nos"][chave]["resourceId"] = v[-1]["resourceId"]
est["nos"][chave]["estado"] = "succeeded"
est_p.write_text(json.dumps(est, ensure_ascii=False, indent=1), encoding="utf-8")
sid, m = chave.split("@")
env = dict(os.environ, DREAMINA_PROFILE=perfil)
subprocess.run([sys.executable, str(Path(__file__).with_name("dreamina.py")), "baixar", str(plano_p), "--ids", sid, "--modelo", m], env=env)
