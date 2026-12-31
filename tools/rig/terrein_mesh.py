"""Maakt de meshes van de testwereld uit terrein.Wereld: blender -b --factory-startup --python-exit-code 1 -P tools/rig/terrein_mesh.py -- UITMAP

SM_terrein (kleur per punt, dient ook als botsing), SM_sneeuw (dikte in het blauwe kanaal), SM_steen_<n>, SM_stam_<n>, SM_rots_<n>, SM_paal_<n>. Alles in centimeters op zijn plek in de wereld.
De bovenkant van stenen en stammen volgt dezelfde formule als in de proeven; alleen de ribbels van een paar millimeter zijn extra.
"""
import math, sys
from pathlib import Path
import bmesh, bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); import terrein as T
UIT = Path(sys.argv[sys.argv.index("--") + 1]).resolve(); UIT.mkdir(parents=True, exist_ok=True); W = T.Wereld(); bpy.context.scene.unit_settings.scale_length = .01


def ruis(x, y, s=1.): return (np.sin(x * 1.7 * s + 2 * np.sin(y * 1.1 * s)) * np.cos(y * 1.9 * s - np.sin(x * .8 * s)) + .5 * np.sin(x * 4.3 * s + y * 3.1 * s + np.sin(x * 2.2 * s)) + .3 * np.sin(y * 9.1 * s - x * 7.7 * s)) / 1.8


def mesh(naam, V, F, K, los=False):
    m = bpy.data.meshes.new(naam); m.from_pydata((np.asarray(V) * 100).tolist(), [], F if isinstance(F, list) else F.tolist()); c = m.color_attributes.new("displayColor", "BYTE_COLOR", "POINT"); k = np.ones((len(m.vertices), 4), np.float32); k[:, :3] = K; c.data.foreach_set("color", k.ravel()); u = m.uv_layers.new(name="st"); i = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", i); u.data.foreach_set("uv", (np.asarray(V)[i][:, :2] * .25).astype(np.float32).ravel()); m.validate()
    if naam.split("_")[1] not in ("terrein", "sneeuw"):          # gesloten vormen: alle vlakken naar buiten, anders kijkt u naar binnen en missen de stralen de bovenkant
        b = bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b, faces=b.faces); v = b.calc_volume(signed=True); v < 0 and bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(m); b.free(); print("BUITEN", naam, round(v / 1e6, 3))
    m.shade_smooth(); m.materials.append(bpy.data.materials.get("wereld") or bpy.data.materials.new("wereld")); o = bpy.data.objects.new(naam, m); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=str(UIT / (naam + ".fbx")), use_selection=True, axis_forward="-Z", axis_up="Y", apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR", path_mode="STRIP", bake_anim=False); print("MESH", naam, len(m.vertices), flush=True)


def rooster(X, Y): n, k = len(X), len(Y); i = np.arange(n * k).reshape(n, k); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)


X, Y = np.arange(-72, 44.01, .25), np.arange(-60, 48.01, .25); gx, gy = np.meshgrid(X, Y, indexing="ij"); Z = np.array([[W.grond(x, y) for y in Y] for x in X]); r1, r2 = ruis(gx, gy, .35), ruis(gx, gy, 1.7); hel = np.hypot(*np.gradient(Z, .25)); gras, stro, aarde = np.array([.115, .125, .045]), np.array([.235, .190, .085]), np.array([.105, .078, .052])
a = np.clip(.5 + .55 * r1 + .2 * r2, 0, 1)[..., None]; k = gras * (1 - a) + stro * a; b = np.clip(hel * 1.6 + .35 * r2 - .15, 0, .8)[..., None]; k = k * (1 - b) + aarde * b; s = np.clip(1 - np.maximum(T.Wereld.SNEEUW[0] - gy, gy - T.Wereld.SNEEUW[1]) / .8, 0, 1)[..., None]; k = k * (1 - s) + np.array([.30, .30, .31]) * s; mesh("SM_terrein", np.stack([gx, gy, Z], -1).reshape(-1, 3), rooster(X, Y), k.reshape(-1, 3))
X, Y = np.arange(-30, 24.01, .045), np.arange(T.Wereld.SNEEUW[0] - .6, T.Wereld.SNEEUW[1] + .61, .045); gx, gy = np.meshgrid(X, Y, indexing="ij"); d = np.clip(np.minimum(np.minimum(gy - Y[0], Y[-1] - gy) / 1.1, np.minimum(gx - X[0], X[-1] - gx) / 1.6), 0, 1); d = d * d * (3 - 2 * d) * (T.Wereld.DIEP + .018 * ruis(gx, gy, .9)); Z = np.array([[W.grond(x, y) for y in Y] for x in X]) - .01 + d; kl = np.zeros((*d.shape, 3)); kl[..., :2] = .86; kl[..., 2] = np.clip(d / .2, 0, 1); mesh("SM_sneeuw", np.stack([gx, gy, Z], -1).reshape(-1, 3), rooster(X, Y), kl.reshape(-1, 3))
for n, q in enumerate(T.STENEN):
    R, H = np.linspace(0, 1, 26) ** .7, np.linspace(0, 2 * np.pi, 56, endpoint=False); rr, hh = np.meshgrid(R, H, indexing="ij"); u, v = rr * np.cos(hh), rr * np.sin(hh); z = q.h * np.sqrt(np.maximum(1 - rr ** 2.5, 0)); x, y = u * q.rx, v * q.ry; px, py = q.x + x * q.c - y * q.s, q.y + x * q.s + y * q.c; z = z + .004 * ruis(px, py, 9) * (rr < .97) - .03 * (rr >= .999); V = np.stack([px, py, W.grond(q.x, q.y) + z], -1).reshape(-1, 3); i = np.arange(26 * 56).reshape(26, 56); F = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); t = (.20 + .05 * ruis(px, py, 5)).reshape(-1, 1); mesh(f"SM_steen_{n}", V, F, t * np.array([1., .96, .90]))
for n, q in enumerate(T.STAMMEN):
    L, H = np.linspace(-q.l, q.l, 90), np.linspace(0, 2 * np.pi, 40, endpoint=False); ll, hh = np.meshgrid(L, H, indexing="ij"); rr = q.r + .004 * np.sin(hh * 11 + 1.5 * np.sin(ll * 3)) - .003; u, z = rr * np.cos(hh), rr * np.sin(hh) + q.r * .85; px, py = q.x + u * q.c - ll * q.s, q.y + u * q.s + ll * q.c; i = np.arange(90 * 40).reshape(90, 40); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist() + [i[0].tolist(), i[-1][::-1].tolist()]; t = (.105 + .035 * np.sin(hh * 11 + 1.5 * np.sin(ll * 3)) + .02 * ruis(ll, hh, 3)).reshape(-1, 1); mesh(f"SM_stam_{n}", np.stack([px, py, z + W.grond(q.x, q.y)], -1).reshape(-1, 3), F, t * np.array([1., .78, .56]))
for n, (x, y, r, h) in enumerate(T.BLOK):
    paal = r < .4; A, H = np.linspace(-.12 if paal else -.08, 1, 40), np.linspace(0, 2 * np.pi, 48, endpoint=False); aa, hh = np.meshgrid(A, H, indexing="ij"); vorm = (np.where(aa > .97, 0., 1.) if paal else np.sqrt(np.maximum(1 - np.maximum(aa, 0) ** 3.2, 0)) * (1 - .18 * np.maximum(aa, 0))); q = 0 if paal else .10; rr = r * vorm * (1 - q + q * ruis(np.cos(hh) * 1.6 + n * 3, np.sin(hh) * 1.6 + aa * 2.2, 1.)); px, py, z = x + rr * np.cos(hh), y + rr * np.sin(hh), W.grond(x, y) + aa * h; i = np.arange(40 * 48).reshape(40, 48); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); t = ((.10 if paal else .19) + .05 * ruis(px * 3 + z, py * 3 - z, 1.3)).reshape(-1, 1); mesh(f"SM_{'paal' if paal else 'rots'}_{n}", np.stack([px, py, z], -1).reshape(-1, 3), F, t * (np.array([1., .76, .55]) if paal else np.array([1., .97, .92])))
