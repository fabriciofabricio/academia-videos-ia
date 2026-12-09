"""Mede a qualidade de gravação de vozes do ElevenLabs (mesma fala para todas) e compara com vozes de referência aprovadas.

    python seedance/medir_vozes.py <pasta_saida> "<fala>" REF:id:nome ... CAND:id:nome ...

Métricas (ffmpeg): piso de ruído (dB, menor = mais limpo), banda útil (Hz onde a energia cai 95%, maior = mais "aberto")
e planicidade espectral nos silêncios. Vozes que não estão na conta são adicionadas da biblioteca só para o teste e
removidas no fim (a não ser que já estivessem lá).
"""
import json, re, subprocess, sys
from pathlib import Path
import requests

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "dialogo" / "ferramentas"))
import vozes  # noqa: E402

API = "https://api.elevenlabs.io/v1"
AJ = {"stability": 0.4, "similarity_boost": 0.8, "style": 0.4, "use_speaker_boost": True, "speed": 1.0}


def na_conta(k, vid):
    return requests.get(f"{API}/voices/{vid}", headers={"xi-api-key": k}, timeout=60).status_code == 200


def adicionar(k, vid, nome):
    r = requests.get(f"{API}/shared-voices", headers={"xi-api-key": k}, params={"search": nome, "page_size": 50}, timeout=60)
    dono = next((v["public_owner_id"] for v in r.json().get("voices", []) if v["voice_id"] == vid), None)
    if not dono:
        return False
    return requests.post(f"{API}/voices/add/{dono}/{vid}", headers={"xi-api-key": k}, json={"new_name": nome}, timeout=60).ok


def medir(arq: Path) -> dict:
    wav = arq.with_suffix(".m.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-ac", "1", "-ar", "44100", str(wav)], check=True)
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", str(wav), "-af", "astats=metadata=0:measure_overall=Noise_floor+RMS_level",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    piso = float(re.findall(r"Noise floor dB:\s*(-?[\d.]+|-inf)", out)[-1].replace("-inf", "-120"))
    rms = float(re.findall(r"RMS level dB:\s*(-?[\d.]+)", out)[-1])
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", str(wav), "-af",
                          "aspectralstats=measure=rolloff+flatness,ametadata=print:file=-", "-f", "null", "-"],
                         capture_output=True, text=True).stdout
    roll = [float(x) for x in re.findall(r"rolloff=([\d.]+)", out)]
    flat = [float(x) for x in re.findall(r"flatness=([\d.]+)", out)]
    wav.unlink(missing_ok=True)
    roll.sort()
    return {"piso_db": round(piso, 1), "rms_db": round(rms, 1),
            "banda_hz": round(roll[int(len(roll) * 0.9)] if roll else 0), "planicidade": round(sum(flat) / max(1, len(flat)), 4)}


def main():
    pasta = Path(sys.argv[1]); pasta.mkdir(parents=True, exist_ok=True)
    fala = sys.argv[2]
    itens = [a.split(":", 2) for a in sys.argv[3:]]
    k, rg = vozes.chave(), vozes.regras()
    res, adicionadas = [], []
    for tipo, vid, nome in itens:
        arq = pasta / f"{tipo}_{re.sub(r'[^A-Za-z0-9]+', '_', nome)}.mp3"
        if not arq.exists():
            if not na_conta(k, vid):
                if not adicionar(k, vid, nome):
                    print(f"  (não achei {nome} na biblioteca)"); continue
                adicionadas.append(vid)
            audio, _ = vozes.tts(vozes.falado(fala, rg), {"voice_id": vid, "ajustes": AJ}, k)
            arq.write_bytes(audio)
        m = medir(arq)
        res.append({"tipo": tipo, "id": vid, "nome": nome, "arquivo": arq.name, **m})
        print(f"  {tipo:4s} {nome:34s} piso {m['piso_db']:7.1f} dB  banda {m['banda_hz']:6d} Hz  planicidade {m['planicidade']}")
    for vid in adicionadas:  # o teste não deixa vozes na conta; a escolhida é adicionada de novo depois
        requests.delete(f"{API}/voices/{vid}", headers={"xi-api-key": k}, timeout=60)
    (pasta / "medicao.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
