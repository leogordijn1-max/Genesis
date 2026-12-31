"""Hangt de echte huid aan gesimuleerde loopproeven: beelden zonder vacht en metingen op de vervormde voetzool.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/gang_huid.py -- vel UITMAP SIMMAP PROEF:van:tot:aantal[:camera[:breed]] ...
blender -b RIG.blend --python-exit-code 1 -P tools/rig/gang_huid.py -- meet UIT.json SIMMAP [01 02 ...]
Camera's volgen het dier: zij, voor, achter, schuin, laag, voet. Vervormt met gewone gewichten zoals Unreal.
"""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF, terrein as TR
CAM = dict(zij=((.0, -9.5, 1.5), (.0, 0, 1.45), 42), voor=((-9., -1.2, 1.7), (0, 0, 1.5), 45), achter=((9., -1.2, 1.7), (0, 0, 1.45), 45), schuin=((-6.2, -6.6, 1.9), (0, 0, 1.4), 40), laag=((-.2, -5.2, .7), (0, 0, .75), 38), voet=((-1.6, -3.1, .45), (-.85, -.4, .3), 40), onder=((-2.2, -4.2, .55), (-.1, -.2, 1.05), 40), hiel=((2.6, -2.6, .5), (1.2, -.3, .3), 40))


class Huid:
    def __init__(s, sim, naam="huid_licht1"):
        o = bpy.data.objects[naam]; d = o.data; n = len(d.vertices); K = d.shape_keys.key_blocks; s.sim = Path(sim); Z = np.load(next(s.sim.glob("*.npz"))); s.B = [str(b) for b in Z["botten"]]; s.ix = {b: i for i, b in enumerate(s.B)}; a = np.empty(n * 3, np.float32); K[0].data.foreach_get("co", a); s.V0 = a.reshape(-1, 3).copy(); s.D = []
        for q in Z["sleutels"]: K[str(q)].data.foreach_get("co", a); e = a.reshape(-1, 3) - s.V0; i = np.flatnonzero(np.abs(e).max(1) > 1e-6); s.D.append((i, e[i].copy()))
        s.sp = [str(k.name) for k in K if k.name.startswith("spier_")]; s.DS = []
        for q in s.sp: K[q].data.foreach_get("co", a); e = a.reshape(-1, 3) - s.V0; i = np.flatnonzero(np.abs(e).max(1) > 1e-6); s.DS.append((i, e[i].copy()))
        s.W = np.zeros((n, len(s.B)), np.float32); g = {g.index: s.ix[g.name] for g in o.vertex_groups if g.name in s.ix}
        for v in d.vertices:
            for e in v.groups:
                if e.group in g: s.W[v.index, g[e.group]] = e.weight
        s.W /= s.W.sum(1, keepdims=True); s.F = np.array([p.vertices[:] for p in d.polygons]); s.inv = np.linalg.inv(Z["rust"])
    def laad(s, n): s.Z = {k: v for k, v in np.load(s.sim / f"{n}.npz").items()}; s.T, s.K = s.Z["T"], s.Z["K"]; return len(s.T)
    def punten(s, f, vorm=True, spier=1.):
        V = s.V0.copy()
        if vorm:
            for (i, e), w in zip(s.D, s.K[f]):
                if w > 1e-3: V[i] += e * w
            if s.sp and spier:
                for (i, e), w in zip(s.DS, s.spierwaarde(f)):
                    if w > 1e-3: V[i] += e * w * spier
        M = s.T[f] @ s.inv; c = M[0:1, :3, 3] * 0 + s.T[f][1, :3, 3]; M = M.copy(); M[:, :3, 3] -= c; A = (s.W @ M.reshape(len(M), 16)).reshape(-1, 4, 4); return np.einsum("nij,nj->ni", A[:, :3, :3], V) + A[:, :3, 3] + c
    def spierwaarde(s, f):
        """Vormen heten spier_<nummer 0-3>_<voor|achter>_<L|R>; de kern rekent per poot vier spiergroepen."""
        U = []
        for n in s.sp: _, k, w, z = n.split("_"); U.append(s.Z["S"][f][(dict(L=0, R=2)[z] + (w == "voor")) * 4 + int(k)])
        return U


def toneel(H, breed=640):
    r = PF.rig(); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; q = sc.display.shading; q.light = "STUDIO"; q.show_cavity = True; q.show_shadows = True; q.color_type = "MATERIAL"; sc.render.resolution_x, sc.render.resolution_y = breed, breed * 9 // 16; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "JPEG"; r.hide_render = True; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
    m = bpy.data.meshes.new("beeldhuid"); m.from_pydata(H.V0.tolist(), [], H.F.tolist()); m.shade_smooth(); o = bpy.data.objects.new("beeldhuid", m); sc.collection.objects.link(o); mat = bpy.data.materials.new("bh"); mat.diffuse_color = (.42, .33, .27, 1); m.materials.append(mat); mee = []
    for x in list(bpy.data.objects):
        if x.type in ("MESH", "CURVES", "CURVE") and x is not o:
            b = "kop" if x.name.startswith(("slagtand", "oog", "hoornvlies", "bindvlies")) and "licht" not in x.name else None; x.hide_render = b is None
            if b: x.parent = None; x.modifiers.clear(); x.hide_viewport = False; x.hide_set(False); mee.append((x, H.ix[b]))
    g = bpy.data.meshes.new("vloer"); v = bpy.data.objects.new("vloer", g); sc.collection.objects.link(v); q = bpy.data.materials.new("v"); q.diffuse_color = (.62, .66, .70, 1); g.materials.append(q); return sc, cam, m, mee, v


def grond(v, w, x, y, half=7., stap=.12):
    n = int(2 * half / stap); X = np.round(x / stap) * stap + np.arange(-n // 2, n // 2 + 1) * stap; Y = np.round(y / stap) * stap + np.arange(-n // 2, n // 2 + 1) * stap; g = v.data; k = len(X); g.clear_geometry(); g.from_pydata([(a, b, w.hoogte(a, b)) for a in X for b in Y], [], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(k - 1) for j in range(k - 1)]); q = bpy.data.materials["v"]; g.materials.clear(); g.materials.append(q); g.update()


def vel(H, uit, kies):
    from mathutils import Matrix
    w = TR.Wereld(); uit = Path(uit).resolve(); uit.mkdir(parents=True, exist_ok=True); T = None
    for z in kies:
        n, a, b, k, cam_, br = z.split(":") + ["zij", "640"][z.count(":") - 3:]; T = T or toneel(H, int(br)); sc, cam, m, mee, v = T; N = H.laad(n); koers0 = H.Z["koers"]; mid = koers0[min(int((float(a) + float(b)) * 30), N - 1)]; grond(v, w, mid[0], mid[1], 9.)
        for i, t in enumerate(np.linspace(float(a), float(b), int(k))):
            f = min(int(round(t * 60)), N - 1); m.vertices.foreach_set("co", H.punten(f).astype(np.float32).ravel()); m.update()
            for x, j in mee: x.matrix_world = Matrix((H.T[f][j] @ H.inv[j]).tolist())
            kx, ky, kh = koers0[f][:3]; c, s = math.cos(kh), math.sin(kh); p, d, fo = CAM[cam_]; h = w.grond(kx, ky); g = lambda q: Vector((kx + q[0] * c - q[1] * s, ky + q[0] * s + q[1] * c, h + q[2])); cam.data.lens = fo; cam.location = g(p); cam.rotation_euler = (g(d) - g(p)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(uit / f"{n}_{cam_}_{i:02d}.jpg"); bpy.ops.render.render(write_still=True)
        print("VEL", n, flush=True)


def meet(H, uit, kies):
    """Zool tegen de grond: per dragende voet de laagste punten van de huid, en hoeveel ze schuiven terwijl de voet draagt."""
    w = TR.Wereld(); poot = [("achter_L", "a_L"), ("voor_L", "v_L"), ("achter_R", "a_R"), ("voor_R", "v_R")]; zool = []; X = H.V0
    for i, (_, k) in enumerate(poot): g = H.W[:, [H.ix[f"kussen_{k}"], H.ix[f"tenen_{k}"]]].sum(1); zool.append(np.flatnonzero((g > .5) & (X[:, 2] < .012)))
    print("ZOOL punten", [len(z) for z in zool], "rust z mm", [round(float(X[z, 2].min() * 1e3), 1) for z in zool]); R = {}; E = np.unique(np.sort(np.concatenate([H.F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); l0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); ok = l0 > .008; E, l0 = E[ok], l0[ok]; rk = []
    q = X - X.mean(0); f0 = H.F; vol = lambda V: float(sum(np.einsum("ij,ij->i", V[f0[:, 0]] - V.mean(0), np.cross(V[f0[:, a]] - V.mean(0), V[f0[:, b]] - V.mean(0))).sum() / 6 for a, b in ((1, 2), (2, 3)))); v0 = vol(X)
    for p in sorted(H.sim.glob("*.npz")):
        n = p.stem
        if kies and not any(n.startswith(k) for k in kies): continue
        N = H.laad(n); t = time.time(); L = H.Z["los"] > 0; diep, zweef, slip, vv, rek, waar = [], [], [], [], [], []; anker = [None] * 4; tel = [0] * 4
        for f in range(0, N, 2):
            V = H.punten(f); vv.append(vol(V) / v0); e = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / l0; rek.append(np.quantile(e, [.001, .999]))
            for i in range(4):
                Z = V[zool[i]]; h = np.array([w.hoogte(x, y) for x, y in Z[:, :2]]); d = Z[:, 2] - h
                if L[f, i]: anker[i] = None; continue
                plat = abs(H.Z["rol"][f, i]) < math.radians(.6); diep.append(-np.quantile(d, .02)); waar.append((round(float(diep[-1]) * 1e3, 1), round(f / 60, 2), i, round(math.degrees(float(H.Z["rol"][f, i])), 1))); laag = np.sort(d)[:4]; zweef.append(float(laag.mean()))
                if plat:
                    m = np.argsort(d)[: max(len(d) // 3, 3)] if anker[i] is None else anker[i][0]
                    if anker[i] is None: anker[i] = (m, Z[m, :2].copy())
                    slip.append(float(np.linalg.norm(Z[m, :2] - anker[i][1], axis=1).mean()))
                else: anker[i] = None
        r = lambda a, q: round(float(np.quantile(a, q)) * 1e3, 1) if len(a) else None; R[n] = dict(diepst=dict(zip(("mm", "t", "voet", "rol_graden"), max(waar))), diep_mm=dict(p50=r(diep, .5), p99=r(diep, .99), max=r(diep, 1)), zweef_mm=dict(p50=r(zweef, .5), p99=r(zweef, .99), max=r(zweef, 1)), schuif_huid_mm=dict(p99=r(slip, .99), max=r(slip, 1)), volume=[round(min(vv), 3), round(max(vv), 3)], rek=[round(float(np.min([x[0] for x in rek])), 2), round(float(np.max([x[1] for x in rek])), 2)]); print("HUID", n, json.dumps(R[n]), round(time.time() - t, 1), "s", flush=True)
    Path(uit).write_text(json.dumps(R, indent=1), encoding="utf8")


if __name__ == "__main__":
    wat, uit, sim, *kies = sys.argv[sys.argv.index("--") + 1:]; H = Huid(sim); (vel if wat == "vel" else meet)(H, uit, kies)
