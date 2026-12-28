"""Controleert of huiddetail vast zit aan de huid: de patrooncoördinaten moeten in elke houding gelijk blijven. Meet ook hoeveel de huid rekt.

blender -b VARIANT.blend --python-exit-code 1 -P tools/huidstudie/beweging.py -- UIT.json
"""
import json, sys
from pathlib import Path
import bpy, numpy as np

o = bpy.data.objects["huid"]; o.modifiers["fijn"].show_viewport = False; K = o.data.shape_keys.key_blocks; r = {}


def lees(stand):
    for k in K[1:]: k.value = float(k.name == stand)
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); n = len(m.vertices); V = np.empty(n * 3, np.float32); m.vertices.foreach_get("co", V); A = np.empty(n * 3, np.float32); m.attributes["rust"].data.foreach_get("vector", A); U = np.empty(len(m.loops) * 2, np.float32); m.uv_layers["KopUV"].data.foreach_get("uv", U); E = np.empty(len(m.edges) * 2, np.int32); m.edges.foreach_get("vertices", E); e.to_mesh_clear(); return V.reshape(-1, 3).copy(), A.copy(), U.copy(), E.reshape(-1, 2).copy()


V0, A0, U0, E = lees("rust"); l0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1)
for s in ("slurf", "oog"):
    V, A, U, _ = lees(s); d = np.linalg.norm(V - V0, axis=1); z = (d[E].min(1) > .001) & (l0 > 5e-4); q = np.linalg.norm(V[E[z, 0]] - V[E[z, 1]], axis=1) / l0[z]
    r[s] = dict(bewogen_punten=int((d > .001).sum()), verst_mm=round(float(d.max() * 1000)), patroon_verschoven_mm=float(np.abs(A - A0).max() * 1000), uv_verschoven=float(np.abs(U - U0).max()), rek_p01_p50_p99=np.round(np.percentile(q, [1, 50, 99]), 2).tolist())
print("BEWEGING", json.dumps(r)); Path(sys.argv[sys.argv.index("--") + 1]).write_text(json.dumps(r, indent=1))
