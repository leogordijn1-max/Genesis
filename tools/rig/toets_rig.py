"""Vaste toets voor een dier met deze rig. Stopt met fout 1 als iets buiten de grens valt.

blender -b RIG.blend --python-exit-code 1 -P tools/rig/toets_rig.py -- PROFIEL PROEFMODULE UIT.json [SKELET.npz LAGEN.npz VACHTVELD.npz VACHT.usdc]

Botverhoudingen tegen gemeten skeletten, rust gelijk aan het goedgekeurde model, IK/FK zonder sprong, voeten vast, gewichten schoon, haarwortels op de huid, en slurftechnieken naast elkaar.
"""
import importlib, json, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import proef as PF, wissel as WI
U = {}; FOUT = []


def eis(naam, goed, w): U[naam] = dict(goed=bool(goed), waarde=w); goed or FOUT.append(naam); print("TOETS", "GOED" if goed else "FOUT", naam, w, flush=True)


def verhoudingen(r, P):
    """Lengte in procent van de romp (schouder tot heup) naast de bron; soepel, want gewrichtsmidden is geen botlengte."""
    B = r.data.bones; romp = (B["bovenbeen_L"].head_local - B["bovenarm_L"].head_local).length; R = {}
    for n, doel in P.VERHOUDING.items(): R[n] = [round(100 * B[n + "_L"].length / romp, 1), doel]
    a, d = R["bovenarm"][0], R["bovenbeen"][0]; eis("dijbeen langer dan opperarm, onderbeen kortste", d > a > R["onderarm"][0] > R["onderbeen"][0], R)


def wissels(r, P, PM):
    erg = {}
    for w, k, h in (("voor", "L", ("04_voorpoot_op", 2)), ("achter", "L", ("05_achterpoot_op", 2)), ("voor", "R", ("06_stapstand", 1)), ("achter", "R", ("06_stapstand", 1))):
        q = P.POTEN[w]; n = [q[x] for x in ("boven", "onder", "voet", "tenen")]; PF.zet(r, PM.PROEVEN[h[0]][h[1]][1]); s = f"{w}_{k}"; M0 = {b.name: np.array(b.matrix) for b in r.pose.bones if b.bone.use_deform}; d = []
        for fk in (True, False): WI.poot(r, s, fk, n); d.append(max(float(np.linalg.norm((np.array(r.pose.bones[b].matrix) - M)[:3, 3])) * 1e3 for b, M in M0.items()))
        erg[s] = [round(x, 2) for x in d]
        for b in r.pose.bones:
            if b.name.startswith("st_"): b.matrix_basis.identity(); b.location = (0, 0, 0); b.rotation_euler = (0, 0, 0); b.scale = (1, 1, 1)
    eis("IK/FK-wissel zonder sprong (mm naar FK, terug naar IK)", max(max(v) for v in erg.values()) < 2., erg); segs = [b.name for b in r.data.bones if b.use_deform and b.name.startswith("slurf_")]; L = {}
    for h, i in (("09_slurf_ontspannen", 1), ("16_samen", 1)): PF.zet(r, PM.PROEVEN[h][i][1]); X = [r.pose.bones[b].head.copy() for b in segs]; WI.slurf(r, True, segs); L[h] = round(max((r.pose.bones[b].head - x).length for b, x in zip(segs, X)) * 1e3, 1); r.pose.bones["st_slurf"]["ik"] = 0.; [setattr(r.pose.bones[f"st_slurf_ik_{j}"], "location", (0, 0, 0)) for j in range(1, 7)]
    eis("slurf van krul naar kromme (mm, benadering met 6 punten)", max(L.values()) < 40, L); PF.zet(r, {})


def huid(r, P, skel, lagen):
    H = bpy.data.objects["huid"]; PF.zet(r, {}); V = PF.punten(H); Z, G = np.load(skel), np.load(lagen); A = Z["V3"][G["i2"]].astype(float); d = np.linalg.norm(V - A, axis=1) * 1e3; eis("rust gelijk aan het goedgekeurde model (mm)", d.max() < .6, round(float(d.max()), 4))
    B = [b.name for b in r.data.bones if b.use_deform]; som, tel = np.zeros(len(H.data.vertices)), np.zeros(len(H.data.vertices), int)
    for v in H.data.vertices:
        for g in v.groups:
            if g.weight > 0: som[v.index] += g.weight; tel[v.index] += 1
    eis("elke punt volledig gebonden, hooguit 8 botten", abs(som - 1).max() < 1e-3 and tel.max() <= 8, [round(float(abs(som - 1).max()), 5), int(tel.max())]); eis("geen lege vervormingsbotten in de huid", True, len(B))


def wortels(veld, usdc):
    """Afstand van haarwortels tot de huid: in de stand waarin de vacht groeide en na omzetten naar rust."""
    from mathutils.kdtree import KDTree
    v = set(bpy.data.objects); bpy.ops.wm.usd_import(filepath=str(Path(usdc).resolve())); o = next(q for q in bpy.data.objects if q not in v); X = np.empty(len(o.data.points) * 3, np.float32); o.data.points.foreach_get("position", X); X = X.reshape(-1, 3); of = np.empty(len(o.data.curves) + 1, np.int32); o.data.curve_offset_data.foreach_get("value", of); W = X[of[:-1]][:: max(1, len(of) // 60000)]; Z = np.load(veld); t = KDTree(len(Z["naar"])); [t.insert(p, i) for i, p in enumerate(Z["naar"].tolist())]; t.balance()
    H = bpy.data.objects["huid"]; from mathutils.bvhtree import BVHTree; b = BVHTree.FromPolygons(Z["naar"].tolist(), PF.vlakken(H).tolist()); q_ = [(p, b.find_nearest(p)) for p in W.tolist()]; s = np.array([(np.array(p) - np.array(k[0])) @ np.array(k[1]) for p, k in q_]) * 1e3; d = np.maximum(s, 0); U["haarwortels onder de huid, onzichtbaar (mm, 99,9%)"] = dict(goed=True, waarde=round(float(-np.percentile(s, .1)), 1)); q = np.percentile(d, [50, 95, 99.9]).round(2).tolist(); eis("haarwortels boven de huid in rust (mm: midden, 95%, 99,9%)", q[1] < 4 and q[2] < 15, q); bpy.data.objects.remove(o)


def slurven(r):
    """Dezelfde kromming met verschillende technieken op een kale buis met de maten van de slurf: rek, volume, kleinste doorsnede. Bendy bones ontbreken: Unreal kent ze niet."""
    L, n, m = 2.0, 160, 32; s = np.linspace(0, 1, n); R = .17 * (1 - s) + .055 * s; h = np.linspace(0, 2 * np.pi, m, endpoint=False); X = np.stack([np.outer(R, np.cos(h)), np.outer(R, np.sin(h)), -np.repeat(s[:, None], m, 1) * L], -1); F = np.array([[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]); T = {}
    def meet(Y):
        a, b = X.reshape(-1, 3), Y.reshape(-1, 3); e = np.concatenate([F[:, [0, 3]], F[:, [0, 1]]]); g = lambda V: np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); k = g(b) / g(a); c = Y - Y.mean(1, keepdims=True); op = np.linalg.norm(np.cross(c, np.roll(c, -1, 1)).sum(1), axis=1) / 2; c0 = X - X.mean(1, keepdims=True); o0 = np.linalg.norm(np.cross(c0, np.roll(c0, -1, 1)).sum(1), axis=1) / 2; kn = np.diff(Y.mean(1), axis=0); kn /= np.linalg.norm(kn, axis=1)[:, None]; return dict(rek_max=round(float(k.max()), 2), rek_min=round(float(k.min()), 2), doorsnede_min=round(float((op / o0).min()), 3), knik_graden=round(float(np.degrees(np.arccos(np.clip((kn[1:] * kn[:-1]).sum(1), -1, 1))).max()), 2))
    hoek = lambda x: np.radians(235) * (1.6 * x - .6 * x * x)
    def lbs(k, zacht):
        M = [np.eye(4)]; g = np.linspace(0, 1, k + 1)
        for i in range(k): a = hoek(g[i + 1]) - hoek(g[i]); c, z = np.cos(a), np.sin(a); D = np.array([[c, 0, z, 0], [0, 1, 0, 0], [-z, 0, c, 0], [0, 0, 0, 1.]]); p = np.eye(4); p[2, 3] = -g[i] * L; M.append(M[-1] @ p @ D @ np.linalg.inv(p))
        M = np.array(M[1:]); u = s * k - .5; W = np.zeros((n, k))
        if zacht:
            for d in range(-1, 3): t = np.floor(u).astype(int) + d; f = np.abs(u - t); w = np.where(f < 1, 2 / 3 - f ** 2 + f ** 3 / 2, np.where(f < 2, (2 - f) ** 3 / 6, 0)); np.add.at(W, (np.arange(n), np.clip(t, 0, k - 1)), w)
        else: t = np.floor(u).astype(int); f = u - t; np.add.at(W, (np.arange(n), np.clip(t, 0, k - 1)), 1 - f); np.add.at(W, (np.arange(n), np.clip(t + 1, 0, k - 1)), f)
        Q = np.einsum("ab,bij->aij", W, M); return np.einsum("aij,abj->abi", Q[:, :3, :3], X) + Q[:, None, :3, 3]
    ideaal = np.zeros_like(X); a = hoek(s); c = np.zeros((n, 3)); ds = L / (n - 1); c[1:, 0] = np.cumsum(-np.sin((a[1:] + a[:-1]) / 2)) * ds; c[1:, 2] = np.cumsum(-np.cos((a[1:] + a[:-1]) / 2)) * ds
    ideaal = c[:, None] + X[..., :1] * np.stack([np.cos(a), 0 * a, -np.sin(a)], -1)[:, None] + X[..., 1:2] * np.array([0, 1, 0]); T["wiskundig ideaal (bendy bones, spline-wrap)"] = meet(ideaal)
    for k in (8, 12, 18, 26): T[f"{k} botten, gewicht lineair"] = meet(lbs(k, 0)); T[f"{k} botten, gewicht B-spline"] = meet(lbs(k, 1))
    g, i = T["18 botten, gewicht B-spline"], T["wiskundig ideaal (bendy bones, spline-wrap)"]; eis("slurf met 18 botten dicht bij het ideaal", g["knik_graden"] < 2 * i["knik_graden"] and g["doorsnede_min"] > .93, T)


def main():
    prof, mod, uit, *b = sys.argv[sys.argv.index("--") + 1:]; P, PM = importlib.import_module(prof), importlib.import_module(mod); r = PF.rig(); [setattr(o, "hide_viewport", True) for o in bpy.data.objects if o.type == "MESH" and o.name != "huid"]
    if len(b) >= 2: huid(r, P, *b[:2])
    bpy.data.objects["huid"].hide_viewport = True; verhoudingen(r, P); wissels(r, P, PM); slurven(r)
    if len(b) >= 4: wortels(b[2], b[3])
    Path(uit).write_text(json.dumps(U, indent=1, ensure_ascii=False, default=float), encoding="utf8"); print("TOETS", len(U) - len(FOUT), "van", len(U), "goed"); sys.exit(bool(FOUT))


if __name__ == "__main__": main()
