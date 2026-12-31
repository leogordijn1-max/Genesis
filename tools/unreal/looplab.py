"""Lopen in Unreal.

python tools/unreal/looplab.py gelijk SIMMAP [01 02 ...] [simfps=60]      vergelijkt de Control Rig beeld voor beeld met Python (zonder beeld, zonder videokaart)
python tools/unreal/looplab.py film UIT.mp4 LIJST.json [breed=1280] [fps=30] [vacht=400000|geen]     LIJST: [{"proef": "06_normaal", "van": 0, "tot": 6, "beeld": "zij", "tekst": "...", "vacht": false}]
python tools/unreal/looplab.py speel                                      zelf spelen; toetsen staan in loop_speel.py en in beeld
python tools/unreal/looplab.py speel_genesis                              de levende mammoet in de leefwereld (speel_genesis.cmd); toetsen staan in leef_speel.py
python tools/unreal/looplab.py meet UIT.json [label=x] [duur=9]           beeldtijd en geheugen

wereld=loop (fase 8B, standaard), wereld=proeven (het levende dier in dezelfde testwereld) of wereld=leef (de leefwereld)
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "rig"), str(H.parent / "rig/profielen")]; import unreal as U, gpuwacht, proeven_gang as PM
LEVEL = "/Game/Genesis/Lab/L_MammothLocomotionLab"; PROFIEL = H / "profielen/mammoet.json"; WERELD = dict(loop={}, proeven=dict(naam="MammoetLeeft", level="/Game/Genesis/Lab/L_GenesisProeven", gang="mammoet_leeft"), leef=dict(naam="MammoetLeeft", level="/Game/Genesis/Lab/L_GenesisLevend", gang="mammoet_leeft", terrein="leefwereld", wereldmap="/Game/Genesis/LeefWereld"))
GEGEVENS = Path(os.environ.get("GENESIS_SLURF", H.parents[1] / "cache/8a5/slurf.json"))


def spel(soort, uit, opties=(), wacht=300, breed=1280, bij_start=None, **O):
    shutil.rmtree(uit, ignore_errors=True); uit.mkdir(parents=True); P = json.loads(PROFIEL.read_text(encoding="utf8")); S = P["kwaliteit"][O.pop("kwaliteit", "ULTRA")]["opdrachten"] + O.pop("extra", []); gpuwacht.verbied(S); j = uit / "opdracht.json"; O = {**WERELD[O.pop("wereld", "loop")], **O}
    D = dict(soort=soort, spel="loop", naam="MammoetLoop", rigbron="/Game/Genesis/MammoetRig", profiel=str(PROFIEL.resolve()), gegevens=str(GEGEVENS.resolve()), uit=str(uit.resolve()), level=LEVEL, rig=True, viewerlicht=True, reeks=[], opdrachten=S + ([] if soort in ("speel", "leef_speel") else ["DisableAllScreenMessages"])); D.update(O); j.write_text(json.dumps(D), encoding="utf8")
    p = subprocess.Popen([str(U.BIN / "UnrealEditor.exe"), str(U.PROJECT), D["level"], "-game", "-EnablePython", "-windowed", f"-ResX={breed}", f"-ResY={breed * 9 // 16}", "-ForceRes", "-NoSound", "-nosplash", "-unattended", f"-ExecCmds=py {(H / 'loop_spel.py').as_posix()}", f"-abslog={uit / 'spel.log'}", *opties], env={**os.environ, "GENESIS_BEELD": str(j)})
    bij_start and bij_start(p)
    try: p.wait(wacht)
    except subprocess.TimeoutExpired: p.kill(); print("TE LANG, gestopt")
    if (uit / "beeld.fout").is_file(): sys.exit((uit / "beeld.fout").read_text(encoding="utf8"))


def gelijk(sim, *k):
    o = dict(q.split("=") for q in k if "=" in q); kies = [q for q in k if "=" not in q]; fps = int(o.get("simfps", 60)); n = [k for k in PM.P if not kies or any(k.startswith(q) for q in kies)]; uit = U.UIT / f"loop_gelijk{fps}{o.get('deel', '')}"; t = time.time(); spel("gelijk", uit, ["-nullrhi", "-BENCHMARK", f"-FPS={fps}"], 900, lijst=[dict(proef=q) for q in n], simfps=fps, wereld=o.get("wereld", "loop")); R = json.loads((uit / "gelijk.json").read_text()); print(round(time.time() - t), "s"); A = {}
    for q in n:
        Z = np.load(Path(sim) / f"{q}.npz"); b = [r for r in R[q] if r["t"] > -1e-6]; f = np.clip(np.round([r["t"] * 60 for r in b]).astype(int), 0, len(Z["VP"]) - 1); i = {str(x): j for j, x in enumerate(Z["botten"])}; d = lambda a, c: np.linalg.norm(np.array(a, float) - c, axis=-1) * 1e3
        s = lambda e: [round(float(np.median(e)), 1), round(float(np.quantile(e, .99)), 1), round(float(e.max()), 1)]; L = np.array([r["los"] for r in b]) > 0; P = np.array([r["VP"] for r in b]); st = ~L[1:] & ~L[:-1]; A[q] = dict(voet_mm=s(d(P, Z["VP"][f])), bekken_mm=s(d([r["RP"] for r in b], Z["T"][f][:, i["bekken"], :3, 3])), kop_mm=s(d([r["K"] for r in b], Z["T"][f][:, i["kop"], :3, 3])), punt_mm=s(d([r["P"] for r in b], Z["P"][f][:, -1])) if "P" in Z else None, schuif_mm=round(float((np.linalg.norm(np.diff(P, axis=0), axis=2) * st).max() * 1e3), 3)); print(q, json.dumps(A[q]))
    (uit / "verschil.json").write_text(json.dumps(A, indent=1), encoding="utf8")


def speel(*k):
    uit = U.UIT / "loop_speel"; toets = "toets" in k
    with gpuwacht.Wacht(): spel("speel", uit, ["-FPS=60", "-BENCHMARK"] if toets else [], 150 if toets else 6 * 3600, 1920, vacht="400000", toets=toets)


def speel_genesis(*k):
    uit = U.UIT / "leef_speel"; toets = "toets" in k
    with gpuwacht.Wacht(): spel("leef_speel", uit, ["-FPS=60", "-BENCHMARK"] if toets else [], 200 if toets else 6 * 3600, 1920, vacht="400000", toets=toets, wereld="leef")


def vakken(uit, L, log):
    """Scenes met hetzelfde kenmerk `vak` (steeds drie: A, B, C) samen in een beeld: linksboven A, rechtsboven B, linksonder C, rechtsonder de poten van C op ware grootte."""
    import OpenImageIO as oi, numpy as np
    halve = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).mean((1, 3)); pad = lambda n: next(uit.glob(n + "*.png")); lees = lambda n: oi.ImageBuf(str(pad(n))).get_pixels(oi.UINT8)[:, :, :3].astype(np.float32); per = [[r for r in log if r[1] == i] for i in range(len(L))]; nieuw, Q, i = [], [], 0
    while i < len(L):
        if not L[i].get("vak"): nieuw += [[r[0], len(Q), r[2]] for r in per[i]]; Q.append(L[i]); i += 1; continue
        for a, b, c in zip(*per[i:i + 3]):
            A, B_, C_ = (lees(r[0]) for r in (a, b, c)); h, w = A.shape[:2]; y = int(h * .46); x = w // 4; u = np.concatenate([np.concatenate([halve(A), halve(B_)], 1), np.concatenate([halve(C_), C_[y:y + h // 2, x:x + w // 2]], 1)], 0); u[h // 2 - 1:h // 2 + 1] = 235; u[:, w // 2 - 1:w // 2 + 1] = 235
            f = oi.ImageBuf(oi.ImageSpec(w, h, 3, oi.UINT8)); f.set_pixels(oi.ROI(0, w, 0, h, 0, 1, 0, 3), np.clip(u + .5, 0, 255).astype(np.uint8)); f.write(str(pad(a[0]))); [pad(r[0]).unlink() for r in (b, c)]; nieuw.append([a[0], len(Q), a[2]])
        [p.unlink() for k in range(3) for r in per[i + k] for p in uit.glob(r[0] + "*.png") if r[0] not in {z[0] for z in nieuw}]; Q.append(L[i]); i += 3
    return Q, nieuw


def film(mp4, lijst, *k):
    k = dict(q.split("=", 1) for q in k); fps = int(k.get("fps", 30)); L = json.loads(Path(lijst).read_text(encoding="utf8")); L = [dict(dict(tekst=PM.P[q["proef"]]["tekst"], van=0, tot=PM.P[q["proef"]]["duur"]) if "proef" in q else dict(tekst="", van=0), **q) for q in L]; n = sum(int(round((q["tot"] - q["van"]) * fps * q.get("traag", 1))) for q in L); uit = U.UIT / ("loop_film_" + Path(mp4).stem); t = time.time()
    with gpuwacht.Wacht(): spel("film", uit, ["-BENCHMARK", "-FPS=60"], 180 + n * 1.2 + 20 * len(L), int(k.get("breed", 1280)), fps=fps, vacht=k.get("vacht", "400000") if k.get("vacht") != "geen" else None, lijst=L, wereld=k.get("wereld", "loop"), soort_film=k.get("soort", ""), extra=[q for q in k.get("extra", "").split(";") if q])
    er = len(list(uit.glob("b*.png"))); print(f"{er}/{n} beelden in {time.time() - t:.0f}s"); log = json.loads((uit / "film.json").read_text())
    if any(q.get("vak") for q in L): L, log = vakken(uit, L, log)
    for i, q in enumerate(L): q["van"], q["tot"] = 0, sum(1 for r in log if r[1] == i) / fps
    L2 = uit / "lijst.json"; L2.write_text(json.dumps(L), encoding="utf8"); Path(mp4).parent.mkdir(parents=True, exist_ok=True); Path(mp4).unlink(missing_ok=True); blender = os.environ.get("BLENDER") or str(sorted(Path("C:/Program Files/Blender Foundation").glob("*/blender.exe"))[-1]); r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(H / "rig_film.py"), "--", str(mp4), str(uit), str(L2), str(fps)], capture_output=True, text=True, errors="replace"); print(mp4, Path(mp4).stat().st_size // 1024 if Path(mp4).is_file() else r.stdout[-900:] + r.stderr[-900:], "kB")


def meet(*k): import loop_meting; loop_meting.meet(*k)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 1 or a[0] not in ("gelijk", "film", "speel", "speel_genesis", "meet"): raise SystemExit(__doc__)
    globals()[a[0]](*a[1:])
