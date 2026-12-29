"""Meet het contact tussen dier en grond in een bewaard wereldbestand.

blender -b WERELD.blend --python-exit-code 1 -P tools/wereld/controle.py -- UIT.json
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
D = bpy.data; o = D.objects["terrein"]; me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); h = next(q for q in D.objects if q.name == "huid"); s = np.empty(len(h.data.vertices) * 3, np.float32); h.data.vertices.foreach_get("co", s); M = np.array(h.matrix_world); s = s.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
bij = (np.abs(v[:, 0]) < 4.5) & (np.abs(v[:, 1]) < 2.2); q = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", q); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); to = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", to); F = q[st[to == 4][:, None] + np.arange(4)]; F = F[bij[F].all(1)]; u, F = np.unique(F, return_inverse=True); B = BVHTree.FromPolygons(v[u].tolist(), F.reshape(-1, 4).tolist())
def grond(p): r = B.ray_cast((float(p[0]), float(p[1]), 3.), (0, 0, -1)); return r[0].z if r[0] else np.nan
U = {}
for naam, m in (("linksvoor", (s[:, 0] < 0) & (s[:, 0] > -1.05) & (s[:, 1] < 0)), ("rechtsvoor", (s[:, 0] < -.75) & (s[:, 0] > -1.8) & (s[:, 1] > .1)), ("linksachter", (s[:, 0] > .5) & (s[:, 1] < 0)), ("rechtsachter", (s[:, 0] > 1.1) & (s[:, 1] > 0))):
    p = s[m & (s[:, 2] < .012)]; p = p[::max(1, len(p) // 400)]; d = np.array([grond(x) for x in p]) - p[:, 2]; mid = p[:, :2].mean(0); a = np.linspace(0, 6.283, 48, False); rand = np.array([grond(mid + .47 * np.array([np.cos(x), np.sin(x)])) for x in a]); U[naam] = dict(zoolpunten=len(p), zweeft_max_mm=round(float(np.nanmax(-d)) * 1000, 1), sneeuw_boven_zool_mediaan_mm=round(float(np.nanmedian(d)) * 1000, 1), rand_boven_zool_mm=[round(float(np.nanmin(rand)) * 1000), round(float(np.nanmax(rand)) * 1000)])
p = s[(s[:, 0] < -2.3) & (s[:, 2] < .6)]; p = p[::max(1, len(p) // 1500)]; d = np.array([grond(x) for x in p]); U["slurf"] = dict(kleinste_afstand_tot_sneeuw_mm=round(float(np.nanmin(p[:, 2] - d)) * 1000)); print("CONTACT", json.dumps(U, indent=1)); Path(sys.argv[sys.argv.index("--") + 1]).write_text(json.dumps(U, indent=1))
