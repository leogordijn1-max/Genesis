"""Haalt de huid van v007 op de fijnste laag op, in rust, met gebogen slurf en met gesloten oog. v007 zelf wordt niet aangepast.

blender -b models/local/mammoth-v007-vervormtest.blend --python-exit-code 1 -P tools/huidstudie/basis.py -- cache/basis.npz
"""
import sys
from pathlib import Path
import bpy, numpy as np

uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve(); sc = bpy.context.scene; o = bpy.data.objects["mammoet_huid"]; mr = o.modifiers["Multires"]; mr.show_viewport = True; mr.levels = mr.total_levels
D = {}
for naam, f in (("rust", 1), ("slurf", 10), ("oog", 20)):
    sc.frame_set(f); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", V); D["V_" + naam] = V.reshape(-1, 3)
    if f == 1:
        F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); D["F"] = F.reshape(-1, 4); U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", U); D["UV"] = U.reshape(-1, 4, 2); m = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", m); D["mat"] = m
        for k in ("holte", "deel_slurf", "deel_oor", "deel_ooglid", "deel_kas", "deel_mond", "lid_boven.L", "lid_boven.R", "lid_onder.L", "lid_onder.R", "vacht_dichtheid"):
            i = o.vertex_groups[k].index; g = np.zeros(n, np.float32)
            for v in me.vertices:
                for q in v.groups:
                    if q.group == i: g[v.index] = q.weight
            D["g_" + k] = g
arm = bpy.data.objects["testrig"]; b = [q for q in arm.data.bones if q.name.startswith("slurf.")]; D["as"] = np.array([arm.matrix_world @ q.head_local for q in b] + [arm.matrix_world @ b[-1].tail_local], np.float32)
for k in ("oog.L", "oog.R"): D[k] = np.array(bpy.data.objects[k].matrix_world.translation, np.float32)
np.savez(uit, **D); print("BASIS", len(D["F"]), "vlakken, slurf-as", np.round(D["as"], 2).tolist())
