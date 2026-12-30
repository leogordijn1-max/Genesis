"""Slurfproeven in Unreal.

python tools/unreal/slurflab.py gelijk SIMMAP [01 02 ...]                         vergelijkt de Control Rig beeld voor beeld met Python (zonder beeld, zonder videokaart)
python tools/unreal/slurflab.py film UIT.mp4 LIJST.json [breed=1280] [fps=30] [vacht=400000]      LIJST: [{"proef": "10_takje_pakken", "van": 0, "tot": 8, "beeld": "s_pak", "tekst": "...", "vacht": false}]
python tools/unreal/slurflab.py speel                                              zelf spelen; toetsen staan in slurf_speel.py en in beeld
python tools/unreal/slurflab.py meet UIT.json [label=x] [duur=9]                    beeldtijd en geheugen, met en zonder slurfbesturing, per stand en aantal dieren (in een venster van 1920x1080)
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig")]; import unreal as U, gpuwacht, proeven_slurf as PS
LEVEL = "/Game/Genesis/Lab/L_MammothTrunkLab"; PROFIEL = H / "profielen/mammoet.json"; GEGEVENS = Path(os.environ.get("GENESIS_SLURF", H.parents[1] / "cache/8a5/slurf.json"))


def spel(soort, uit, opties=(), wacht=300, breed=1280, bij_start=None, **O):
    """Start een eigen spelproces met slurf_spel.py en wacht tot het klaar is."""
    shutil.rmtree(uit, ignore_errors=True); uit.mkdir(parents=True); P = json.loads(PROFIEL.read_text(encoding="utf8")); S = P["kwaliteit"][O.pop("kwaliteit", "ULTRA")]["opdrachten"] + O.pop("extra", []); gpuwacht.verbied(S); j = uit / "opdracht.json"
    j.write_text(json.dumps(dict(soort=soort, naam="MammoetSlurf", rigbron="/Game/Genesis/MammoetRig", profiel=str(PROFIEL.resolve()), gegevens=str(GEGEVENS.resolve()), uit=str(uit.resolve()), level=LEVEL, rig=True, viewerlicht=True, reeks=[], opdrachten=S + (["DisableAllScreenMessages"] if soort != "speel" else []), **O)), encoding="utf8")
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), LEVEL, "-game", "-EnablePython", "-windowed", f"-ResX={breed}", f"-ResY={breed * 9 // 16}", "-ForceRes", "-NoSound", "-nosplash", "-unattended", f"-ExecCmds=py {(H / 'slurf_spel.py').as_posix()}", f"-abslog={uit / 'spel.log'}", *opties], env={**os.environ, "GENESIS_BEELD": str(j)})
    bij_start and bij_start(p)
    try: p.wait(wacht)
    except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    if (uit / "beeld.fout").is_file(): sys.exit((uit / "beeld.fout").read_text(encoding="utf8"))


def gelijk(sim, *kies):
    n = [k for k in PS.P if not kies or k[:2] in kies]; uit = U.UIT / "slurf_gelijk"; t = time.time(); spel("gelijk", uit, ["-nullrhi", "-BENCHMARK", "-FPS=60"], 600, lijst=[dict(proef=k) for k in n]); R = json.loads((uit / "gelijk.json").read_text()); print(round(time.time() - t), "s"); A = {}
    for k in n:
        S = np.load(Path(sim) / f"{k}.npz")["P"].astype(float); P = np.array([b["P"] for b in R[k]["beelden"]]); m = min(len(S), len(P)); d = np.linalg.norm(S[:m] - P[:m], axis=2) * 1e3; A[k] = dict(gemiddeld_mm=round(float(d.mean()), 2), p99_mm=round(float(np.quantile(d, .99)), 2), punt_max_mm=round(float(d[:, -1].max()), 2), t_max=round(float(d.max(1).argmax() / 60), 2), log=R[k]["log"]); print(k, json.dumps(A[k]))
    (uit / "verschil.json").write_text(json.dumps(A, indent=1), encoding="utf8")


def speel(*k):
    uit = U.UIT / "slurf_speel"; toets = "toets" in k
    with gpuwacht.Wacht(): spel("speel", uit, ["-FPS=60", "-BENCHMARK"] if toets else [], 120 if toets else 6 * 3600, 1920, vacht="400000", toets=toets)


REEKS = [("dicht-8A", "s_grijp", "uit", 1, "400000", 1), ("dicht-slurf", "s_grijp", "dichtbij", 1, "400000", 1), ("dicht-slurf-kaal", "s_grijp", "dichtbij", 1, "geen", 1), ("dicht-8A-kaal", "s_grijp", "uit", 1, "geen", 1), ("heel-8A", "r_schuin", "uit", 1, "400000", 1), ("heel-dichtbij", "r_schuin", "dichtbij", 1, "400000", 1), ("heel-midden", "r_schuin", "midden", 1, "400000", 1), ("heel-ver", "r_schuin", "ver", 1, "400000", 1),
         *[(f"kudde{n}-{r}", "r_schuin", r, n, "geen", 2) for n in (4, 8) for r in ("uit", "midden", "ver")], *[(f"vachtkudde3-{r}", "r_schuin", r, 3, "200000", 2) for r in ("uit", "midden")]]


def meet(doel, *k):
    import meting as M, dier_meting as DM; k = dict(q.split("=", 1) for q in k); lab = k.get("label", "slurf"); duur = float(k.get("duur", 9)); uit = U.UIT / "slurf_meet"; P = json.loads(PROFIEL.read_text(encoding="utf8")); vast = DM.VAST + [f"r.HairStrands.Voxelization.DensityScale.{q} {w}" for q, w in P["vacht"]["schaduwdichtheid"].items()]; R = [dict(naam=f"{lab}_{n}", beeld=b, rig=r, dieren=d, vacht=v, net=l, opdrachten=[]) for n, b, r, d, v, l in REEKS if not k.get("kies") or any(q in n for q in k["kies"].split(","))]; [q.unlink() for q in M.CSVMAP.glob(f"{lab}_*.csv*")]; G = []
    def start(p): G.append(M.Geheugen(p.pid)); G[0].start()
    with gpuwacht.Wacht(): spel("meet", uit, ["-NoVSync", "-ini:Engine:[/Script/Engine.Engine]:bSmoothFrameRate=False"], 90 + len(R) * (duur + 12), 1920, start, extra=vast, proef="18_samen", duur=duur, reeks_meting=R)
    G[0].p and G[0].p.kill(); rij = [dict(naam=q["naam"], rig=q["rig"], dieren=q["dieren"], vacht=q["vacht"], camera=q["beeld"], python_ms=q["python_ms"], **M.vat(q["dt"], M.lees_csv(q["naam"]), G[0].tussen(q["begin"], q["eind"]))) for q in json.loads((uit / "meet.json").read_text(encoding="utf8"))]; f = Path(doel); al = [r for r in (json.loads(f.read_text(encoding="utf8")) if f.is_file() else []) if r["naam"] not in {q["naam"] for q in rij}] + rij; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(al, indent=1), encoding="utf8")
    for r in rij: print(f"  {r['naam']:>28} fps {r['fps']:>6} laag {r['fps_1pct_laag']:>6} beeld {r['beeldtijd_ms']} gpu {r['gpu_ms']} spel {r['spel_ms']} teken {r['teken_ms']} python {r['python_ms']} vram {r['vram_mb']} ram {r['ram_mb']} hap {r['haperingen']}")


def film(mp4, lijst, *k):
    k = dict(q.split("=", 1) for q in k); fps = int(k.get("fps", 30)); A = {**PS.P, **PS.OUD}; L = json.loads(Path(lijst).read_text(encoding="utf8")); L = [dict(dict(tekst=A[q["proef"]]["tekst"], van=0, tot=A[q["proef"]]["duur"]), **q) for q in L]; n = sum(int(round((q["tot"] - q["van"]) * fps)) for q in L); uit = U.UIT / ("slurf_film_" + Path(mp4).stem); t = time.time()
    with gpuwacht.Wacht(): spel("film", uit, ["-BENCHMARK", "-FPS=60"], 120 + n * .9, int(k.get("breed", 1280)), fps=fps, vacht=k.get("vacht", "400000") if k.get("vacht") != "geen" else None, lijst=L)
    er = len(list(uit.glob("b*.png"))); print(f"{er}/{n} beelden in {time.time() - t:.0f}s"); L2 = uit / "lijst.json"; log = json.loads((uit / "film.json").read_text())
    for i, q in enumerate(L): q["van"], q["tot"] = 0, sum(1 for r in log if r[1] == i) / fps          # precies zoveel beelden per tekst als er gemaakt zijn
    L2.write_text(json.dumps(L), encoding="utf8"); Path(mp4).parent.mkdir(parents=True, exist_ok=True); Path(mp4).unlink(missing_ok=True); blender = os.environ.get("BLENDER") or str(sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"))[-1]); r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(H / "rig_film.py"), "--", str(mp4), str(uit), str(L2), str(fps)], capture_output=True, text=True, errors="replace"); print(mp4, Path(mp4).stat().st_size // 1024 if Path(mp4).is_file() else r.stdout[-900:] + r.stderr[-900:], "kB")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 1 or a[0] not in ("gelijk", "film", "speel", "meet"): raise SystemExit(__doc__)
    globals()[a[0]](*a[1:])
