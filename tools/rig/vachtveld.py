"""Vacht die in de ene stand is gegroeid of gebakken naar de ruststand van een rig brengen, zonder iets opnieuw te laten groeien.

blender -b --factory-startup --python-exit-code 1 -P tools/rig/vachtveld.py -- UIT.npz SKELET.npz LAGEN.npz HUID.usdc [VERSCHIL.npz]

Per huidpunt: plek in de oude stand, plek in rust en de draaiing van de huid ertussen (uit de gladgestreken vorm, zodat rimpels de haren niet laten waaieren).
Rafelharen ontspringen halverwege een lange lok en hebben dus geen wortel op de huid. aan_lok() geeft ze de wortel van die lok, met een onzichtbaar beginstuk, anders blijft een plukje van de staart aan de bil hangen.
Een haar volgt zijn wortel star mee: lengte, krul en richting ten opzichte van de huid blijven gelijk. VERSCHIL = latere vormwijziging van de huid die de oude haren nog niet kennen.
"""
import sys
from pathlib import Path
import bpy, numpy as np
from mathutils.kdtree import KDTree
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))


def maak(uit, skel, lagen, usdc, verschil=None):
    import gewicht as GW; from correctie import Mush
    Z, G = np.load(skel), np.load(lagen); i = G["i2"]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.usd_import(filepath=str(Path(usdc).resolve())); d = next(o for o in bpy.data.objects if o.type == "MESH").data; P = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", P); A = P.reshape(-1, 3)[i].astype(float); B = Z["V3"][i].astype(float)
    net = GW.Net(B, G["f2"]); m = Mush(net, B, 12); Ra, Rb = m.assen(net.glad(A, 12)), m.assen(net.glad(B, 12)); R = np.einsum("vij,vkj->vik", Rb, Ra); R = net.glad(R, 10); U, _, V = np.linalg.svd(R); R = U @ V
    if verschil: A = A - np.load(verschil)["stap"][i]
    h = np.degrees(np.arccos(np.clip((np.trace(R, axis1=1, axis2=2) - 1) / 2, -1, 1))); print("VACHTVELD draaiing graden", np.percentile(h, [5, 50, 95, 100]).round(1), "verplaatsing cm", (np.percentile(np.linalg.norm(A - B, axis=1), [5, 50, 100]) * 100).round(1)); np.savez_compressed(uit, van=A.astype(np.float32), naar=B.astype(np.float32), F=G["f2"], R=R.astype(np.float32))


class Veld:
    def __init__(s, pad): Z = np.load(pad); s.F = Z["F"]; s.van, s.naar, s.R = (Z[k].astype(float) for k in ("van", "naar", "R")); s.t = KDTree(len(s.van)); [s.t.insert(p, i) for i, p in enumerate(s.van.tolist())]; s.t.balance()
    def __call__(s, x):
        """x = (haren, punten, 3); punt 0 is de wortel. Buren die in rust ver uit elkaar liggen horen bij een ander lichaamsdeel (staart tegen bil) en tellen niet mee."""
        w = x[:, 0].astype(float); q = [s.t.find_n(p, 4) for p in w.tolist()]; i = np.array([[a[1] for a in r] for r in q]); g = 1 / (np.array([[a[2] for a in r] for r in q]) + 5e-4) ** 2; ver = np.linalg.norm(s.naar[i] - s.naar[i[:, :1]], axis=2) > 2.5 * np.linalg.norm(s.van[i] - s.van[i[:, :1]], axis=2) + .004; g[ver] = 0; g /= g.sum(1, keepdims=True); R = s.R[i[:, 0]]; nw = (g[:, :, None] * (s.naar[i] + np.einsum("hkij,hkj->hki", s.R[i], w[:, None] - s.van[i]))).sum(1); return (np.einsum("hij,hpj->hpi", R, x - w[:, None]) + nw[:, None]).astype(np.float32)


def aan_lok(V, Xs, Rs, ks, los=.012):
    """Xs, Rs = per laag (haren*punten, 3) en stralen; ks = punten per haar. Wijzigt ter plekke; geeft het aantal rafelharen."""
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons(V.van.tolist(), V.F.tolist()); vlot, P, W = [], [], []
    for X, k in zip(Xs, ks):
        x = X.reshape(-1, k, 3); q = [(w, b.find_nearest(w)) for w in x[:, 0].tolist()]; d = np.array([(np.array(w) - np.array(p[0])) @ np.array(p[1]) if p[3] > los else 0. for w, p in q]); m = d > los; vlot.append(m); v = np.flatnonzero(~m); v = v[np.linalg.norm(x[v, -1] - x[v, 0], axis=1) > .06]; v = v[:: max(1, len(v) // 60000)]; P.append(x[v][:, 1:].reshape(-1, 3)); W.append(np.repeat(x[v, 0], k - 1, 0))
    P, W = np.concatenate(P), np.concatenate(W); s = max(1, len(P) // 900000); P, W = P[::s], W[::s]; t = KDTree(len(P)); [t.insert(p, i) for i, p in enumerate(P.tolist())]; t.balance(); ver = []
    for X, R, k, m in zip(Xs, Rs, ks, vlot):
        x, r = X.reshape(-1, k, 3), R.reshape(-1, k)
        if not m.any(): continue
        q = [t.find(p) for p in x[m, 0].tolist()]; ver += [a[2] for a in q]; w = W[[a[1] for a in q]]; g = np.linspace(0, k - 1, k - 2); i = np.minimum(g.astype(int), k - 2); f = g - i; o, ro = x[m], r[m]; x[m] = np.concatenate([w[:, None], o[:, :1], o[:, i] * (1 - f)[None, :, None] + o[:, i + 1] * f[None, :, None]], 1); r[m] = np.concatenate([0 * ro[:, :2], ro[:, i] * (1 - f) + ro[:, i + 1] * f], 1)
    print("RAFEL", [int(m.sum()) for m in vlot], "afstand tot ouderlok mm", (np.percentile(ver, [50, 95, 100]) * 1e3).round(1) if ver else ""); return sum(int(m.sum()) for m in vlot)


if __name__ == "__main__": maak(*sys.argv[sys.argv.index("--") + 1:])
