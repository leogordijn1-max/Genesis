"""Haalt de lichaamsdelen van v007 op de fijnste laag op, plus de slagtanden. Aanvulling op cache/basis.npz.

blender -b models/local/mammoth-v007-retopo.blend --python-exit-code 1 -P tools/dier/gebieden.py -- cache/3b/gebieden.npz
"""
import sys
from pathlib import Path
import bpy, numpy as np

o = bpy.data.objects["mammoet_huid"]; mr = o.modifiers["Multires"]; mr.show_viewport = True; mr.levels = mr.total_levels; bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(me.vertices); D = {}
namen = ("deel_poot_voor", "deel_poot_achter", "deel_zool", "deel_staart", "vacht_lengte"); nr = {o.vertex_groups[k].index: k for k in namen}; W = {k: np.zeros(n, np.float32) for k in namen}
for v in me.vertices:
    for q in v.groups:
        if q.group in nr: W[nr[q.group]][v.index] = q.weight
for k in "LR":
    t = bpy.data.objects["slagtand." + k]; V = np.empty(len(t.data.vertices) * 3, np.float32); t.data.vertices.foreach_get("co", V); D["tand_" + k] = V.reshape(-1, 3)
np.savez(Path(sys.argv[sys.argv.index("--") + 1]).resolve(), **{"g_" + k: v for k, v in W.items()}, **D); print("GEBIEDEN", n, {k: int((v > .5).sum()) for k, v in W.items()})
