"""Eindcontrole van een voorbereide mammoet. Stopt met foutcode 1 als er iets niet klopt.

blender -b BESTAND.blend --python-exit-code 1 -P tools/retopo/controle_retopo.py -- [UIT.json]
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from vervorm import co, faces, volume


def dicht(me):
    F = faces(me); E = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); _, c = np.unique(E, axis=0, return_counts=True); return int((c == 1).sum()), int((c > 2).sum())


o = bpy.data.objects["mammoet_huid"]; me = o.data; fout = []; r = {}
def eis(ok, tekst):
    if not ok: fout.append(tekst)
eis(all(len(p.vertices) == 4 for p in me.polygons), "niet alleen vierkanten in de basis"); r["basis"] = dict(punten=len(me.vertices), vlakken=len(me.polygons)); r["open_ribben"], r["meervoudige_ribben"] = dicht(me); eis(r["open_ribben"] == 0 and r["meervoudige_ribben"] == 0, "basis niet gesloten")
val = np.bincount(np.array([e.vertices[:] for e in me.edges]).ravel(), minlength=len(me.vertices)); r["polen"] = {str(k): int((val == k).sum()) for k in np.unique(val) if k != 4}; eis(val.max() <= 6 and val.min() >= 3, "pool met te veel of te weinig ribben")
mr = o.modifiers["Multires"]; mr.levels = mr.total_levels; bpy.context.view_layer.update(); h = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V, F = co(h), faces(h)
r["fijnste_laag"] = dict(laag=mr.total_levels, vlakken=len(F)); eis(np.isfinite(V).all(), "ongeldige punten"); q = V[F]; r["volume_m3"] = round(volume(V, F), 3); eis(r["volume_m3"] > 0, "normalen naar binnen")
r["langste_ribbe_mm"] = round(float(np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max() * 1000), 1); eis(r["langste_ribbe_mm"] < 120, "uitschieter in de fijne laag"); r["laagste_punt_mm"] = round(float(V[:, 2].min() * 1000), 2); eis(abs(r["laagste_punt_mm"]) < 1, "voeten niet op de grond")
r["maten_m"] = dict(lengte_huid=round(float(np.ptp(V[:, 0])), 2), hoogte=round(float(V[:, 2].max()), 3)); r["naden"] = sum(e.use_seam for e in me.edges); eis("UVMap" in me.uv_layers, "geen UV"); r["groepen"] = [g.name for g in o.vertex_groups]; r["materialen"] = [m.name for m in me.materials]
for n in ("slagtand.L", "slagtand.R", "oog.L", "oog.R", "nagels_voor.L", "nagels_voor.R", "nagels_achter.L", "nagels_achter.R"): eis(n in bpy.data.objects and bpy.data.objects[n].data.uv_layers, "los deel of UV ontbreekt: " + n)
r["fouten"] = fout; print("CONTROLE", json.dumps(r)); a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if a: Path(a[0]).write_text(json.dumps(r, indent=1), encoding="utf8")
if fout: raise SystemExit(1)
