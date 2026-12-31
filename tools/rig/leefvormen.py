"""Voegt vormen voor adem en kauwen toe en maakt de spierbolling duidelijker.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/leefvormen.py -- UIT.blend GANGPROFIEL
Leest LEEFVORMEN = {naam: (hart (x, |y|, z), stralen, dikte in m)} en SPIERSTERK (maal de bestaande bolling) uit het profiel. Elke vorm is een zachte bolling langs een gladgestreken huidrichting, links en rechts tegelijk.
"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]


def main():
    uit, prof = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof)
    for naam in ("huid", "huid_licht1", "huid_licht2"):
        o = bpy.data.objects[naam]; d = o.data; n = len(d.vertices); a = np.empty(n * 3, np.float32); d.shape_keys.reference_key.data.foreach_get("co", a); V = a.reshape(-1, 3).astype(float); d.vertices.foreach_get("normal", a); N = a.reshape(-1, 3).astype(float); E = np.empty(len(d.edges) * 2, np.int32); d.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); tel = np.bincount(E.ravel(), minlength=n)[:, None]
        for _ in range({"huid": 32, "huid_licht1": 12, "huid_licht2": 6}[naam]): N = (N + np.stack([np.bincount(E[:, 0], N[E[:, 1], j], minlength=n) + np.bincount(E[:, 1], N[E[:, 0], j], minlength=n) for j in range(3)], 1)) / (tel + 1)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        for k in d.shape_keys.key_blocks:
            if k.name.startswith("spier_"): k.data.foreach_get("co", a); k.data.foreach_set("co", (V + (a.reshape(-1, 3) - V) * P.SPIERSTERK).astype(np.float32).ravel())
        for vorm, (hart, straal, dik) in P.LEEFVORMEN.items():
            q = np.stack([V[:, 0], np.abs(V[:, 1]), V[:, 2]], 1); u = np.linalg.norm((q - hart) / np.array(straal), axis=1); w = np.where(u < 1, np.cos(np.minimum(u, 1) * np.pi / 2) ** 2, 0); D = N * (w * dik)[:, None]; s = o.shape_key_add(name=vorm, from_mix=False); s.data.foreach_set("co", (V + D).astype(np.float32).ravel()); s.slider_min, s.slider_max, s.value = -1., 1.5, 0.
            naam == "huid" and print("VORM", vorm, "punten", int((w > .01).sum()), "hoogste mm", round(float(w.max() * dik * 1e3), 1), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


main()
