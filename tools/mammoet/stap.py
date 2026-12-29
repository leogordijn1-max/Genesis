"""Rustige pas, als extra vormsleutel 'stap' boven op 'houding'. Vier voeten vlak op de grond, met een duidelijke paslengte.

blender -b models/local/mammoth-v014-houding.blend --python-exit-code 1 -P tools/mammoet/stap.py -- models/local/mammoth-v014-stap.blend

'rust' en 'houding' blijven exact gelijk. Alleen de waarden wisselen: houding 0, stap 1.
"""
import sys
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import houding as H

H.KOP = dict(draai=9., knik=-1.5, kantel=2.)
H.SLURF_OPZIJ = ((1.85, 1.35, -7.), (1.35, .78, 13.)); H.SLURF_VOOR = ((1.85, 1.40, 9.), (1.25, .78, 26.))      # slurf zwaait iets naar voren mee
H.ROMP = np.array([-.10, -.035, -.022])
H.POTEN = (((-1.42, -.30), 1, -.36), ((-1.42, -.30), -1, .30), ((.70, 1.80), -1, -.26), ((.70, 1.80), 1, .38))      # rechtsvoor en linksachter naar voren, de andere twee duwen af

uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    n = len(o.data.vertices); v = np.empty(n * 3); o.data.shape_keys.reference_key.data.foreach_get("co", v); M = np.array(o.matrix_world); W = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    Q = H.warp(W, not o.name.startswith("slagtand")); s = o.shape_key_add(name="stap", from_mix=False); s.data.foreach_set("co", ((Q - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T).astype(np.float32).ravel()); s.value = 1.; o.data.shape_keys.key_blocks["houding"].value = 0.
    if o.name == "huid":
        for naam, m in (("LV", (W[:, 0] < 0) & (W[:, 0] > -1.6) & (W[:, 1] < 0)), ("RV", (W[:, 0] < 0) & (W[:, 0] > -1.6) & (W[:, 1] > 0)), ("LA", (W[:, 0] > 0) & (W[:, 1] < 0)), ("RA", (W[:, 0] > 0) & (W[:, 1] > 0))):
            q = Q[m & (W[:, 2] < .05)]; print("VOET", naam, "midden", q.mean(0).round(3), "maat", np.ptp(q, axis=0).round(3), "laagste", q[:, 2].min().round(4))
        q = Q[W[:, 0] < -1.95]; i = q[:, 2].argmin(); print("SLURF laagste punt", q[i].round(3))
bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("KLAAR", uit.name)
