"""Vouwt de huidmouw rond elke slagtand uit op een vrij stuk van de kopkaart. In de retopologie bleef die mouw op een punt staan, zodat hij overal een en dezelfde pixel kreeg: een gladde, donkere band.

blender -b BAK.blend --factory-startup --python-exit-code 1 -P tools/mammoet/kasuv.py -- UIT.blend UV.npz LAGEN.npz          rekent en bewaart de kaart ook los
blender -b ONTWERP.blend --factory-startup --python-exit-code 1 -P tools/mammoet/kasuv.py -- UIT.blend UV.npz              zet dezelfde kaart in een ander bestand met hetzelfde net

Vindt zelf alle vlakken zonder oppervlak op de kaart, buiten het slijmvlies. Per mouw: ringen tellen vanaf de zichtbare rand, hoek uit de volgorde langs die rand.
Schaal gelijk aan de huid ernaast; dieper dan 6 cm samengedrukt, want dat zit in de kop. Naad en laatste ring vallen op punten van het grofste net (lagen.npz), anders overspannen vlakken van lichtere standen de hele strook.
Op de mouw groeit geen vacht, dus de tint van de ondervacht loopt daar over 3 cm uit.
"""
import sys
from collections import defaultdict
import bpy, numpy as np

VRIJ = ((.905, 0), (.955, 1))          # onderkant van de stroken op de kopkaart (v)


def main():
    uit, uvp, *lg = sys.argv[sys.argv.index("--") + 1:]; o = bpy.data.objects["huid"]; d = o.data; n = len(d.vertices); V = np.empty(n * 3, np.float32); d.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); F = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 4); laag = d.uv_layers["HuidUV"]; U = np.empty(len(d.loops) * 2, np.float32); laag.data.foreach_get("uv", U); U = U.reshape(-1, 4, 2); 
    if not lg:
        Z = np.load(uvp); assert len(Z["uv"]) == len(d.loops) and np.array_equal(Z["f"], F), "ander net"; laag.data.foreach_set("uv", Z["uv"].ravel()); bpy.ops.wm.save_as_mainfile(filepath=uit, copy=True, compress=True); print("KASUV overgenomen"); return
    basis = set(np.load(lg[0])["i0"].tolist()); mi = np.empty(len(F), np.int32); d.polygons.foreach_get("material_index", mi)
    kr = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; opp = np.abs(kr(U[:, 2] - U[:, 0], U[:, 3] - U[:, 1])) / 2; ruim = np.linalg.norm(np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]), axis=1) / 2; leeg = np.flatnonzero((opp < 1e-12) & (mi == 0)); kop = (opp > 1e-12) & (U[:, :, 0].max(1) < 1) & (mi == 0); schaal = float(np.sqrt(np.median(opp[kop] / ruim[kop]))); bezet = U[kop].reshape(-1, 2); print("KASUV leeg", len(leeg), "schaal per m", round(schaal, 4), "hoogste v in gebruik", bezet[:, 1].max().round(3))
    rand = defaultdict(list)
    for f in leeg.tolist():
        for k in range(4): a, b = int(F[f, k]), int(F[f, (k + 1) % 4]); rand[min(a, b), max(a, b)].append((f, k))
    buur = {}
    for f in np.flatnonzero(np.isin(F, F[leeg]).any(1)).tolist():
        for k in range(4): a, b = int(F[f, k]), int(F[f, (k + 1) % 4]); buur.setdefault((min(a, b), max(a, b)), []).append(f)
    L = set(leeg.tolist()); open_ = {e: q[0] for e, q in rand.items() if len(q) == 1 and any(x not in L for x in buur[e])}; ringen = []; rest = dict(open_)
    while rest:          # losse gesloten randen
        aan = defaultdict(list)
        for a, b in rest: aan[a].append(b); aan[b].append(a)
        s = next(iter(rest))[0]; r = [s]; vorig = None
        while True:
            v = next((x for x in aan[r[-1]] if x != vorig), None); vorig = r[-1]
            if v is None or v == s: break
            r.append(v)
        [rest.pop((min(a, b), max(a, b)), None) for a, b in zip(r, r[1:] + r[:1])]; a = next(k for k, x in enumerate(r) if x in basis); ringen.append(r[a:] + r[:a])
    print("KASUV randen", [(len(r), V[r].mean(0).round(2).tolist()) for r in ringen]); assert len(ringen) == 2; vol = np.zeros(n); klaar = 0
    for r, (v0, _) in zip(ringen, VRIJ):
        P = V[r]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; plek = {}; rij = r; diep = np.zeros(len(r)); u = .03 + s * schaal; assert u[-1] < .97, u[-1]; gedaan, gezien = set(), set(); nieuw, rijen, per = {}, [], []
        while True:          # ring voor ring naar binnen: elk vlak onder de rij levert de volgende rij
            volg = [None] * len(rij); m = len(rij)
            for k in range(m):
                a, b = rij[k], rij[(k + 1) % m]; q = [f for f, _ in rand.get((min(a, b), max(a, b)), []) if f not in gedaan]
                if not q: continue
                f = q[0]; gedaan.add(f); h = F[f].tolist(); i = h.index(a); links = h[(i + 1) % 4] == b; na = h[(i - 1) % 4] if links else h[(i + 1) % 4]; nb = h[(i + 2) % 4]; volg[k] = na; volg[(k + 1) % m] = nb; plek[f] = {a: (k, 0), b: (k + 1, 0), na: (k, 1), nb: (k + 1, 1)}
            if any(x is None for x in volg): break
            stap = np.linalg.norm(V[volg] - V[rij], axis=1); nd = diep + stap; w = lambda x: v0 + np.where(x < .06, x, .06 + (x - .06) * .05) * schaal; vn = w(nd); vo = w(diep)
            for f in [f for f, q in plek.items() if isinstance(next(iter(q.values())), tuple)]:
                nieuw[f] = [(u[plek[f][int(x)][0]], (vo, vn)[plek[f][int(x)][1]][plek[f][int(x)][0] % m]) for x in F[f]]; plek[f] = {0: None}
            rijen.append((volg, nd)); rij, diep = volg, nd; per.append([f for f in gedaan if f not in gezien]); gezien |= gedaan
        goed = next(k for k in range(len(rijen), 0, -1) if sum(x in basis for x in rijen[k - 1][0]) == len(r) // 8)          # laatste ring van het grofste net
        for k in range(goed):
            vol[rijen[k][0]] = np.clip(rijen[k][1] / .03, 0, 1); klaar += len(per[k])
            for f in per[k]: U[f] = nieuw[f]
        print("KASUV mouw", goed, "ringen", len(r), "breed u", round(float(u[-1]), 3), "hoog v", round(float(vo.max()), 3), "diepte cm", round(float(diep.max() * 100), 1))
    print("KASUV uitgevouwen", klaar, "van", len(leeg)); U2 = U.reshape(-1, 2); laag.data.foreach_set("uv", U2.astype(np.float32).ravel()); np.savez_compressed(uvp, uv=U2.astype(np.float32), f=F)
    for q in [x for x in d.attributes if x.name.startswith("vacht_d_")]: w = np.empty(n, np.float32); q.data.foreach_get("value", w); w = np.where(vol > 0, 1 - vol * vol * (3 - 2 * vol), w).astype(np.float32); q.data.foreach_set("value", w)
    bpy.ops.wm.save_as_mainfile(filepath=uit, copy=True, compress=True); print("KASUV klaar")


main()
