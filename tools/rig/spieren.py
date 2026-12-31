"""Voegt per spiergroep een zachte bolling als vormsleutel toe aan de huid en haar lichtere standen.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/spieren.py -- UIT.blend GANGPROFIEL
De spier ligt ergens onder de huid, dus van opzij gezien telt alleen de plek in het zijvlak. Een spier houdt zijn volume: de buik komt omhoog, de rand en de uiteinden zakken iets in. Het is een benadering van wat er onder de huid gebeurt, geen simulatie. De waarde per beeld komt uit gAct van gang_kern.py.
"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]


def main():
    uit, prof = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof)
    for naam in ("huid", "huid_licht1", "huid_licht2"):
        o = bpy.data.objects[naam]; d = o.data; n = len(d.vertices); V = np.empty(n * 3, np.float32); d.shape_keys.reference_key.data.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); N = np.empty(n * 3, np.float32); d.vertices.foreach_get("normal", N); N = N.reshape(-1, 3).astype(float)
        E = np.empty(len(d.edges) * 2, np.int32); d.edges.foreach_get("vertices", E); E = E.reshape(-1, 2); tel = np.bincount(E.ravel(), minlength=n)[:, None]
        for _ in range({"huid": 24, "huid_licht1": 8, "huid_licht2": 4}[naam]): S = np.zeros_like(N); np.add.at(S, E[:, 0], N[E[:, 1]]); np.add.at(S, E[:, 1], N[E[:, 0]]); N = (N + S) / (tel + 1)          # richting zonder plooien en poriën
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        for (w, k), (a, b, r, dik, _) in P.SPIEREN.items():
            for z in "LR":
                m = np.array([1, 1 if z == "R" else -1, 1.]); a_, b_ = np.array(a) * m, np.array(b) * m; l = b_ - a_; t = ((V - a_) @ l) / (l @ l); q = V - a_ - np.clip(t, 0, 1)[:, None] * l; q[:, 1] *= .12; u = np.linalg.norm(q, axis=1) / r; langs = np.clip(1 - np.abs(t - .5) * 1.1, 0, 1); buitenkant = np.clip((N[:, 1] * m[1] + .35) / .6, 0, 1)
                vorm = np.where(u < 1.7, np.cos(np.minimum(u, 1) * np.pi / 2) ** 2 * langs - .22 * np.exp(-((u - 1.15) / .28) ** 2) * langs, 0) * buitenkant; D = N * (vorm * dik)[:, None]; D[np.abs(vorm) < .01] = 0; s = o.shape_key_add(name=f"spier_{k}_{w}_{z}", from_mix=False); s.data.foreach_set("co", (V + D).astype(np.float32).ravel()); s.slider_max = 1.5; s.value = 0
                if naam == "huid": print("SPIER", w, k, z, "punten", int((np.abs(vorm) > .01).sum()), "hoogste mm", round(float(vorm.max() * dik * 1e3), 1), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


main()
