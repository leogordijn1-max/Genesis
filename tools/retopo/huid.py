"""Bereidt de huid voor: UV's op de naden van het ringennet, materiaalslots, haarmaskers en ruststand.

blender -b RETOPO.blend --python-exit-code 1 -P tools/retopo/huid.py -- UIT.blend [--uvbeeld uv.png]
"""
import argparse, json, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from doel import M, Z, smooth
from vervorm import co, faces, groep


def uitvouwen(o):
    me = o.data; uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); me.uv_layers.active = uv
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.003); bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", iterations=60, no_flip=True, margin=.003)
    bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=.004, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")


def uv_van(me): u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", u); return u.reshape(-1, 4, 2).astype(float)


def eilanden(U, F):
    """Vlakken met dezelfde UV-hoeken horen bij een eiland."""
    ouder = np.arange(len(F))
    def top(i):
        while ouder[i] != i: ouder[i] = ouder[ouder[i]]; i = ouder[i]
        return i
    kant = {}
    for f in range(len(F)):
        for i in range(4):
            a, b = i, (i + 1) % 4; k = tuple(sorted(((F[f, a], *np.round(U[f, a], 6)), (F[f, b], *np.round(U[f, b], 6)))))
            if k in kant: ouder[top(f)] = top(kant[k])
            else: kant[k] = f
    return np.array([top(i) for i in range(len(F))])


def rek(V, F, U):
    """Rek per vlak: grootste en kleinste schaal, omgeklapte vlakken en oppervlak."""
    a, b, c, d = (V[F[:, i]] for i in range(4)); du, dv = (b + c - a - d) / 2, (c + d - a - b) / 2; ua, ub, uc, ud = (U[:, i] for i in range(4)); tu, tv = (ub + uc - ua - ud) / 2, (uc + ud - ua - ub) / 2
    n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; e = du / np.maximum(np.linalg.norm(du, axis=1), 1e-12)[:, None]; g = np.cross(n, e)
    X = np.stack([np.stack([(du * e).sum(1), (dv * e).sum(1)], -1), np.stack([(du * g).sum(1), (dv * g).sum(1)], -1)], 1); T = np.stack([tu, tv], -1); J = T @ np.linalg.pinv(X); s = np.linalg.svd(J, compute_uv=False)
    det = np.linalg.det(J); vlak = np.linalg.norm(np.cross(du, dv), axis=1); s = s / np.sqrt(np.sum(np.abs(det) * vlak) / vlak.sum()); teken = np.sign(np.median(det))
    return s, det * teken < 0, vlak


def meet(V, F, U, res=2048):
    """Rek per vlak, omgeklapte vlakken en overlap door inkleuren."""
    s, om, vlak = rek(V, F, U); tel = np.zeros((res, res), np.uint8)
    for q in U * res:
        x0, y0 = np.floor(q.min(0)).astype(int).clip(0, res - 1); x1, y1 = np.ceil(q.max(0)).astype(int).clip(1, res); X_, Y_ = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); goed = np.zeros(X_.shape, bool)
        for t in ((0, 1, 2), (0, 2, 3)):
            A, B, C = q[list(t)]; w = [(Q[0] - P[0]) * (Y_ - P[1]) - (Q[1] - P[1]) * (X_ - P[0]) for P, Q in ((A, B), (B, C), (C, A))]; goed |= ((w[0] > 0) & (w[1] > 0) & (w[2] > 0)) | ((w[0] < 0) & (w[1] < 0) & (w[2] < 0))
        tel[y0:y1, x0:x1] += goed
    return s, om, tel, vlak


def slot(o, naam, kleur, ruw, F_masker):
    m = bpy.data.materials.new(naam); m.diffuse_color = (*kleur, 1); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*kleur, 1); b.inputs["Roughness"].default_value = ruw
    o.data.materials.append(m); k = len(o.data.materials) - 1
    for i in np.flatnonzero(F_masker): o.data.polygons[int(i)].material_index = k


def maskers(o):
    """Startwaarden voor de vacht. Ontwerpkeuze op basis van de lichaamszones, geen meting aan een fossiel; bij te schilderen in Weight Paint."""
    P = co(o.data); x, y, z = P[:, 0] / M.S + M.X0, np.abs(P[:, 1] / M.S), P[:, 2] / M.S; n = len(P)
    g = {k: groep(o, k) for k in ("holte", "deel_slurf", "deel_ooglid", "deel_oor", "deel_kas", "deel_mond", "deel_zool", "deel_staart", "deel_poot_voor", "deel_poot_achter")}
    kaal = np.maximum.reduce([g["holte"], g["deel_mond"], g["deel_zool"], (z < 1.5) * 1.0])
    kaal = np.maximum(kaal, np.maximum(groep(o, "lid_boven.L") + groep(o, "lid_boven.R"), groep(o, "lid_onder.L") + groep(o, "lid_onder.R")).clip(0, 1) ** .5 * (g["deel_ooglid"] > 0))
    tp = np.where((g["deel_slurf"] > 0) & (x > 262) & (z < Z(372)), smooth(z, Z(425), Z(395)), 0); kaal = np.maximum(kaal, tp)                       # tastzone tussen vinger en duim
    d = np.full(n, 1e9)
    for a in M.SLAGTAND[:4]: d = np.minimum(d, np.sqrt((x - a[0]) ** 2 + (y - a[2]) ** 2 + (z - Z(a[1])) ** 2) - a[3])
    kaal = np.maximum(kaal, (g["deel_kas"] > 0) * (1 - smooth(d, 1, 7)))
    E = np.array([e.vertices[:] for e in o.data.edges]); gr = np.bincount(E.ravel(), minlength=n); q = np.zeros(n); np.add.at(q, E[:, 0], kaal[E[:, 1]]); np.add.at(q, E[:, 1], kaal[E[:, 0]]); kaal = np.maximum(kaal, .5 * q / gr)
    lengte = .35 + .65 * smooth(-z, -Z(170), -Z(285)) * smooth(x, 400, 470) * (z > Z(345))                        # rok langs flank en buik
    lengte = np.where(z < Z(345), .35 * smooth(z, Z(440), Z(345)) + .12, lengte); lengte = np.where(x < 400, .22, lengte)
    kruin = smooth(z, Z(70), Z(25)) * (x < 425) * (x > 335); lengte = np.maximum(lengte, .55 * kruin); lengte = np.where(g["deel_slurf"] > 0, .10, lengte); lengte = np.where(g["deel_oor"] > 0, .10, lengte); lengte = np.where(g["deel_staart"] > 0, .5, lengte)
    for _ in range(4): q = np.zeros(n); np.add.at(q, E[:, 0], lengte[E[:, 1]]); np.add.at(q, E[:, 1], lengte[E[:, 0]]); lengte = .5 * lengte + .5 * q / gr
    dicht = (1 - kaal) * np.where(g["deel_oor"] > 0, .6, 1)
    for naam, w in (("vacht_dichtheid", dicht), ("vacht_lengte", lengte * (1 - kaal))):
        v = o.vertex_groups.get(naam) or o.vertex_groups.new(name=naam)
        for i in range(n): v.add([i], float(np.clip(w[i], 0, 1)), "REPLACE")
    return dicht


def tand_uv(o):
    """Slagtanden zijn geveegde ringen van 56 punten: u rond de tand, v langs de lengte, op schaal."""
    me = o.data; n = 56; V = co(me); k = len(V) // n; mid = V.reshape(k, n, 3).mean(1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; uv = me.uv_layers.new(name="UVMap").data; omtrek = 2 * np.pi * .10
    for p in me.polygons:
        ids = [me.loops[i].vertex_index for i in p.loop_indices]
        for i, v in zip(p.loop_indices, ids):
            r, j = divmod(v, n)
            if len(ids) == 4: j = n if j == 0 and any(q % n == n - 1 for q in ids) else j; uv[i].uv = (.02 + omtrek / L[-1] * j / n * .96, .02 + .96 * L[r] / L[-1])
            else: a = 2 * np.pi * j / n; uv[i].uv = (.7 + (.25 if r else 0) * 0 + .08 * np.cos(a), (.8 if r else .2) + .08 * np.sin(a))


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--uvbeeld"); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve()
    if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
    o = bpy.data.objects["mammoet_huid"]; me = o.data; mr = o.modifiers["Multires"]; hoog = mr.total_levels; mr.show_viewport = False
    uitvouwen(o); mr.show_viewport = True; V, F, U = co(me), faces(me), uv_van(me); s, om, tel, vlak = meet(V, F, U); E = eilanden(U, F); holte = groep(o, "holte")[F].min(1) > 0; zicht = ~holte
    r = dict(eilanden=int(len(np.unique(E))), vulling_pct=round(100 * float((tel > 0).mean()), 1), overlap_pct=round(100 * float((tel > 1).sum() / (tel > 0).sum()), 3), omgeklapt=int(om.sum()),
             rek_p05=round(float(np.quantile(s[zicht, 1], .05)), 2), rek_p95=round(float(np.quantile(s[zicht, 0], .95)), 2), rek_max=round(float(s[zicht, 0].max()), 2), verhouding_p95=round(float(np.quantile(s[zicht, 0] / s[zicht, 1].clip(1e-6), .95)), 2),
             oppervlak_m2=round(float(vlak.sum()), 1), mm_per_pixel_8k=round(float(1000 * np.sqrt(vlak.sum() / (tel > 0).mean()) / 8192), 2)); print("UV", json.dumps(r))
    if a.uvbeeld:
        kl = np.zeros((*tel.shape, 4), np.float32); kl[..., 3] = 1; rng = np.random.default_rng(4); kleur = {e: .35 + .5 * rng.random(3) for e in np.unique(E)}; res = len(tel)
        for f, q in enumerate(U * res):
            x0, y0 = np.floor(q.min(0)).astype(int).clip(0, res - 1); x1, y1 = np.ceil(q.max(0)).astype(int).clip(1, res); X_, Y_ = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w = []
            for i in range(4): A, B = q[i], q[(i + 1) % 4]; w.append(((B[0] - A[0]) * (Y_ - A[1]) - (B[1] - A[1]) * (X_ - A[0])) / max(np.hypot(*(B - A)), 1e-9))
            w = np.array(w); w = w if np.median(w.sum(0)) > 0 else -w; k = w.min(0) > 0; kl[y0:y1, x0:x1][k, :3] = np.where(w.min(0)[k][:, None] < .9, .12, kleur[E[f]] * (1 if s[f, 0] < 1.6 or holte[f] else .4) if s[f, 0] < 1.6 or holte[f] else (.9, .15, .1))
        im = bpy.data.images.new("uv", res, res); im.pixels.foreach_set(kl.ravel()); im.filepath_raw = str(Path(a.uvbeeld).resolve()); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
    F_ = lambda k: (groep(o, k)[F] > 0).all(1)
    slot(o, "slijmvlies_voorbereid", (.42, .25, .22), .45, holte | (F_("deel_mond") & (co(me)[F].mean(1)[:, 0] / M.S + M.X0 > 341))); slot(o, "zool_voorbereid", (.25, .22, .19), .85, F_("deel_zool"))
    d = maskers(o); print("VACHT dichtheid gemiddeld %.2f, kaal %d van %d punten" % (d.mean(), (d < .02).sum(), len(d)))
    for z in "RL": tand_uv(bpy.data.objects["slagtand." + z])
    o.add_rest_position_attribute = True
    for m in [q for q in me.materials]: m.displacement_method = "BOTH"
    mr.levels, mr.sculpt_levels, mr.render_levels = 1, hoog, hoog; uit.with_suffix(".uv.json").write_text(json.dumps(r, indent=1), encoding="utf8"); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True)


if __name__ == "__main__": main()
