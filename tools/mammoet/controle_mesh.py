"""Meet het opgeslagen model: maten, grondcontact, gesloten huid, vrije ruimte rond slurf en slagtanden.

blender -b BESTAND.blend --python-exit-code 1 -P tools/mammoet/controle_mesh.py -- UIT.json"""
import json, sys
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
def punten(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
    M = np.array(o.matrix_world); return a @ M[:3, :3].T + M[:3, 3]
S = 3.2 / 451.5; huid = bpy.data.objects["huid"]; V = punten(huid)
bm = bmesh.new(); bm.from_mesh(huid.data); bvh = BVHTree.FromBMesh(bm)
open_, meer = sum(len(e.link_faces) == 1 for e in bm.edges), sum(len(e.link_faces) > 2 for e in bm.edges)
n4 = sum(len(f.verts) == 4 for f in bm.faces) / len(bm.faces); inhoud = bm.calc_volume()
schoft = V[(V[:, 0] > (490 - 600) * S) & (V[:, 0] < (560 - 600) * S), 2].max()
bek = V[(np.abs(V[:, 0] - (770 - 600) * S) < .1) & (np.abs(V[:, 1]) < .3), 2].max()
romp = V[(np.abs(V[:, 0] - (640 - 600) * S) < .15)]
buik = romp[:, 2].min()
r = dict(punten=len(V), vierhoeken=round(n4, 4), open_randen=open_, niet_manifold=meer, volume_m3=round(inhoud, 2),
         schoft_m=round(schoft, 3), kop_m=round(V[V[:, 0] < (400 - 600) * S, 2].max(), 3), bekken_ratio=round(bek / schoft, 3), buik_ratio=round(buik / schoft, 3),
         breedte_m=round(float(np.ptp(V[:, 1])), 3), laagste_punt_m=round(V[:, 2].min(), 4))
voor = V[:, 0] < (640 - 600) * S; laag = V[:, 2] < .012
for n, m in (("voet_voor", voor), ("voet_achter", ~voor)):
    for z, s in (("L", V[:, 1] < 0), ("R", V[:, 1] > 0)): r[n + "_" + z + "_contactpunten"] = int((m & s & laag).sum())
for z in "LR":
    T = punten(bpy.data.objects["slagtand." + z]); r["slagtand_%s_laagste_m" % z] = round(T[:, 2].min(), 3)
    # bij de kas (px 278-300) raken slurfbasis en ivoor elkaar natuurlijk, daarna moet er ruimte zijn
    vrij = T[T[:, 0] < (278 - 600) * S][::7]; buren = [bvh.find_nearest(p) for p in vrij]
    r["slagtand_%s_door_huid" % z] = int(sum((np.array(p) - np.array(b[0])) @ np.array(b[1]) < 0 for p, b in zip(vrij, buren)))
    r["slagtand_%s_afstand_tot_huid_m" % z] = round(min(b[3] for b in buren), 3)
fout = [k for k, ok in dict(schoft=abs(r["schoft_m"] - 3.2) < .02, gesloten=open_ == 0 and meer == 0, grond=abs(r["laagste_punt_m"]) < .005,
        voeten=all(v > 20 for k, v in r.items() if "contactpunten" in k), slagtand=min(r["slagtand_L_afstand_tot_huid_m"], r["slagtand_R_afstand_tot_huid_m"]) > .03 and r["slagtand_L_door_huid"] + r["slagtand_R_door_huid"] == 0).items() if not ok]
r["fouten"] = fout; Path(sys.argv[-1]).write_text(json.dumps(r, indent=2), encoding="utf8"); print("MATEN", json.dumps(r))
if fout: raise SystemExit("Controle faalt: %s" % fout)
