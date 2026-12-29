"""Bouwt de mammoet en de winterwereld opnieuw op vanuit alleen de bestanden in Git, in een lege map, en vergelijkt met de bewaarde modellen.

python tools/genesis/herbouw.py maak DOELMAP [--van v005] [--tot steppe]    kopieert de repo (zonder genegeerde bestanden) en draait de keten
python tools/genesis/herbouw.py vergelijk DOELMAP                           legt de uitkomst naast models/local van deze repo
Uitkomst en tijden: DOELMAP/herbouw.json. Rekent veel; stappen draaien een voor een zodat het geheugen vrij blijft. Verandert niets in deze repo.
Uit te breiden voor een volgend wezen: maak een eigen lijst zoals KETEN.
"""
import json, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True; H = Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(H.parent)); sys.path.insert(0, str(H))
m = "models/local/"
# naam, bestand om te openen, script, argumenten (relatief aan de doelmap)
KETEN = [
    ("v005", None, "mammoet/bouw.py", [m + "mammoth-v005.blend", "--voxel", ".009"]),
    ("net", None, "retopo/retopo.py", [m + "mammoth-v005.blend", m + "basis.blend", "--lagen", "3"]),
    ("v006", m + "basis.blend", "retopo/huid.py", [m + "mammoth-v006-retopo.blend"]),
    ("diagnose1", m + "mammoth-v006-retopo.blend", "retopo/diagnose.py", ["cache/v006.npz", "--oud"]),
    ("herstel1", m + "mammoth-v006-retopo.blend", "retopo/herstel.py", ["cache/ronde1.blend", "--diagnose", "cache/v006.npz"]),
    ("diagnose2", "cache/ronde1.blend", "retopo/diagnose.py", ["cache/ronde1.npz"]),
    ("herstel2", "cache/ronde1.blend", "retopo/herstel.py", ["cache/ronde2.blend", "--ronde", "2", "--diagnose", "cache/ronde1.npz"]),
    ("v007", "cache/ronde2.blend", "retopo/uvherstel.py", [m + "mammoth-v007-retopo.blend"]),
    ("vervormtest", m + "mammoth-v007-retopo.blend", "retopo/vervorm.py", [m + "mammoth-v007-vervormtest.blend"]),
    ("basis", m + "mammoth-v007-vervormtest.blend", "huidstudie/basis.py", ["cache/basis.npz"]),
    ("velden", None, "huidstudie/velden.py", ["cache/basis.npz", "cache/velden.npz"]),
    ("gebieden", m + "mammoth-v007-retopo.blend", "dier/gebieden.py", ["cache/3b/gebieden.npz"]),
    ("lijfvelden", None, "dier/lijfvelden.py", ["cache/basis.npz", "cache/velden.npz", "cache/3b/gebieden.npz", "cache/3b/lijf.npz"]),
    ("huidkaarten", m + "mammoth-v007-retopo.blend", "dier/kaarten.py", ["cache/basis.npz", "cache/3b/lijf.npz", m + "huidkaart-v010"]),
    ("v012", m + "mammoth-v007-retopo.blend", "dier/bouw.py", [m + "mammoth-v012.blend", "cache/basis.npz", "cache/3b/lijf.npz", m + "huidkaart-v010"]),
    ("v014", m + "mammoth-v012.blend", "vacht/bouw_mammoet.py", [m + "mammoth-v014.blend", "mammoet_v014"]),
    ("houding", m + "mammoth-v014.blend", "mammoet/houding.py", [m + "mammoth-v014-houding.blend"]),
    ("stap", m + "mammoth-v014-houding.blend", "mammoet/stap.py", [m + "mammoth-v014-stap.blend"]),
    ("bak-vol", m + "mammoth-v014-stap.blend", "vacht/bak.py", [m + "mammoet-bak-vol.blend"]),
    ("bak-licht", m + "mammoth-v014-stap.blend", "vacht/bak.py", [m + "mammoet-bak-licht.blend", ".10", "2.8"]),
    ("winter-vol", None, "vacht/sneeuw.py", [m + "mammoet-bak-vol.blend", m + "mammoet-winter-vol.blend", "--sneeuw", ".85", "--warm=-1.93,-.53,2.5,.10"]),
    ("winter-licht", None, "vacht/sneeuw.py", [m + "mammoet-bak-licht.blend", m + "mammoet-winter-licht.blend", "--sneeuw", ".85", "--warm=-1.93,-.53,2.5,.10"]),
    ("steppe", None, "wereld/scene.py", [m + "steppe-v002.blend", "--profiel", "mammoetsteppe_winter", "--licht", "gezicht_zon", "--camera", "C", "--dier", m + "mammoet-winter-vol.blend", "--kijkdier", m + "mammoet-winter-licht.blend", "--fijn", ".012", "--breed", "1920", "--samples", "512", "--grens", ".009", "--ruw", ".2"])]
NAAST = ["mammoth-v005", "mammoth-v007-retopo", "mammoth-v012", "mammoth-v014", "mammoth-v014-stap", "mammoet-bak-vol", "mammoet-winter-licht", "steppe-v002"]


def maak(doel, van="", tot=""):
    import shutil, toets
    if not (doel / "tools").exists():
        if doel.exists() and any(doel.iterdir()): raise SystemExit("Doelmap is niet leeg")
        for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True, cwd=R, check=True).stdout.decode("utf8").split("\0"):
            if f and (R / f).is_file(): (doel / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(R / f, doel / f)
    for d in ("models/local", "cache/3b", "cache/wereld"): (doel / d).mkdir(parents=True, exist_ok=True)
    js = doel / "herbouw.json"; J = json.loads(js.read_text(encoding="utf8")) if js.exists() else {}; namen = [k[0] for k in KETEN]; a, b = namen.index(van) if van else 0, namen.index(tot) if tot else len(namen) - 1; bl = toets.blender()
    for naam, bron, scr, arg in KETEN[a:b + 1]:
        t = time.time(); r = subprocess.run([bl, "-b", *([str(doel / bron)] if bron else ["--factory-startup"]), "--python-exit-code", "1", "-P", str(doel / "tools" / scr), "--", *arg], capture_output=True, text=True, encoding="utf8", errors="replace", cwd=doel); (doel / f"cache/log-{naam}.txt").write_text(r.stdout + r.stderr, encoding="utf8"); J.setdefault("stappen", {})[naam] = dict(seconden=round(time.time() - t, 1), code=r.returncode); js.write_text(json.dumps(J, indent=1), encoding="utf8"); print(f"{naam:12} {J['stappen'][naam]['seconden']:7.1f} s", "goed" if not r.returncode else "FOUT", flush=True)
        if r.returncode: print("\n".join((r.stdout + r.stderr).splitlines()[-15:])); raise SystemExit(1)


def inhoud(pad):
    """Alle eigen meshpunten (met vormsleutels) en haren van een bestand, per naam."""
    import bpy, numpy as np
    bpy.ops.wm.open_mainfile(filepath=str(pad)); uit = {}
    for o in bpy.data.objects:
        if o.library or not o.data: continue
        if o.type == "MESH":
            n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); uit[o.name] = v.reshape(-1, 3)
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks: v = np.empty(n * 3, np.float32); k.data.foreach_get("co", v); uit[f"{o.name}/{k.name}"] = v.reshape(-1, 3)
        elif o.type == "CURVES" and len(o.data.points): v = np.empty(len(o.data.points) * 3, np.float32); o.data.attributes["position"].data.foreach_get("vector", v); uit[o.name] = v.reshape(-1, 3)
    return uit


def dichtst(A, B):
    """Grootste afstand in meters van een punt van B tot het dichtstbijzijnde punt van A. Alleen punten die op hun eigen nummer afwijken worden gezocht."""
    import numpy as np; from mathutils.kdtree import KDTree
    q = B[np.linalg.norm(A - B, axis=1) > 1e-5]; kd = KDTree(len(A)); [kd.insert(x, i) for i, x in enumerate(A.tolist())]; kd.balance(); return max((kd.find(x)[2] for x in q.tolist()), default=0.)


def naast(doel, naam):
    import numpy as np
    a, b = R / m / (naam + ".blend"), doel / m / (naam + ".blend")
    if not a.is_file() or not b.is_file(): print(f"VERGELIJK {naam}: overgeslagen, bestand ontbreekt"); return
    A, B = inhoud(a), inhoud(b); r = dict(onderdelen=len(A), ontbreekt=sorted(set(A) ^ set(B)), exact=0, andere_telling={}, afwijking_mm={})
    for k in set(A) & set(B):
        if A[k].shape != B[k].shape: r["andere_telling"][k] = [len(A[k]), len(B[k])]; continue
        if np.array_equal(A[k], B[k], equal_nan=True): r["exact"] += 1; continue
        d = np.linalg.norm(A[k] - B[k], axis=1); r["afwijking_mm"][k] = dict(mediaan=round(float(np.nanmedian(d)) * 1000, 4), p99=round(float(np.nanpercentile(d, 99)) * 1000, 4), max=round(float(np.nanmax(d)) * 1000, 3), boven_1mm=round(float((d > .001).mean()), 5))
        if np.nanmax(d) > .001 and len(d) < 3e6: r["afwijking_mm"][k]["vorm_max"] = round(max(dichtst(A[k], B[k]), dichtst(B[k], A[k])) * 1000, 4)      # los van de puntnummering
    print("VERGELIJK " + json.dumps({naam: r}), flush=True)


def vergelijk(doel):
    import toets
    js = doel / "herbouw.json"; J = json.loads(js.read_text(encoding="utf8"))
    for n in NAAST:
        c, t = toets.draai(__file__, "naast", doel, n); l = next((l for l in t.splitlines() if l.startswith("VERGELIJK {")), None); print(l or t[-400:], flush=True)
        if l: J.setdefault("vergelijking", {}).update(json.loads(l[10:]))
    js.write_text(json.dumps(J, indent=1), encoding="utf8")


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if len(a) < 2: raise SystemExit(__doc__)
    doel = Path(a[1]).resolve(); opt = {a[i][2:]: a[i + 1] for i in range(2, len(a) - 1) if a[i].startswith("--")}
    if a[0] == "maak": maak(doel, **opt)
    elif a[0] == "vergelijk": vergelijk(doel)
    elif a[0] == "naast": naast(doel, a[2])
    else: raise SystemExit(__doc__)


if __name__ == "__main__": main()
