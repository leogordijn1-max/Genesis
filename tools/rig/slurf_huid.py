"""Hangt de echte huid aan gesimuleerde slurfproeven: beelden om te beoordelen en metingen op de vervormde huid zelf.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/slurf_huid.py -- vel UIT.jpgmap LIJF.npz SIMMAP PROEFMODULE [01 ...]      acht momenten per proef
blender -b RIG.blend --python-exit-code 1 -P tools/rig/slurf_huid.py -- meet UIT.json LIJF.npz SIMMAP PROEFMODULE [01 ...]        elk tweede beeld (30 per seconde)
Vervormt met gewone gewichten (zoals Unreal): punt = som van gewicht x botstand x rust, plus de vormsleutels.
"""
import importlib, json, os, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF
STAP = int(os.environ.get("HUID_STAP", 2))          # elk zoveelste beeld meten
from proeven_slurf import CAM


class Huid:
    def __init__(s, lijf, sim, naam="huid_licht1"):
        o = bpy.data.objects[naam]; s.o = o; d = o.data; n = len(d.vertices); K = d.shape_keys.key_blocks; s.L = np.load(lijf); s.sim = Path(sim); B = [str(b) for b in s.L["botten"]]; s.B = B; s.ix = {b: i for i, b in enumerate(B)}; a = np.empty(n * 3, np.float32); K[0].data.foreach_get("co", a); s.V0 = a.reshape(-1, 3).copy(); s.D = []
        for q in s.L["sleutels"]: K[str(q)].data.foreach_get("co", a); e = a.reshape(-1, 3) - s.V0; i = np.flatnonzero(np.abs(e).max(1) > 1e-6); s.D.append((i, e[i].copy()))
        s.W = np.zeros((n, len(B)), np.float32); g = {g.index: s.ix[g.name] for g in o.vertex_groups if g.name in s.ix}
        for v in d.vertices:
            for e in v.groups:
                if e.group in g: s.W[v.index, g[e.group]] = e.weight
        s.W /= s.W.sum(1, keepdims=True); s.F = np.array([p.vertices[:] for p in d.polygons]); s.inv = np.linalg.inv(s.L["rust"]).astype(np.float32); J = [f"slurf_{i:02d}" for i in range(1, 20)] + ["vinger_1", "vinger_2", "vinger_3", "duim_1", "duim_2"]; s.sl = [s.ix[b] for b in J]; s.ws = s.W[:, s.sl].sum(1)
    def laad(s, n): s.n = n; s.M = s.L["M_" + n]; s.K = s.L["K_" + n]; s.S = np.load(s.sim / f"{n}.npz")
    def stand(s, f): M = s.M[f].copy(); M[s.sl] = s.S["T"][f]; return M
    def punten(s, f):
        V = s.V0.copy()
        for (i, e), w in zip(s.D, s.K[f]):
            if w > 1e-4: V[i] += e * w
        M = s.stand(f) @ s.inv; A = (s.W @ M.reshape(len(M), 16)).reshape(-1, 4, 4); return np.einsum("nij,nj->ni", A[:, :3, :3], V) + A[:, :3, 3]


def staaf(naam, a, b, r, kleur, n=20):
    m = bpy.data.meshes.get(naam) or bpy.data.meshes.new(naam); m.clear_geometry(); a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); e = (b - a) / max(l, 1e-9); x = np.cross(e, [0, 0, 1.] if abs(e[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(e, x); t = np.linspace(0, 2 * np.pi, n, endpoint=False); ring = lambda c, q: [tuple(c + q * (np.cos(h) * x + np.sin(h) * y)) for h in t]; R = []
    for h in np.linspace(-np.pi / 2, 0, 5): R += ring(a + e * r * np.sin(h), r * max(np.cos(h), .02))
    for h in np.linspace(0, np.pi / 2, 5): R += ring(b + e * r * np.sin(h), r * max(np.cos(h), .02))
    m.from_pydata(R, [], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(9) for i in range(n)]); m.update(); o = bpy.data.objects.get(naam)
    if not o: o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o); q = bpy.data.materials.new(naam); q.diffuse_color = (*kleur, 1); m.materials.append(q)
    return o


def toneel(H, breed=640, hoog=400):
    r = PF.rig(); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; q = sc.display.shading; q.light = "STUDIO"; q.show_cavity = True; q.show_shadows = True; q.color_type = "MATERIAL"; sc.render.resolution_x, sc.render.resolution_y = breed, hoog; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "JPEG"; r.hide_render = True; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; m = bpy.data.meshes.new("beeldhuid"); m.from_pydata(H.V0.tolist(), [], H.F.tolist()); m.shade_smooth(); o = bpy.data.objects.new("beeldhuid", m); sc.collection.objects.link(o); mat = bpy.data.materials.new("bh"); mat.diffuse_color = (.42, .32, .25, 1); m.materials.append(mat); mee = []
    for x in list(bpy.data.objects):
        if x.type == "MESH" and x is not o:
            b = "kop" if x.name.startswith(("slagtand", "oog", "hoornvlies", "bindvlies")) and "licht" not in x.name else None; x.hide_render = b is None
            if b: x.parent = None; x.modifiers.clear(); x.hide_viewport = False; x.hide_set(False); mee.append((x, H.ix[b]))
    g = bpy.data.meshes.new("vloer"); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); v = bpy.data.objects.new("vloer", g); sc.collection.objects.link(v); q = bpy.data.materials.new("v"); q.diffuse_color = (.62, .66, .70, 1); g.materials.append(q); return sc, cam, m, mee


KLEUR = dict(takje=(.30, .18, .08), vrucht=(.55, .12, .08), tak=(.25, .16, .09), stam=(.28, .20, .13))


def zet(H, f, p, T, beeld):
    sc, cam, m, mee = T; m.vertices.foreach_set("co", H.punten(f).astype(np.float32).ravel()); m.update()
    from mathutils import Matrix
    for x, b in mee: x.matrix_world = Matrix((H.M[f][b] @ H.inv[b]).tolist())
    for (n, d), ab in zip(p.get("dingen", {}).items(), H.S["ding"][f]): staaf("ding_" + n, ab[:3], ab[3:], d["r"], KLEUR.get(d["wat"], (.3, .3, .3))).hide_render = False
    l, t, fo = CAM[beeld]; cam.data.lens = fo; cam.location = l; cam.rotation_euler = (Vector(t) - Vector(l)).to_track_quat("-Z", "Y").to_euler()


def vel(H, uit, PM, kies):
    T = toneel(H); sc = T[0]; uit = Path(uit).resolve(); uit.mkdir(parents=True, exist_ok=True)
    for n, p in PM.P.items():
        if kies and n[:2] not in kies: continue
        H.laad(n); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith(("ding_", "helling"))]
        if "helling" in p:
            a, k = map(np.array, p["helling"]); s = np.array([-k[2], 0, k[0]]); q = [a + s * u + np.array([0, w, 0]) for u, w in ((0, -1.6), (1.5, -1.6), (1.5, 1.6), (0, 1.6))]; g = bpy.data.meshes.new("helling"); g.from_pydata([tuple(x) for x in q], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("helling", g))
        for i, f in enumerate(np.linspace(0, len(H.M) - 1, 8).astype(int)): zet(H, int(f), p, T, p["beeld"]); sc.render.filepath = str(uit / f"{n}_{i}.jpg"); bpy.ops.render.render(write_still=True)
        print("VEL", n, flush=True)


def meet(H, uit, PM, kies):
    """Doorsnijding op de huid: slurfhuid tegen vloer, helling, dingen, slagtanden, rest van het lijf en zichzelf; rek per ribbe; volume van de slurf."""
    zelf = H.ws > .5; F = H.F; fs = zelf[F].all(1); X = bpy.data.objects; tand = [o for o in X if o.name.startswith("slagtand") and "licht" not in o.name]; TV, TF, k = [], [], 0
    for o in tand: v = np.array([q.co[:] for q in (o.data.shape_keys.reference_key.data if o.data.shape_keys else o.data.vertices)]); TV.append(v); TF += [[a + k for a in p.vertices] for p in o.data.polygons]; k += len(v)
    TV = np.concatenate(TV).astype(np.float32); kop = H.ix["kop"]; E = np.unique(np.sort(np.concatenate([F[fs][:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); lg = lambda V: np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); l0 = lg(H.V0); ok = l0 > .006; E, l0 = E[ok], l0[ok]; wip = H.W[:, [H.ix[b] for b in H.B if b.startswith(("vinger", "duim"))]].sum(1) > .3; punt = wip[E].any(1); Sg = [s for s in range(1, 18)]; dom = np.argmax(H.W[:, H.sl[:19]], 1); VN = np.flatnonzero(zelf); vrijz = np.flatnonzero(zelf & (dom > 2)); LF = F[~zelf[F].any(1)]; R = {}
    def bvh(V, Fx): return BVHTree.FromPolygons(V.tolist(), Fx.tolist() if hasattr(Fx, "tolist") else Fx)
    def paren(V, Fx): b = bvh(V, Fx); return {(i, j) for i, j in b.overlap(b) if i < j and not set(Fx[i].tolist()) & set(Fx[j].tolist()) and np.abs(dom[Fx[i]].min() - dom[Fx[j]].max()) > 1}
    rl = set(bvh(H.V0, F[fs]).overlap(bvh(H.V0, LF)))
    def binnen(b, P, V):          # diepte van punten die binnen een gesloten vorm zitten
        d = 0.; n = 0
        for i in P:
            c, no, _, a = b.find_nearest(Vector(V[i]), .12)
            if c is not None and (Vector(V[i]) - c).dot(no) < 0: d = max(d, a); n += 1
        return d, n
    def omvang(V): return sum(float(np.einsum("ij,ij->i", V[F[fs][:, 0]] - V[VN].mean(0), np.cross(V[F[fs][:, a]] - V[VN].mean(0), V[F[fs][:, b]] - V[VN].mean(0))).sum() / 6) for a, b in ((1, 2), (2, 3)))
    v0 = omvang(H.V0); FS = F[fs]; rust = paren(H.V0, FS)
    for n, p in PM.P.items():
        if kies and n[:2] not in kies: continue
        H.laad(n); t = time.time(); m = {k: dict(mm=0., beelden=0, t=0.) for k in ("vloer", "helling", "tand", "lijf", "zelf", "ding")}; rek = [1., 1.]; rp = [1., 1.]; p999 = 1.; vol = [1., 1.]; N = 0; plek = None
        def tel(k, d, f): d > .001 and m[k].__setitem__("beelden", m[k]["beelden"] + 1); d * 1e3 > m[k]["mm"] and m[k].update(mm=round(float(d) * 1e3, 1), t=round(f / 60, 2))
        for f in range(0, len(H.M), STAP):
            V = H.punten(f); N += 1; tel("vloer", max(0, -V[VN, 2].min()), f); q = lg(V) if False else np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / l0; rek = [min(rek[0], q[~punt].min()), max(rek[1], q[~punt].max())]; rp = [min(rp[0], q[punt].min()), max(rp[1], q[punt].max())]; p999 = max(p999, np.quantile(q, .999)); w = omvang(V) / v0; vol = [min(vol[0], w), max(vol[1], w)]
            if "helling" in p: a, k = map(np.array, p["helling"]); tel("helling", max(0, -((V[VN] - a) @ k).min()), f)
            if f % (3 * STAP) == 0:
                M = H.M[f][kop] @ H.inv[kop]; Tw = TV @ M[:3, :3].T + M[:3, 3]; lo, hi = Tw.min(0) - .02, Tw.max(0) + .02; P = vrijz[((V[vrijz] > lo) & (V[vrijz] < hi)).all(1)]; tel("tand", binnen(bvh(Tw, TF), P, V)[0] if len(P) else 0., f); x = [q for q in bvh(V, FS).overlap(bvh(V, LF)) if q not in rl and dom[FS[q[0]]].min() > 2]; m["lijf"]["beelden"] += len(x) > 0; len(x) > m["lijf"]["mm"] and m["lijf"].update(mm=len(x), t=round(f / 60, 2)); z = paren(V, FS) - rust; m["zelf"]["beelden"] += len(z) > 0; len(z) > m["zelf"]["mm"] and m["zelf"].update(mm=len(z), t=round(f / 60, 2))
            for (dn, d), ab in zip(p.get("dingen", {}).items(), H.S["ding"][f]): a, b = ab[:3], ab[3:]; k = b - a; u = np.clip((V[VN] - a) @ k / max(k @ k, 1e-9), 0, 1)[:, None]; tel("ding", max(0, d["r"] - np.linalg.norm(V[VN] - a - u * k, axis=1).min()), f)
        m = {k: v for k, v in m.items() if v["mm"]}; [m[k].__setitem__("paren", m[k].pop("mm")) for k in ("zelf", "lijf") if k in m]; R[n] = dict(doorsnijding=m, rek_slurf=[round(float(x), 2) for x in rek], rek_vingers=[round(float(x), 2) for x in rp], rek_p999=round(float(p999), 2), volume=[round(float(x), 3) for x in vol], beelden=N); print("HUID", n, json.dumps(R[n]), round(time.time() - t, 1), "s", flush=True)
    Path(uit).write_text(json.dumps(R, indent=1), encoding="utf8")


if __name__ == "__main__":
    wat, uit, lijf, sim, mod, *kies = sys.argv[sys.argv.index("--") + 1:]; H = Huid(lijf, sim); (vel if wat == "vel" else meet)(H, uit, importlib.import_module(mod), kies)
