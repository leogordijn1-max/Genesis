"""Vervormingsproeven voor elk dier met deze rig: bewegingen als acties, metingen per beeld, beelden uit meerdere hoeken.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/proef.py -- meet UIT.json PROEFMODULE [01 02 ...]
blender -b RIG.blend --python-exit-code 1 -P tools/rig/proef.py -- beeld UITMAP PROEFMODULE proef:sleutel:hoek,hoek ...
blender -b RIG.blend --python-exit-code 1 -P tools/rig/proef.py -- acties UIT.blend PROEFMODULE

Volume: de streek rond een gewricht wordt gesloten met een waaier per randlus, zodat het echte volume van die streek overblijft. Rek: lengte van ribben ten opzichte van rust.
"""
import importlib, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
AS = dict(lx=("location", 0), ly=("location", 1), lz=("location", 2), rx=("rotation_euler", 0), ry=("rotation_euler", 1), rz=("rotation_euler", 2)); VAST = ("auto",)


def rig(): return next(o for o in bpy.data.objects if o.type == "ARMATURE")


def zet(r, w, klaar=True):
    """Zet alle stuurbotten op nul en daarna de gegeven waarden."""
    for b in r.pose.bones:
        if b.name.startswith("st_"):
            b.location = (0, 0, 0); b.rotation_euler = (0, 0, 0)
            for k in b.keys():
                if k not in VAST and isinstance(b[k], float): b[k] = 0.
    for k, v in w.items():
        b, c = k.split("."); p = r.pose.bones[b]
        if c in AS: getattr(p, AS[c][0])[AS[c][1]] = np.radians(v) if c[0] == "r" else v
        else: p[c] = float(v)
    if klaar: r.update_tag(); bpy.context.view_layer.update()


def tussen(rij, t):
    """Vloeiend tussen de sleutels, met stilstand op elke sleutel."""
    T = [q[0] for q in rij]; i = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)); f = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1); f = f * f * f * (f * (6 * f - 15) + 10); a, b = rij[i][1], rij[i + 1][1]; return {k: a.get(k, 0.) * (1 - f) + b.get(k, 0.) * f for k in {**a, **b}}


def punten(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); e.to_mesh_clear(); return a.reshape(-1, 3).astype(float)


def vlakken(o): L = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", L); return L.reshape(-1, 4)
def volume(V, F): a, b, c, d = (V[F[:, i]] for i in range(4)); return float((np.einsum("ij,ij->i", a, np.cross(b, c)) + np.einsum("ij,ij->i", a, np.cross(c, d))).sum() / 6)


class Streek:
    """Gesloten deel van het net rond een gewricht."""
    def __init__(s, F, m):
        s.F = F[m[F].all(1)]; e = np.concatenate([s.F[:, [i, (i + 1) % 4]] for i in range(4)]); k = np.sort(e, 1); u, i, n = np.unique(k, axis=0, return_inverse=True, return_counts=True); s.r = e[n[i.ravel()] == 1]; p = {}          # randribben, in omlooprichting van het vlak
        def w(x):
            while p.setdefault(x, x) != x: x = p[x]
            return x
        for a, b in s.r.tolist(): p[w(a)] = w(b)
        g = np.array([w(a) for a in s.r[:, 0].tolist()]); s.g = [s.r[g == x] for x in np.unique(g)] if len(s.r) else []
    def volume(s, V):
        o = V[s.F].mean((0, 1)); X = V - o; v = volume(X, s.F)
        for r in s.g: c = X[r[:, 0]].mean(0); v -= float(np.einsum("ij,ij->i", X[r[:, 0]], np.cross(X[r[:, 1]], c[None])).sum() / 6)
        return v


def streken(r, V, F, half):
    U = {}
    for h, maat in half.items():
        for k in "LR":
            b = r.data.bones.get(f"{h}_{k}")
            if b: p = np.array(b.head_local); z = 1 if k == "R" else -1; U[f"{h}_{k}"] = Streek(F, (np.linalg.norm(V - p, axis=1) < maat) & (V[:, 1] * z > .015))
    return U


def paren(V, F):
    b = BVHTree.FromPolygons(V.tolist(), F.tolist()); return {(i, j) for i, j in b.overlap(b) if i < j and not set(F[i].tolist()) & set(F[j].tolist())}


def meet(uit, PM, kies):
    r = rig(); H = bpy.data.objects["huid"]; L = bpy.data.objects["huid_licht1"]; L.hide_viewport = False; [setattr(o, "hide_viewport", True) for o in bpy.data.objects if o.type == "MESH" and o not in (H, L)]; zet(r, {}); V0, F, W0, G = punten(H), vlakken(H), punten(L), vlakken(L); E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); lg = lambda V: np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); l0 = lg(V0); ok = l0 > .004; vol0 = volume(V0, F); S = streken(r, V0, F, PM.STREKEN); s0 = {k: q.volume(V0) for k, q in S.items()}; snij0 = paren(W0, G); keten = [(b.name, b.parent.name) for b in r.data.bones if b.use_deform and b.parent and b.parent.use_deform and not b.name.startswith(("slurf", "lid_", "oog_"))]; rand = np.array([0.]); at = H.data.attributes.get("kasrand")
    zool = {f"{w}_{k}": np.flatnonzero((V0[:, 2] < .012) & (V0[:, 1] * (1 if k == "R" else -1) > 0) & ((V0[:, 0] < 0) == (w == "voor"))) for w in ("voor", "achter") for k in "LR"}; M0 = {b.name: np.array(b.bone.matrix_local) for b in r.pose.bones}; kop = np.flatnonzero(np.array([sum(e.weight for e in v.groups if H.vertex_groups[e.group].name == "kop") > .999 for v in H.data.vertices])); tand = [o for o in bpy.data.objects if o.name.startswith("slagtand")]; T = np.concatenate([np.array([v.co[:] for v in o.data.vertices])[::7] for o in tand]) if tand else np.zeros((0, 3)); los = []
    if len(T):
        from mathutils.kdtree import KDTree
        t = KDTree(len(T)); [t.insert(p, i) for i, p in enumerate(T.tolist())]; t.balance(); los = np.flatnonzero((V0[:, 0] < -1.8) & (V0[:, 2] > 1.7)); los = los[np.array([t.find(p)[2] < .012 for p in V0[los].tolist()])]
    R = {}
    for naam, rij in PM.PROEVEN.items():
        if kies and naam[:2] not in kies: continue
        t0 = time.time(); eind = rij[-1][0]; sleutels = sorted({q[0] for q in rij}); tijden = sorted({*sleutels, *[(a + b) / 2 for a, b in zip(sleutels, sleutels[1:])]}); m = dict(volume_pct=[0, 0], streek_pct={}, rek_p001=1., rek_p999=1., rek_max=1., rek_min=1., nieuwe_doorsnijdingen=0, gewricht_mm=0., tandrand_mm=0., voet_mm={}); vast = {f"{w}_{k}" for w in ("voor", "achter") for k in "LR"} - {k_.split(".")[0][8:] for _, w_ in rij for k_ in w_ if k_.startswith("st_voet_") and abs(w_[k_]) > 1e-6}
        vorig = None
        for t in tijden:
            w = tussen(rij, t); zet(r, w)
            if vorig == w: continue
            vorig = w; V = punten(H); l = lg(V)[ok] / l0[ok]; dv = 100 * (volume(V, F) / vol0 - 1); m["volume_pct"] = [min(m["volume_pct"][0], dv), max(m["volume_pct"][1], dv)]; q = np.quantile(l, [.001, .999]); m["rek_p001"], m["rek_p999"], m["rek_min"] = min(m["rek_p001"], q[0]), max(m["rek_p999"], q[1]), min(m["rek_min"], l.min())
            if l.max() > m["rek_max"]: m["rek_max"] = l.max(); e = E[ok][l.argmax()]; m["rek_max_plek"] = V0[e[0]].round(2).tolist()
            for k, q in S.items(): d = 100 * (q.volume(V) / s0[k] - 1); a = m["streek_pct"].setdefault(k, [0, 0]); a[0], a[1] = min(a[0], d), max(a[1], d)
            for b, o in keten: B, O = (np.array(r.pose.bones[x].matrix) for x in (b, o)); p = O @ np.linalg.inv(M0[o]) @ M0[b][:, 3]; m["gewricht_mm"] = max(m["gewricht_mm"], 1e3 * float(np.linalg.norm(p[:3] - B[:3, 3])))
            if len(los): K = np.array(r.pose.bones["kop"].matrix) @ np.linalg.inv(M0["kop"]); d = np.linalg.norm(V[los] - (V0[los] @ K[:3, :3].T + K[:3, 3]), axis=1); m["tandrand_mm"] = max(m["tandrand_mm"], 1e3 * float(d.max()))
            for k in vast: d = V[zool[k]] - V0[zool[k]]; a = m["voet_mm"].setdefault(k, 0.); m["voet_mm"][k] = max(a, 1e3 * float(np.linalg.norm(d, axis=1).max()))
            if t in sleutels: n = paren(punten(L), G) - snij0; g = len(n); m["nieuwe_doorsnijdingen"] = max(m["nieuwe_doorsnijdingen"], g); (g == m["nieuwe_doorsnijdingen"] and g) and m.__setitem__("doorsnijding_plek", W0[G[[i for i, _ in list(n)[::max(1, g // 5)]]]].mean(1).round(1).tolist()[:5])
        m = json.loads(json.dumps(m), parse_float=lambda x: round(float(x), 3)); m["streek_pct"] = {k: v for k, v in m["streek_pct"].items() if max(map(abs, v)) > .5}; R[naam] = m; print("PROEF", naam, json.dumps(m), round(time.time() - t0, 1), "s", flush=True)
    Path(uit).write_text(json.dumps(R, indent=1), encoding="utf8")


def beeld(uit, PM, lijst, breed=960, hoog=540):
    r = rig(); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; q = sc.display.shading; q.light = "STUDIO"; q.show_cavity = True; q.color_type = "MATERIAL"; sc.render.resolution_x, sc.render.resolution_y = breed, hoog; r.hide_render = True; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    for m in bpy.data.materials: m.diffuse_color = (.5, .38, .3, 1) if m.name.startswith("huid") else m.diffuse_color
    for x in lijst:
        p, i, vs = x.split(":"); p = next(k for k in PM.PROEVEN if k.startswith(p)); zet(r, PM.PROEVEN[p][int(i)][1])
        for v in vs.split(","): l, t, f = PM.HOEKEN[v]; cam.data.lens = f; cam.location = l; cam.rotation_euler = (Vector(t) - Vector(l)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(Path(uit).resolve() / f"{p}_{i}_{v}.png"); bpy.ops.render.render(write_still=True)


def acties(PM, fps=30):
    """Elke proef als actie op het skelet, met sleutels op de stuurbotten."""
    r = rig(); r.animation_data_create()
    for naam, rij in PM.PROEVEN.items():
        a = bpy.data.actions.get(naam) or bpy.data.actions.new(naam); a.use_fake_user = True; r.animation_data.action = a; kan = sorted({k for _, w in rij for k in w}); eind = rij[-1][0]
        for t in sorted({*np.arange(0, eind * fps + 1, 3), *[q[0] * fps for q in rij]}):
            w = tussen(rij, t / fps); zet(r, w, False)
            for k in kan: b, c = k.split("."); p = r.pose.bones[b]; p.keyframe_insert(AS[c][0], index=AS[c][1], frame=t) if c in AS else p.keyframe_insert(f'["{c}"]', frame=t)
        a.frame_range  # lengte volgt uit de sleutels
        zet(r, {}, False)
    # kanalen die een actie niet gebruikt blijven anders staan zoals de vorige actie ze achterliet: geef elke actie alle kanalen
    K = {q.name: {(c.data_path, c.array_index) for l in q.layers for s in l.strips for b in s.channelbags for c in b.fcurves} for q in bpy.data.actions}; K = {n: k for n, k in K.items() if any(p.startswith('pose.bones["st_') for p, _ in k)}; alle = set().union(*K.values())
    for n, k in K.items():
        r.animation_data.action = bpy.data.actions[n]
        for p, i in sorted(alle - k): c = bpy.data.actions[n].fcurve_ensure_for_datablock(r, p, index=i); c.keyframe_points.insert(0, 0.)
    r.animation_data.action = None; zet(r, {})


def main():
    wat, uit, mod, *rest = sys.argv[sys.argv.index("--") + 1:]; PM = importlib.import_module(mod)
    if wat == "meet": meet(uit, PM, rest)
    elif wat == "beeld": beeld(uit, PM, rest)
    else:
        acties(PM); r = rig(); prof = importlib.import_module(getattr(PM, "PROFIEL", mod.replace("proeven_", "")))
        for w, q in prof.POTEN.items(): r["genesis_" + w] = ",".join(q[k] for k in ("boven", "onder", "voet", "tenen"))
        tx = bpy.data.texts.get("wissel.py") or bpy.data.texts.new("wissel.py"); tx.clear(); tx.write((HIER / "wissel.py").read_text(encoding="utf8")); bpy.context.view_layer.objects.active = r; r.select_set(True); r.hide_set(False); bpy.ops.object.mode_set(mode="POSE")
        for o in bpy.data.objects:
            if o.name.startswith("huid_licht"): o.hide_viewport = False; o.hide_set(o.name != "huid_licht2")
            elif o.name == "huid": o.hide_set(True)          # soepel bewegen in de editor; zet dit net aan voor beoordeling
        sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, int(max(v[-1][0] for v in PM.PROEVEN.values()) * 30); bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True)


if __name__ == "__main__": main()
