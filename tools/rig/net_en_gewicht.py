"""Stap 1 van de rig: animatienet, skelet en gewichten.

blender -b ONTWERP.blend --python-exit-code 1 -P tools/rig/net_en_gewicht.py -- UIT.blend PROFIEL LAGEN.npz HUID.usdc

Haalt uit het ontwerp de ruststand, neemt laag 2 (en 1 en 0 als lichtere standen), legt het gebakken reliëf erin en maakt het skelet met gewichten.
"""
import importlib, json, sys
from pathlib import Path
import bpy, numpy as np
sys.dont_write_bytecode = True; HIER = Path(__file__).resolve().parent; sys.path[:0] = [str(HIER), str(HIER / "profielen")]
import skelet as SK, gewicht as GW
from gewicht import zacht


def co(k, n): a = np.empty(n * 3, np.float32); k.foreach_get("co", a); return a.reshape(-1, 3).astype(float)


def normalen(V, F):
    n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); r = np.zeros_like(V)
    for i in range(4): np.add.at(r, F[:, i], n)
    return r / np.maximum(np.linalg.norm(r, axis=1), 1e-12)[:, None]


def relief(G, S, usdc):
    """Verplaatsing langs de normaal die al in het gebakken net zit (stand 'stap'); de punten van laag 3 staan daar vooraan."""
    v = set(bpy.data.objects); bpy.ops.wm.usd_import(filepath=str(Path(usdc).resolve())); o = next(q for q in bpy.data.objects if q not in v and q.type == "MESH"); P = co(o.data.vertices, len(o.data.vertices))[:len(S)]; k = o.data.attributes["displayColor"]; c = np.empty(len(k.data) * 4, np.float32); k.data.foreach_get("color", c); c = c.reshape(-1, 4)[:len(S)]
    [bpy.data.objects.remove(q) for q in set(bpy.data.objects) - v]; D = P - S; h = (D * normalen(S, G["f3"])).sum(1); print("RELIEF mm", (np.percentile(h, [0, 5, 50, 95, 100]) * 1e3).round(1), "rest", round(float(np.percentile(np.linalg.norm(D, axis=1) - np.abs(h), 99) * 1e3), 2)); return h, c


def slurfveld(net, P, g):
    """Veld 0 (wortel) tot 1 (punt) over de slurf, op de lichtste laag."""
    x, y, z = net.V.T; mid = np.interp(z, [.4, 1.4, 2.0, 2.4], [-.115, -.09, -.03, -.01]); kas = net.ver(g["g_deel_kas"] > .5); mond = net.ver(g["g_deel_mond"] > .5); kies = (g["g_deel_slurf"] > .5) | ((x < -2.0) & (z > 1.5) & (z < 2.36) & (np.abs(y - mid) < .24) & (kas > .05) & (mond > .05)); a, b = net.E.T; rand = np.zeros(net.n, bool); rand[a[~kies[b]]] = 1; rand[b[~kies[a]]] = 1; rand &= kies
    top = kies & (z > .42) & (z < .62) & (x > -2.26); w = top * 1.; return SK.veld(net.n, net.E, rand | top, w, kies), kies, kas


def gewichten(rig, P, G, V1, slurf):
    net = GW.Net(V1, G["f1"]); x, y, z = V1.T; g = {k: GW.mee(G[k].astype(float), G["p1"]) for k in G.files if k.startswith("g_")}; D = {b.name: b for b in rig.data.bones}; twee = lambda *n: [f"{a}_{k}" for a in n for k in "LR"]
    romp = ["bekken", "lende_1", "lende_2", "borst_1", "borst_2", "borst_3", "nek_1", "nek_2", "kop", "kaak"]; staart = [b for b in D if b.startswith("staart")]
    W, leeg = GW.warmte(net, rig, romp + staart + twee("schouderblad", "bovenarm", "onderarm", "middenhand", "bovenbeen", "onderbeen", "middenvoet")); W = {b: net.glad(W.get(b, np.zeros(net.n)), 4) for b in D}
    som = sum(W.values()); leeg = som < .5          # holten (mond, neus) krijgen geen warmte: neem de dichtstbijzijnde huid
    if leeg.any():
        from mathutils.kdtree import KDTree
        vol = np.flatnonzero(~leeg); t = KDTree(len(vol)); [t.insert(net.V[i], j) for j, i in enumerate(vol)]; t.balance(); bij = vol[[t.find(p)[1] for p in net.V[leeg]]]
        for b in W: W[b][leeg] = W[b][bij]
        som = sum(W.values())
    W = {b: w / som for b, w in W.items()}
    # het schouderblad glijdt onder de huid: nooit helemaal vast, het zwaartepunt van de spiermassa zit achter en boven het gewricht
    for k in "LR": w = W[f"schouderblad_{k}"]; r = w * .18; W[f"schouderblad_{k}"] = w - r; W["borst_3"] += r * .5; W["borst_2"] += r * .5
    kop = ["kop"]; kopdeel = zacht(-x, 1.42, 1.70) * zacht(z, 1.2, 1.7); som = sum(W.values())
    # kaak: alleen de onderkant achter de slurf
    m = net.glad((g["g_deel_mond"] < .5) * zacht(-x, 1.48, 1.62) * (1 - zacht(z + .55 * (x + 1.75), 1.98, 2.10)) * (np.abs(y + .02) < .26) * (x > -2.12) * (g["g_deel_kas"] < .1) * (g["g_deel_slurf"] < .5), 6)
    W["kop"], W["kaak"] = W["kop"] + W["kaak"], W["kaak"] * 0
    for b in W:
        if b not in ("kaak",): W[b] = W[b] * (1 - m)
    W["kaak"] = m * som
    # nek: lange, zachte overgang tussen borst, nek en kop, ook achter het oor
    zone = zacht(-x, .75, 1.0) * (1 - zacht(-x, 1.62, 1.80)) * zacht(z, 1.55, 1.9); rij = ("borst_2", "borst_3", "nek_1", "nek_2", "kop"); q = net.glad(np.stack([W[b] for b in rij], 1), 45, zone); [W.__setitem__(b, q[:, i]) for i, b in enumerate(rij)]; som = sum(W.values()); W = {b: w / som for b, w in W.items()}
    # oren
    for k, s in (("L", -1), ("R", 1)):
        o = net.glad(g[f"g_oorschelp.{k}"].astype(float), 3); a, b_ = zacht(z, 2.60, 2.74), 1 - zacht(z, 2.48, 2.60); ver = zacht(s * y, .40, .50)
        for b in W: W[b] = W[b] * (1 - o)
        W[f"oor_1_{k}"] = o * (1 - ver * np.maximum(a, b_)); W[f"oor_boven_{k}"] = o * ver * a; W[f"oor_onder_{k}"] = o * ver * b_
        for d in ("boven", "onder"):
            q = net.glad(g[f"g_lid_{d}.{k}"].astype(float), 1)
            for b in W: W[b] = W[b] * (1 - q)
            W[f"lid_{d}_{k}"] = q
    # slurf
    u, kies, kas, L, val, gr = slurf; u1 = GW.mee(u, G["p1"]); s = np.interp(u1, val, L); in_ = GW.mee(kies * 1., G["p1"]); kas1 = GW.mee(np.minimum(kas, 1.), G["p1"]); begin = net.glad(in_ * zacht(s, .02, .34) * zacht(kas1, .055, .13), 8)
    sk = GW.keten(s, gr); n = len(sk); namen = [f"{P.SLURF['naam']}_{i + 1:02d}" for i in range(n)]
    for b in W: W[b] = W[b] * (1 - begin)
    for b, w in zip(namen, sk): W[b] = begin * w
    grijppunt(net, W, namen, P.GRIJPPUNT)
    # poten: scharnieren korter, zool plat en apart
    for voor, (bo, on, vo, te, ku) in dict(voor=("bovenarm", "onderarm", "middenhand", "tenen_v", "kussen_v"), achter=("bovenbeen", "onderbeen", "middenvoet", "tenen_a", "kussen_a")).items():
        for k in "LR":
            GW.scherp(W, [f"{bo}_{k}"], [f"{on}_{k}"], .55); zj = np.array(D[f"{vo}_{k}"].head_local)[2]; w0 = W[f"{on}_{k}"] + W[f"{vo}_{k}"]; tv = 1 - zacht(z, zj - .17, zj + .15); W[f"{on}_{k}"], W[f"{vo}_{k}"] = w0 * (1 - tv), w0 * tv; w = W[f"{vo}_{k}"]; t0, t1 = (-.86, -1.05) if voor == "voor" else (1.22, 1.03); t = zacht(-x, -t0, -t1) * (1 - zacht(z, .10, .30)); h = (1 - zacht(z, .02, .15)) * (1 - t); W[f"{te}_{k}"], W[f"{ku}_{k}"], W[f"{vo}_{k}"] = w * t, w * h, w * (1 - t) * (1 - h)
    bu = net.glad((1 - zacht(z, 1.05, 1.75)) * zacht(x, -.45, -.05) * (1 - zacht(x, .55, .85)) * (1 - sum(W[f"{b}_{k}"] for b in ("bovenarm", "bovenbeen") for k in "LR")).clip(0, 1), 12) * .8
    for b in W: W[b] = W[b] * (1 - bu)
    W["buik"] = bu
    for h, (a, b) in P.HALF.items():
        for k in "LR": GW.half(W, a if a in W else f"{a}_{k}", f"{b}_{k}", f"{h}_{k}")
    return net, W, begin, s


def grijppunt(net, W, slurf, Q):
    """Verdeelt het einde van de slurf over palm en vingers. Elke vinger heeft haar eigen grens, zodat de huid ertussen bij de palm blijft; breed in de palm, smal bij de toppen: overal breed rekt minder, maar dan volgt een top haar bot maar half en grijpt zij in de lucht."""
    tot = np.maximum(sum(W.values()), 1e-6)          # de spline van GW.keten telt aan het einde op tot 0,63; zonder dit volgen de toppen hun bot maar voor 55%
    for n in W: W[n] = W[n] / tot
    X = net.V - np.array(Q["oorsprong"]); a, b = X @ np.array(Q["as_"]), X @ np.array(Q["rug"]); poort = zacht(sum(W[n] for n in slurf[-3:]), *Q["poort"]); namen = []; G = []; half = np.interp(a, Q["grens_a"], Q["grens_half"])
    for i, (n, q) in enumerate(Q["vingers"].items()):
        w = zacht((b - np.interp(a, Q["grens_a"], q["grens"])) * (1 if i == 0 else -1), -half, half) * zacht(a, *Q["begin"]) * poort; k = GW.keten_kort(a, list(q["gewricht"])); som = sum(k); namen += [f"{n}_{j + 1}" for j in range(len(k))]; G += [w * v / som for v in k]
    G = np.stack(G, 1); som = G.sum(1, keepdims=True); G /= np.maximum(som, 1); G = net.glad(G, Q["glad"]); rest = 1 - G.sum(1)
    for n in W: W[n] = W[n] * rest
    for n, g in zip(namen, G.T): W[n] = g


def main():
    uit, prof, lagen, usdc = sys.argv[sys.argv.index("--") + 1:]; P = importlib.import_module(prof); G = np.load(lagen); o = bpy.data.objects["huid"]; K = o.data.shape_keys.key_blocks; n = len(o.data.vertices); R, S = co(K["rust"].data, n), co(K["stap"].data, n); h, kleur = relief(G, S, usdc); Nr = normalen(R, G["f3"]); V3 = R + Nr * h[:, None]
    net0 = GW.Net(V3[G["i0"]], G["f0"]); u, kies, kas = slurfveld(net0, P, G); C, L, val = SK.hartlijn(net0.V, u, kies & (u > .0) & (u < .97)); n0, S0 = P.SLURF["vast"], P.SLURF; g0 = np.linspace(0, L[-1], S0["deling"] + 1); gr = np.r_[g0[:n0 + 1], np.linspace(g0[n0], g0[-1], S0["aantal"] - n0 + 1)[1:]]; X = np.stack([np.interp(gr, L, C[:, i]) for i in range(3)], 1); print("SLURF lengte", L[-1].round(3), "begin", X[0].round(3), "eind", X[-1].round(3))
    X[n0 + 1:] = S0["einde"]; r = np.gradient(X, axis=0); z = [tuple(np.cross([0, 1., 0], r[i])) for i in range(len(r))]
    # as die bij een hangende slurf naar voren wijst en met de krul meedraait
    extra = SK.keten("slurf", "kop", X, [tuple(-np.array(q)) if q[0] > 0 and i < 4 else q for i, q in enumerate(z)][:-1]); laatst = f"slurf_{P.SLURF['aantal']:02d}"
    Q = P.GRIJPPUNT; o_, a_, b_ = (np.array(Q[k], float) for k in ("oorsprong", "as_", "rug"))
    for n_, q in Q["vingers"].items(): extra.update({k: (ou if i else laatst, h, s, (1, 0, 0)) for i, (k, (ou, h, s, _)) in enumerate(SK.keten_los(n_, [tuple(o_ + a_ * u + b_ * v) for u, v in q["knopen"]]).items())})
    extra.update(SK.keten("staart", "bekken", P.STAART["punten"], (-1, 0, 0)))
    for k in "LR": q = bpy.data.objects["oog." + k]; e = co(q.data.shape_keys.key_blocks["rust"].data if q.data.shape_keys else q.data.vertices, len(q.data.vertices)); m = (e.min(0) + e.max(0)) / 2 if not q.matrix_world.translation.length else None; W_ = np.array(q.matrix_world); e = e @ W_[:3, :3].T + W_[:3, 3]; m = (e.min(0) + e.max(0)) / 2; zij = -1 if k == "L" else 1; extra[f"oog_{k}"] = ("kop", tuple(m), tuple(m + np.array([-.25, 1., 0]) * zij * np.array([zij, 1, 1]) * .06), OP); [extra.__setitem__(f"lid_{w}_{k}", ("kop", tuple(m), tuple(m + np.array([-.25 * zij, 1., t]) * zij * np.array([1, 1, zij]) * .05), OP)) for w, t in (("boven", .4), ("onder", -.4))]
    bestaand = set(bpy.data.objects); rig = SK.bouw("skelet", P, extra); V1 = V3[G["i1"]]; net, W, begin, s = gewichten(rig, P, G, V1, (u, kies, kas, L, val, gr)); namen = [b.name for b in rig.data.bones if b.use_deform and W.get(b.name) is not None and W[b.name].max() > .01]; A1 = GW.beperk(W, namen); print("BOTTEN", len(rig.data.bones), "met huid", len(namen), "som", A1.sum(1).min().round(3))
    A2 = GW.beperk(dict(zip(namen, GW.mee(A1, G["p2"]).T)), namen); np.savez_compressed(Path(uit).with_suffix(".npz"), namen=np.array(namen), A1=A1.astype(np.float32), A2=A2.astype(np.float32), V3=V3.astype(np.float32), rust=R.astype(np.float32), stap=S.astype(np.float32), relief=h.astype(np.float32), kleur=kleur, begin=begin, slurf_s=s, grenzen=gr)
    J = {b.name: dict(ouder=b.parent.name if b.parent else None, M=np.array(b.matrix_local).tolist(), lengte=b.length) for b in rig.data.bones}; Path(uit).with_suffix(".json").write_text(json.dumps(J), encoding="utf8")
    [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q != rig]; bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(Path(uit).resolve()), compress=True); print("KLAAR", uit)


OP = (0, 0, 1)
if __name__ == "__main__": main()
