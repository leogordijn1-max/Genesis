"""Overdracht van een volledige vacht, deel 1 (Blender): haren uit een bakbestand lezen en als kale arrays bewaren. Verandert het bronbestand niet.

blender -b DIER-bak-vol.blend --python-exit-code 1 -P tools/unreal/vacht_uit.py -- UITMAP

Verwacht uitgerekende CURVES-objecten 'vacht_<laag>' met vacht_pigment, vacht_rood, vacht_toeval en vacht_stof per haar, en een mesh 'huid'. Schrijft per laag
<laag>.npz (X in m, straal in m, P = pigment/rood/toeval/stof), huid.npz (hoekpunten en normalen) en licht.npz: het deel van de hemel dat elke
plek in de vacht nog ziet. Dat laatste komt uit de volledige vacht, dus een dunnere realtime vacht houdt de diepte van het origineel.
"""
import json, sys, time
from pathlib import Path
import bpy, numpy as np

CEL = .02


def lees(o, naam, soort="value", c=1):
    a = o.data.attributes[naam]; q = np.empty(len(a.data) * c, np.float32); a.data.foreach_get(soort, q); return q


def lichtraster(lagen, V, N, cel=CEL):
    """Uitdoving per cel uit haaroppervlak, daarna door het raster kijken in 26 richtingen. Boven telt zwaarder dan onder (sneeuw kaatst wel wat terug)."""
    lo = V.min(0) - .45; hi = V.max(0) + .45; n = np.ceil((hi - lo) / cel).astype(int); S = np.zeros(int(n.prod()), np.float32); plat = lambda P: np.ravel_multi_index(np.clip(((P - lo) / cel).astype(int), 0, n - 1).T, n)
    for X, r in lagen:
        d = np.linalg.norm(np.diff(X, axis=1), axis=2); M = (X[:, 1:] + X[:, :-1]) / 2; w = d * (r[:, 1:] + r[:, :-1]) * np.pi / 4; S += np.bincount(plat(M.reshape(-1, 3)), w.ravel(), len(S)).astype(np.float32)
    S /= cel ** 3
    for diep in (.01, .03, .05): S[np.unique(plat(V - N * diep))] = 400.
    S = S.reshape(n); som = np.zeros_like(S); tot = 0.
    for r in np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]):
        lang = np.linalg.norm(r); gew = max(.12, .45 + .55 * r[2] / lang); T = np.zeros_like(S); stap = lang * cel
        for i in range(1, 19):          # verschoven som langs de straal
            q = np.roll(S, tuple(-r * i), (0, 1, 2)); T += q
        som += gew * np.exp(-T * stap); tot += gew
    return dict(L=(som / tot).astype(np.float32), lo=lo.astype(np.float32), cel=np.float32(cel), S=S.astype(np.float32))


def main():
    uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve(); uit.mkdir(parents=True, exist_ok=True); t0 = time.time(); lagen = []; feit = {}
    h = bpy.data.objects["huid"].data; V = np.empty(len(h.vertices) * 3, np.float32); h.vertices.foreach_get("co", V); N = np.empty_like(V); h.vertices.foreach_get("normal", N); V, N = V.reshape(-1, 3), N.reshape(-1, 3); np.savez(uit / "huid.npz", V=V, N=N)
    for o in sorted((q for q in bpy.data.objects if q.type == "CURVES" and q.name.startswith("vacht_")), key=lambda q: q.name):
        n = len(o.data.curves); X = lees(o, "position", "vector", 3); k = len(X) // 3 // n; X = X.reshape(n, k, 3); r = lees(o, "radius").reshape(n, k); P = np.stack([lees(o, "vacht_" + q) for q in ("pigment", "rood", "toeval", "stof")], 1); naam = o.name[6:]
        for q, a in (("X", X), ("r", r), ("P", P)): np.save(uit / f"{naam}_{q}.npy", a)
        lagen.append((X, r)); feit[naam] = dict(haren=n, punten=k, dekking_m2=round(float((np.linalg.norm(np.diff(X, axis=1), axis=2) * (r[:, 1:] + r[:, :-1])).sum()), 2)); print("LAAG", naam, feit[naam], round(time.time() - t0), "s", flush=True)
    G = lichtraster(lagen, V, N); np.savez(uit / "licht.npz", **G); print("LICHT", G["L"].shape, np.percentile(G["L"], [1, 10, 50]).round(3), round(time.time() - t0), "s"); (uit / "bron.json").write_text(json.dumps(dict(bestand=Path(bpy.data.filepath).name, lagen=feit), indent=1), encoding="utf8")


main()
