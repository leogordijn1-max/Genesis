"""Bakt per proef de standen van alle vervormingsbotten (en vormsleutels), zodat de slurf los daarvan snel gesimuleerd kan worden.
blender -b RIG.blend --python-exit-code 1 -P tools/rig/slurf_lijf.py -- UIT.npz PROEFMODULE [fps=60]"""
import importlib, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF
uit, mod, *k = sys.argv[sys.argv.index("--") + 1:]; fps = int(k[0].split("=")[1]) if k else 60; PM = importlib.import_module(mod); r = PF.rig(); [setattr(o, "hide_viewport", True) for o in bpy.data.objects if o.type == "MESH" and o.name != "huid_licht2"]; L = bpy.data.objects["huid_licht2"]; L.hide_viewport = False; B = [b.name for b in r.data.bones if not b.name.startswith(("st_", "hlp_"))]; S = [q.name for q in L.data.shape_keys.key_blocks[1:]]; D = dict(botten=B, sleutels=S, fps=fps, rust=np.array([np.array(r.data.bones[b].matrix_local) for b in B]))
for n, rij in PM.PROEVEN.items():
    m, w = [], []
    for f in range(int(round(rij[-1][0] * fps)) + 1): PF.zet(r, PF.tussen(rij, f / fps)); m.append([np.array(r.pose.bones[b].matrix) for b in B]); q = L.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks; w.append([q[x].value for x in S])
    D["M_" + n], D["K_" + n] = np.array(m, np.float32), np.array(w, np.float32); print("LIJF", n, len(m), flush=True)
np.savez_compressed(uit, **D)
