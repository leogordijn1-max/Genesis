"""Meet de vacht op de werkvensterdichtheid: kruisingen met huid, tanden, ogen en grond, en of de wortels vastzitten bij beweging. Slaat niets op in het bestand.

blender -b MODEL.blend --python-exit-code 1 -P tools/vacht/controle_vacht.py -- UIT.json
"""
import json, sys
from pathlib import Path
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); import groom

D = bpy.data.objects; huid = D["huid"]; V, F, N, _ = groom.net(huid); R = {}; lagen = [o for o in D if o.name.startswith("vacht_")]


def stand():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = huid.evaluated_get(dg).data; S = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", S); S = S.reshape(-1, 3).astype(float); H = {}
    for o in lagen:
        e = o.evaluated_get(dg); c = e.data; k = c.attributes["position"].data; a = np.empty(len(k) * 3, np.float32); k.foreach_get("vector", a); n = len(c.curves); H[o.name[6:]] = a.reshape(n, -1, 3).astype(float) if n else np.zeros((0, 2, 3)); w = [q.message for q in e.modifiers[0].node_warnings]
        if w: R.setdefault("waarschuwingen", {})[o.name] = w
    return S, H


def boom(v): return BVHTree.FromPolygons(v.tolist(), F.tolist())


def binnen(b, P, ver=.4):
    d = np.zeros(len(P))
    for i, p in enumerate(P):
        q, n, _, a = b.find_nearest(p, ver)
        if q is not None: d[i] = a if (p - np.array(q)) @ np.array(n) < 0 else -a
    return d


def houding(w):
    for o in D:
        if o.type == "MESH" and o.data.shape_keys and "houding" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["houding"].value = w


pose = "houding" in huid.data.shape_keys.key_blocks; houding(0.); S0, H0 = stand(); b0 = boom(S0); 

def kruisingen(H, b, vorm):
    r = np.random.default_rng(3); tand = []; ogen = []; U = {}
    def lees(o, naam): m = o.data; k = m.shape_keys; bron = k.key_blocks[naam].data if k and naam in k.key_blocks else m.vertices; v = np.empty(len(m.vertices) * 3); bron.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    for k in "LR": o = D["slagtand." + k]; tand.append(BVHTree.FromPolygons(lees(o, vorm).tolist(), [tuple(p.vertices) for p in o.data.polygons])); v = lees(D["oog." + k], vorm); ogen.append((v.min(0) + v.max(0)) / 2)
    for k, X in H.items(): U[k] = kruis(X, b, tand, ogen, r)
    return U


def kruis(X, b, tand, ogen, r):
    h = X[r.choice(len(X), min(3000, len(X)), replace=False)]; P = h[:, 2:].reshape(-1, 3); d = binnen(b, P); lt = np.zeros(len(P)); oog = np.min([np.linalg.norm(P - c, axis=1) for c in ogen], 0)
    for t in tand: lt = np.maximum(lt, binnen(t, P, .15))
    return dict(haren=len(X), punten=len(P), pct_dieper_dan_5mm_in_huid=round(float((d > .005).mean() * 100), 2), pct_dieper_dan_20mm=round(float((d > .02).mean() * 100), 2), pct_in_slagtand=round(float((lt > .003).mean() * 100), 3), punten_in_oogbol=int((oog < .0325).sum()), punten_onder_grond=int((P[:, 2] < 0).sum()), laagste_m=round(float(P[:, 2].min()), 3), lengte_cm=[round(float(q) * 100, 1) for q in np.percentile(np.linalg.norm(np.diff(X, axis=1), axis=2).sum(1), [5, 50, 95, 99.9])])


R["kruisingen"] = kruisingen(H0, b0, "rust")
if pose: houding(1.); S1, H1 = stand(); R["kruisingen_houding"] = kruisingen(H1, boom(S1), "houding"); houding(0.)
# beweging: bestaande vormen en twee tijdelijke proefvormen (schouder naar voren, oor open)
sk = huid.data.shape_keys.key_blocks; x, y, z = V.T; s = lambda a, lo, hi: groom.G.zacht(a, lo, hi)
def proef(naam, w, as_, draaipunt, hoek):
    a = np.array(as_, float); q = V - np.array(draaipunt); c, si = np.cos(hoek), np.sin(hoek); T = q * c + np.cross(a, q) * si + a * (q @ a)[:, None] * (1 - c) + np.array(draaipunt); k = huid.shape_key_add(name=naam, from_mix=False); k.value = 0; k.data.foreach_set("co", (V + (T - V) * w[:, None]).astype(np.float32).ravel())
proef("proef_schouder", (1 - s(np.hypot(x + .85, (z - 1.5) * .6), .35, .8)) * s(-y, .15, .5), (0, 1, 0), (-.8, -.6, 2.3), .30); proef("proef_oor", s(-y, .47, .56) * s(x, -1.60, -1.50) * (1 - s(x, -1.32, -1.22)) * s(z, 2.3, 2.42), (0, 0, 1), (-1.52, -.48, 2.6), -.5)
R["beweging"] = {}
for k in ("slurf", "oog", "proef_schouder", "proef_oor") + (("houding",) if pose else ()):
    sk[k].value = 1; S, H = stand(); sk[k].value = 0; b = boom(S); u = np.linalg.norm(S - S0, axis=1); R["beweging"][k] = dict(huid_max_cm=round(float(u.max() * 100), 1))
    for l, X in H.items():
        if len(X) != len(H0[l]): R["beweging"][k][l] = "AANTAL VERANDERD"; continue
        dw = np.linalg.norm(X[:, 0] - H0[l][:, 0], axis=1); m = np.flatnonzero(dw > .002)[:4000]; af = np.array([abs(b.find_nearest(p)[3]) for p in X[m, 0]]) if len(m) else np.zeros(1); a0 = np.array([abs(b0.find_nearest(p)[3]) for p in H0[l][m, 0]]) if len(m) else np.zeros(1)
        R["beweging"][k][l] = dict(bewogen=int((dw > .002).sum()), wortel_afstand_mm_p99=round(float(np.percentile(af, 99) * 1000), 2), max_toename_mm=round(float((af - a0).max() * 1000), 2))
Path(sys.argv[sys.argv.index("--") + 1]).write_text(json.dumps(R, indent=1)); print("CONTROLE", json.dumps(R))
