"""Keuring van een dier, los van de soort: is de huid gesloten, klopt de maat, waar raakt het dier de grond, steken delen door elkaar?

blender -b DIER.blend --python-exit-code 1 -P tools/genesis/keuring.py -- UIT.json --wezen mammoet [--huid huid] [--collectie NAAM] [--delen slagtand.L,slagtand.R]
De eisen komen uit KEUR in het wezenprofiel. Stopt met een fout als een eis niet gehaald wordt. Meet het net zoals het in het bestand staat, inclusief vormsleutels.
"""
import numpy as np


def punten(o, dg=None):
    """Wereldcoordinaten en vlakken van een object, met de actieve vormsleutels en zonder onderverdeling."""
    import bpy
    d = o.data; n = len(d.vertices); v = np.empty(n * 3); k = d.shape_keys
    if k:
        basis = np.empty(n * 3); k.reference_key.data.foreach_get("co", basis); som = basis.copy(); q = np.empty(n * 3)
        for s in k.key_blocks[1:]:
            if s.value and not s.mute: s.data.foreach_get("co", q); som += s.value * (q - basis)
        v = som
    else: d.vertices.foreach_get("co", v)
    M = np.array(o.matrix_world); lus = np.empty(len(d.loops), np.int64); d.loops.foreach_get("vertex_index", lus); tot = np.empty(len(d.polygons), np.int64); d.polygons.foreach_get("loop_total", tot); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], [lus[a:b] for a, b in zip(np.cumsum(tot) - tot, np.cumsum(tot))] if len(set(tot.tolist())) > 1 else lus.reshape(len(tot), -1)


def net(V, F):
    """Open randen, ribben met meer dan twee vlakken, losse delen, inhoud, deel vierhoeken. Open randen horen soms zo: ogen, neus, mond."""
    groepen = {}
    for f in F if isinstance(F, list) else [F]: groepen.setdefault(f.shape[-1], []).append(np.atleast_2d(f))
    E, inhoud, vier, tel = [], 0., 0, 0; lab = np.arange(len(V))
    delen = [np.concatenate(q) for q in groepen.values()]; mid = V.mean(0)
    for f in delen:
        E.append(np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1)); tel += len(f); vier += len(f) * (f.shape[1] == 4)
        for i in range(1, f.shape[1] - 1): inhoud += float(np.einsum("ij,ij->i", V[f[:, 0]] - mid, np.cross(V[f[:, i]] - mid, V[f[:, i + 1]] - mid)).sum() / 6)
    k, keer = np.unique(np.concatenate(E), axis=0, return_counts=True)
    while True:
        nieuw = lab.copy(); np.minimum.at(nieuw, k[:, 0], lab[k[:, 1]]); np.minimum.at(nieuw, k[:, 1], lab[k[:, 0]]); nieuw = nieuw[nieuw]
        if (nieuw == lab).all(): break
        lab = nieuw
    return dict(punten=len(V), vlakken=tel, vierhoeken=round(vier / tel, 4), open_randen=int((keer == 1).sum()), niet_manifold=int((keer > 2).sum()), delen=len(np.unique(lab[np.unique(k)])), inhoud_m3=round(inhoud, 3), ongeldige_punten=int((~np.isfinite(V)).any(1).sum()))


def contact(V, hoogte=.045, cel=.03, vanaf_x=-1e9):
    """Losse contactplekken met de grond: aantal, midden, maat en laagste punt."""
    import genesis
    q = V[(V[:, 2] < hoogte) & (V[:, 0] > vanaf_x)]; return [dict(midden=[round(float(x), 3) for x in q[i, :2].mean(0)], maat=[round(float(x), 3) for x in np.ptp(q[i, :2], 0)], laagste_mm=round(float(q[i, 2].min()) * 1000, 1), punten=len(i)) for i in genesis.haal("wereld/afdruk").groepen(q, cel)]


def doorsteek(A, B, stap=1):
    """Hoeveel punten van A liggen binnen het gesloten oppervlak B (V, F), en de kleinste afstand van buiten."""
    from mathutils.bvhtree import BVHTree
    b = BVHTree.FromPolygons(B[0].tolist(), [list(map(int, f)) for f in B[1]]); r = [(p, b.find_nearest(p)) for p in A[::stap].tolist()]; binnen = np.array([(np.array(p) - np.array(q[0])) @ np.array(q[1]) < 0 for p, q in r]); d = np.array([q[3] for _, q in r]); return dict(binnen=int(binnen.sum()), kleinste_afstand_mm=round(float(d[~binnen].min()) * 1000, 1) if (~binnen).any() else None)


def keur(V, F, eis, stand=None):
    """Meet en vergelijkt met de eisen. Geeft (meting, lijst met fouten)."""
    m = net(V, F); m.update(hoogte=round(float(np.ptp(V[:, 2])), 3), breedte=round(float(np.ptp(V[:, 1])), 3), lengte=round(float(np.ptp(V[:, 0])), 3), laagste=round(float(V[:, 2].min()), 4)); z = (stand or {}).get("zool", {}); m["contact"] = contact(V, z.get("hoogte", .045), vanaf_x=z.get("vanaf_x", -1e9)); m["voeten"] = len(m["contact"])
    if "schoft_x" in eis: a, b = eis["schoft_x"]; m["schoft"] = round(float(V[(V[:, 0] > a) & (V[:, 0] < b), 2].max()), 3)
    fout = [f"{k} = {m[k]}, verwacht {w}" for k, w in eis.items() if k in m and not (w[0] <= m[k] <= w[1] if isinstance(w, tuple) else m[k] == w)]
    fout += [f"{k} = {m[k]}" for k in ("niet_manifold", "ongeldige_punten") if m[k]]
    if abs(m["laagste"]) > .004: fout.append(f"laagste punt op {m['laagste']} m, zolen horen op 0")
    return m, fout


def main():
    import argparse, json, sys
    from pathlib import Path
    import bpy
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import genesis
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--wezen", required=True); p.add_argument("--huid", default="huid"); p.add_argument("--delen", default=""); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); w = genesis.creature(a.wezen)
    V, F = punten(bpy.data.objects[a.huid]); m, fout = keur(V, F, w.KEUR, w.STAND)
    for d in filter(None, a.delen.split(",")): m["doorsteek_" + d] = doorsteek(punten(bpy.data.objects[d])[0], (V, F), 5)
    m["fouten"] = fout; Path(a.uit).write_text(json.dumps(m, indent=1), encoding="utf8"); print("KEURING", json.dumps(m, ensure_ascii=False))
    if fout: raise SystemExit("Keuring faalt: " + "; ".join(fout))


if __name__ == "__main__": main()
