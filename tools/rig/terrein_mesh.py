"""Maakt de meshes van de testwereld uit terrein.Wereld: blender -b --factory-startup --python-exit-code 1 -P tools/rig/terrein_mesh.py -- UITMAP [wereldmodule=terrein]

SM_terrein (kleur per punt, dient ook als botsing), SM_sneeuw (dikte in het blauwe kanaal), SM_steen_<n>, SM_stam_<n>, SM_rots_<n>, SM_paal_<n>. Alles in centimeters op zijn plek in de wereld.
De bovenkant van stenen en stammen volgt dezelfde formule als in de proeven; alleen de ribbels van een paar millimeter zijn extra.
"""
import math, sys
from pathlib import Path
import bmesh, bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); import importlib; ARG = sys.argv[sys.argv.index("--") + 1:]; T = importlib.import_module(ARG[1] if len(ARG) > 1 else "terrein"); import random
UIT = Path(ARG[0]).resolve(); UIT.mkdir(parents=True, exist_ok=True); W = T.Wereld(); bpy.context.scene.unit_settings.scale_length = .01


def ruis(x, y, s=1.): return (np.sin(x * 1.7 * s + 2 * np.sin(y * 1.1 * s)) * np.cos(y * 1.9 * s - np.sin(x * .8 * s)) + .5 * np.sin(x * 4.3 * s + y * 3.1 * s + np.sin(x * 2.2 * s)) + .3 * np.sin(y * 9.1 * s - x * 7.7 * s)) / 1.8


def mesh(naam, V, F, K, los=False):
    m = bpy.data.meshes.new(naam); m.from_pydata((np.asarray(V) * 100).tolist(), [], F if isinstance(F, list) else F.tolist()); c = m.color_attributes.new("displayColor", "BYTE_COLOR", "POINT"); k = np.ones((len(m.vertices), 4), np.float32); k[:, :3] = K; c.data.foreach_set("color", k.ravel()); u = m.uv_layers.new(name="st"); i = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", i); u.data.foreach_set("uv", (np.asarray(V)[i][:, :2] * .25).astype(np.float32).ravel()); m.validate()
    if naam.split("_")[1] not in ("terrein", "sneeuw", "struik", "beweger", "voer"):          # gesloten vormen: alle vlakken naar buiten, anders kijkt u naar binnen en missen de stralen de bovenkant
        b = bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b, faces=b.faces); v = b.calc_volume(signed=True); v < 0 and bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(m); b.free(); print("BUITEN", naam, round(v / 1e6, 3))
    m.shade_smooth(); m.materials.append(bpy.data.materials.get("wereld") or bpy.data.materials.new("wereld")); o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=str(UIT / (naam + ".fbx")), use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", path_mode="STRIP", bake_anim=False); print("MESH", naam, len(m.vertices), flush=True)


def rooster(X, Y): n, k = len(X), len(Y); i = np.arange(n * k).reshape(n, k); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)


VAN, TOT, VANY, TOTY = getattr(T, "VELD", (-72, 44, -60, 48)); SX0, SX1 = getattr(T.Wereld, "SNEEUW_X", (-30, 24)); X, Y = np.arange(VAN, TOT + .01, .25), np.arange(VANY, TOTY + .01, .25); gx, gy = np.meshgrid(X, Y, indexing="ij"); Z = np.array([[W.grond(x, y) for y in Y] for x in X]); r1, r2 = ruis(gx, gy, .35), ruis(gx, gy, 1.7); hel = np.hypot(*np.gradient(Z, .25)); gras, stro, aarde = np.array([.115, .125, .045]), np.array([.235, .190, .085]), np.array([.105, .078, .052])
a = np.clip(.5 + .55 * r1 + .2 * r2, 0, 1)[..., None]; k = gras * (1 - a) + stro * a; b = np.clip(hel * 1.6 + .35 * r2 - .15, 0, .8)[..., None]; k = k * (1 - b) + aarde * b; s = np.clip(1 - np.maximum(T.Wereld.SNEEUW[0] - gy, gy - T.Wereld.SNEEUW[1]) / .8, 0, 1)[..., None] * np.clip(np.minimum(gx - SX0, SX1 - gx) / .8, 0, 1)[..., None]; k = k * (1 - s) + np.array([.30, .30, .31]) * s; mesh("SM_terrein", np.stack([gx, gy, Z], -1).reshape(-1, 3), rooster(X, Y), k.reshape(-1, 3))
X, Y = np.arange(SX0, SX1 + .01, .045), np.arange(T.Wereld.SNEEUW[0] - .6, T.Wereld.SNEEUW[1] + .61, .045); gx, gy = np.meshgrid(X, Y, indexing="ij"); d = np.clip(np.minimum(np.minimum(gy - Y[0], Y[-1] - gy) / 1.1, np.minimum(gx - X[0], X[-1] - gx) / 1.6), 0, 1); d = d * d * (3 - 2 * d) * (T.Wereld.DIEP + .018 * ruis(gx, gy, .9)); Z = np.array([[W.grond(x, y) for y in Y] for x in X]) - .01 + d; kl = np.zeros((*d.shape, 3)); kl[..., :2] = .86; kl[..., 2] = np.clip(d / .2, 0, 1); mesh("SM_sneeuw", np.stack([gx, gy, Z], -1).reshape(-1, 3), rooster(X, Y), kl.reshape(-1, 3))
for n, q in enumerate(T.STENEN):
    R, H = np.linspace(0, 1, 26) ** .7, np.linspace(0, 2 * np.pi, 56, endpoint=False); rr, hh = np.meshgrid(R, H, indexing="ij"); u, v = rr * np.cos(hh), rr * np.sin(hh); z = q.h * np.sqrt(np.maximum(1 - rr ** 2.5, 0)); x, y = u * q.rx, v * q.ry; px, py = q.x + x * q.c - y * q.s, q.y + x * q.s + y * q.c; z = z + .004 * ruis(px, py, 9) * (rr < .97) - .03 * (rr >= .999); V = np.stack([px, py, W.grond(q.x, q.y) + z], -1).reshape(-1, 3); i = np.arange(26 * 56).reshape(26, 56); F = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); t = (.20 + .05 * ruis(px, py, 5)).reshape(-1, 1); mesh(f"SM_steen_{n}", V, F, t * np.array([1., .96, .90]))
for n, q in enumerate(T.STAMMEN):
    L, H = np.linspace(-q.l, q.l, 90), np.linspace(0, 2 * np.pi, 40, endpoint=False); ll, hh = np.meshgrid(L, H, indexing="ij"); rr = q.r + .004 * np.sin(hh * 11 + 1.5 * np.sin(ll * 3)) - .003; u, z = rr * np.cos(hh), rr * np.sin(hh) + q.r * .85; px, py = q.x + u * q.c - ll * q.s, q.y + u * q.s + ll * q.c; i = np.arange(90 * 40).reshape(90, 40); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist() + [i[0].tolist(), i[-1][::-1].tolist()]; t = (.105 + .035 * np.sin(hh * 11 + 1.5 * np.sin(ll * 3)) + .02 * ruis(ll, hh, 3)).reshape(-1, 1); mesh(f"SM_stam_{n}", np.stack([px, py, z + W.grond(q.x, q.y)], -1).reshape(-1, 3), F, t * np.array([1., .78, .56]))


def tak(V, F, K, p, d, l, r, kl, kant=5, stukken=4, krom=.25, eind=.35):
    """Een taps toelopend, licht gebogen takje als buis; geeft de punten langs het hart terug."""
    d = d / np.linalg.norm(d); hart = [p]; b = len(V); z = np.array(d)
    for i in range(stukken): z = z + np.array([R.gauss(0, krom), R.gauss(0, krom), R.gauss(0, krom * .6)]); z /= np.linalg.norm(z); hart.append(hart[-1] + z * l / stukken)
    for i, h in enumerate(hart):
        a = np.cross(z, (0, 0, 1.) if abs(z[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); c = np.cross(z, a); rr = r * (1 - (1 - eind) * i / stukken)
        for k in range(kant): w = 2 * math.pi * k / kant; V.append(h + (a * math.cos(w) + c * math.sin(w)) * rr); K.append(kl)
    for i in range(stukken):
        for k in range(kant): q = b + i * kant; F.append((q + k, q + (k + 1) % kant, q + kant + (k + 1) % kant, q + kant + k))
    F.append(tuple(range(b, b + kant))); F.append(tuple(range(b + stukken * kant, b + stukken * kant + kant))[::-1]); return hart


def struik(r, h, takken, bol=False):
    """Kale winterstruik met wat verdord blad, rond de oorsprong. bol: naar alle kanten, voor de rolstruik."""
    V, F, K = [], [], []; bruin, stro = np.array([.13, .085, .055]), np.array([.26, .19, .09])
    for i in range(takken):
        w, e = R.uniform(0, 2 * math.pi), R.uniform(.25, 1.) if not bol else 0; d = np.array([R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)]) if bol else np.array([math.cos(w) * e * r, math.sin(w) * e * r, h * R.uniform(.7, 1.)]); l = r * R.uniform(.8, 1.) if bol else np.linalg.norm(d) * R.uniform(.8, 1.); p = np.zeros(3) if bol else np.array([math.cos(w) * .12 * r, math.sin(w) * .12 * r, -.04]); k = bruin * R.uniform(.7, 1.35)
        H = tak(V, F, K, p, d, l, (.006 if bol else .013) * R.uniform(.7, 1.3), k)
        for j in range(R.randint(3, 6)):
            q = H[R.randint(1, len(H) - 1)]; zij = d / np.linalg.norm(d) + np.array([R.gauss(0, .7), R.gauss(0, .7), R.gauss(.1, .5)]); Z = tak(V, F, K, q, zij, l * R.uniform(.22, .45), (.003 if bol else .005), k * 1.15, 3, 3)
            for _ in range(R.randint(1, 4)):
                m = Z[R.randint(1, len(Z) - 1)]; a = np.array([R.gauss(0, 1) for _ in range(3)]); a /= np.linalg.norm(a); c = np.cross(a, [R.gauss(0, 1) for _ in range(3)]); c /= np.linalg.norm(c); s = R.uniform(.018, .034); b = len(V); [V.append(m + v) for v in (a * 0, a * s + c * s * .4, a * s * 2, a * s - c * s * .4)]; [K.append(stro * R.uniform(.6, 1.2)) for _ in range(4)]; F.append((b, b + 1, b + 2, b + 3)); F.append((b + 3, b + 2, b + 1, b))
    return np.array(V), F, np.array(K)


R = random.Random(8)
for n, (x, y, r, h) in enumerate(getattr(T, "STRUIKEN", ())): V, F, K = struik(r, h, int(46 + 40 * r)); mesh(f"SM_struik_{n}", V + np.array([x, y, W.grond(x, y)]), F, K, True)
if hasattr(T, "VOER"):          # los spul rond de oorsprong: het spel legt het neer
    V, F, K = struik(.35, .7, 70, True); mesh("SM_beweger", V, F, K, True); V, F, K = [], [], []; H = tak(V, F, K, np.array([-.225, 0, 0]), np.array([1., 0, 0]), .45, .015, np.array([.17, .115, .07]), 9, 9, .05, .75)
    for j in range(9): q = H[R.randint(2, 9)]; Z = tak(V, F, K, q, np.array([R.uniform(.2, 1), R.gauss(0, .6), R.gauss(0, .6)]), R.uniform(.05, .12), .004, np.array([.19, .13, .08]), 4, 3); m = Z[-1]; b = len(V); s = .03; [V.append(m + np.array(v)) for v in ((0, 0, 0), (s, s * .5, .004), (s * 2, 0, 0), (s, -s * .5, .004))]; [K.append(np.array([.20, .20, .07])) for _ in range(4)]; F.append((b, b + 1, b + 2, b + 3)); F.append((b + 3, b + 2, b + 1, b))
    mesh("SM_voer", np.array(V), F, np.array(K), True)
for n, (x, y, r, h) in enumerate(q for q in T.BLOK if q not in getattr(T, "STRUIKEN", ())):
    paal = r < .4; A, H = np.linspace(-.12 if paal else -.08, 1, 40), np.linspace(0, 2 * np.pi, 48, endpoint=False); aa, hh = np.meshgrid(A, H, indexing="ij"); vorm = (np.where(aa > .97, 0., 1.) if paal else np.sqrt(np.maximum(1 - np.maximum(aa, 0) ** 3.2, 0)) * (1 - .18 * np.maximum(aa, 0))); q = 0 if paal else .10; rr = r * vorm * (1 - q + q * ruis(np.cos(hh) * 1.6 + n * 3, np.sin(hh) * 1.6 + aa * 2.2, 1.)); px, py, z = x + rr * np.cos(hh), y + rr * np.sin(hh), W.grond(x, y) + aa * h; i = np.arange(40 * 48).reshape(40, 48); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); t = ((.10 if paal else .19) + .05 * ruis(px * 3 + z, py * 3 - z, 1.3)).reshape(-1, 1); mesh(f"SM_{'paal' if paal else 'rots'}_{n}", np.stack([px, py, z], -1).reshape(-1, 3), F, t * (np.array([1., .76, .55]) if paal else np.array([1., .97, .92])))
