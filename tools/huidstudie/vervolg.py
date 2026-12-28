"""Maakt de resterende eindrenders van fase 3A, een voor een. Slaat over wat al klaar is, dus na een onderbreking gewoon opnieuw starten.

blender -b --factory-startup --python-exit-code 1 -P tools/huidstudie/vervolg.py -- [--lijst] [--apparaat optix|cuda|cpu] [--uit renders/fase3a] [--tijdmeting] [--proef] [--alleen macro]

--lijst       toon alleen wat klaar is en wat nog moet
--tijdmeting  maak daarna de 12 materiaalbeelden opnieuw in renders/fase3a-tijd, zodat A, B en C op hetzelfde apparaat gemeten zijn
--proef       een klein beeld van C in renders/fase3a-proef, om het apparaat te testen
--alleen      alleen beelden met dit woord in de naam, bijvoorbeeld macro
"""
import argparse, json, subprocess, sys, threading, time
from pathlib import Path
import bpy

W = Path(__file__).resolve().parents[2]; M = W / "models/local"; HIER = Path(__file__).resolve().parent
p = argparse.ArgumentParser(); p.add_argument("--lijst", action="store_true"); p.add_argument("--apparaat", default="optix", choices=("optix", "cuda", "cpu")); p.add_argument("--uit", default="renders/fase3a"); p.add_argument("--tijdmeting", action="store_true"); p.add_argument("--proef", action="store_true"); p.add_argument("--alleen", default="")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

# (hoek, stand, klei, samples); zelfde volgorde en instellingen als de beelden die al klaar zijn
MAT = [(h, "", False, 40) for h in ("slurf", "oog", "kop", "macro")]
REST = [("bocht", "slurf", False, 24), ("oog", "oog", False, 24)] + [(h, "", True, 24) for h in ("kop", "oog", "slurf", "macro")]
WERK = [(v, *b) for b in MAT + REST for v in "ABC"]


def naam(h, stand, klei): return h + ("_" + stand if stand else "") + ("_klei" if klei else "")


def klaar(uit, v, n):
    """Een beeld telt pas als het bestand er is en de meting erbij staat; die wordt als laatste geschreven."""
    js = uit / v / "meting.json"; f = uit / v / (n + ".png")
    return f.exists() and f.stat().st_size > 1000 and js.exists() and n in json.loads(js.read_text())


def vram(stop, top):
    while not stop.is_set():
        try: top[0] = max(top[0], int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.split()[0]))
        except (OSError, ValueError, IndexError, subprocess.TimeoutExpired): return
        stop.wait(1)


def maak(uit, v, h, stand, klei, samples, breed=960):
    n = naam(h, stand, klei); m = uit / v; stop = threading.Event(); top = [0]; d = threading.Thread(target=vram, args=(stop, top), daemon=True); d.start(); t0 = time.time()
    c = [bpy.app.binary_path, "-b", str(M / f"mammoth-v008-huid-{v}.blend"), "--python-exit-code", "1", "-P", str(HIER / "beeld.py"), "--", str(m), "--hoeken", h, "--breed", str(breed), "--pixel", "1.25", "--samples", str(samples), "--apparaat", a.apparaat] + (["--stand", stand] if stand else []) + (["--klei"] if klei else [])
    r = subprocess.run(c, capture_output=True, text=True, encoding="utf8", errors="replace"); stop.set(); d.join()
    if r.returncode or not klaar(uit, v, n): print((r.stdout + r.stderr)[-2500:]); sys.exit(f"FOUT bij {v}/{n}. Wat klaar is blijft bewaard; los de fout op en start opnieuw.")
    js = m / "meting.json"; T = json.loads(js.read_text()); T[n]["totaal_seconden"] = round(time.time() - t0, 1); T[n]["vram_piek_mb"] = top[0]; js.write_text(json.dumps(T, indent=1)); return T[n]


def reeks(uit, werk):
    werk = [w for w in werk if a.alleen in naam(*w[1:4])]
    todo = [w for w in werk if not klaar(uit, w[0], naam(*w[1:4]))]; print(f"VERVOLG {uit.name}: {len(werk) - len(todo)} klaar, {len(todo)} te doen", flush=True)
    if a.lijst:
        for w in werk: print("VERVOLG", "nog te doen" if w in todo else "klaar      ", w[0], naam(*w[1:4]), f"{w[4]} samples")
        return
    for i, w in enumerate(todo, 1): print(f"VERVOLG {i}/{len(todo)} {w[0]}/{naam(*w[1:4])}", maak(uit, *w), flush=True)


if bpy.app.version[:2] != (5, 3): sys.exit(f"FOUT: gebruik Blender 5.3 (dit is {bpy.app.version_string}); een andere versie kan andere beelden geven.")
mist = [f for f in ["huidkaart-v008.exr"] + [f"mammoth-v008-huid-{v}.blend" for v in "ABC"] if not (M / f).exists()]
if mist: sys.exit("FOUT: ontbreekt in models/local: " + ", ".join(mist))
if a.proef: print("VERVOLG proef", maak(W / "renders/fase3a-proef", "C", "oog", "", False, 4, 240)); sys.exit()
reeks((W / a.uit).resolve(), WERK)
if a.tijdmeting: reeks(W / "renders/fase3a-tijd", [(v, *b) for b in MAT for v in "ABC"])
print("VERVOLG KLAAR")
