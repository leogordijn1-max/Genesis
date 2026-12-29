"""Mammoet: v012 openen, vacht toevoegen, als nieuwe versie bewaren.

blender -b models/local/mammoth-v012.blend --python-exit-code 1 -P tools/vacht/bouw_mammoet.py -- UIT.blend [profiel]
profiel = mammoet (v013, standaard) of mammoet_v014
"""
import sys, time
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import groom, restanten, importlib

arg = sys.argv[sys.argv.index("--") + 1:]; uit = Path(arg[0]).resolve(); mam = importlib.import_module("profielen." + (arg[1] if len(arg) > 1 else "mammoet"))
if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al; kies een nieuwe versie")
huid = bpy.data.objects["huid"]; n = len(huid.data.vertices); d = np.load(Path(__file__).resolve().parents[2] / "cache/3b/lijf.npz")
f = (1 - np.clip(d["lidrand"] * 1.5, 0, 1)) * (1 - np.clip(d["zool"] * 1.5, 0, 1)) * (1 - np.clip(d["kas"] * 1.2, 0, 1)); mi = np.empty(len(huid.data.polygons), np.int32); huid.data.polygons.foreach_get("material_index", mi); lv = np.empty(len(huid.data.loops), np.int32); huid.data.loops.foreach_get("vertex_index", lv); f[lv.reshape(-1, 4)[mi == 1]] = 0
V = np.empty(n * 3); huid.data.shape_keys.reference_key.data.foreach_get("co", V); V = V.reshape(-1, 3)


def bijmesh(o): m = o.data; v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], [tuple(p.vertices) for p in m.polygons]


N = groom.net(huid)[2]; from mathutils.kdtree import KDTree         # geen haar op de nagels
for o in bpy.data.objects:
    if o.name.startswith("nagels"):
        v = bijmesh(o)[0]; k = KDTree(len(v)); [k.insert(x, i) for i, x in enumerate(v)]; k.balance(); laag = np.flatnonzero(V[:, 2] < .2); a = np.array([k.find(V[i])[2] for i in laag]); f[laag] *= np.clip((a - .004) / .006, 0, 1)
restanten.ivoor(getattr(mam, "IVOORSLIJTAGE", 0.)); [restanten.tandpunt(s) for s in "LR"]; [restanten.wimpers(s) for s in "LR"]
groom.maak(huid, mam, [bijmesh(bpy.data.objects["slagtand." + s]) for s in "LR"], f)
if getattr(mam, "WEERGAVE", False): import weergave; weergave.bouw(bpy.context.scene)
bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("KLAAR", uit.name, round(uit.stat().st_size / 1e6), "MB")
