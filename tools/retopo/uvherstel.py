"""Zoekt overlap en uitrekking in de UV's en legt alleen die plekken opnieuw neer. Alle andere UV-punten staan vast.

blender -b RETOPO.blend --python-exit-code 1 -P tools/retopo/uvherstel.py -- [UIT.blend] [--beeld kaart.png]
Zonder UIT wordt alleen gemeten.
"""
import argparse, functools, json, sys
from pathlib import Path
import bpy, numpy as np
print = functools.partial(print, flush=True); sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent))
from huid import M, co, eilanden, faces, groep, rek, uv_van
from diagnose import buurvlakken, gebied, normaal, NAMEN


def overlap(U):
    """Exacte paren overlappende vlakken in het UV-blad, zonder pixels. Scheidende as, met een marge zodat gedeelde randen niet tellen."""
    lo, hi = U.min(1) + 2e-6, U.max(1) - 2e-6; I, J = [], []
    for s in range(0, len(U), 500):                               # eerst de omhullende rechthoeken
        k = slice(s, s + 500); i, j = np.nonzero((lo[k, 0, None] < hi[None, :, 0]) & (lo[None, :, 0] < hi[k, 0, None]) & (lo[k, 1, None] < hi[None, :, 1]) & (lo[None, :, 1] < hi[k, 1, None])); i += s; g = i < j; I.append(i[g]); J.append(j[g])
    I, J = np.concatenate(I), np.concatenate(J); raak = np.zeros(len(I), bool)
    for s in ((0, 1, 2), (0, 2, 3)):
        for t in ((0, 1, 2), (0, 2, 3)):
            A, B = U[I][:, s], U[J][:, t]; los = np.zeros(len(I), bool)
            for P, Q in ((A, B), (B, A)):
                for i in range(3):
                    e = P[:, (i + 1) % 3] - P[:, i]; n = np.stack([-e[:, 1], e[:, 0]], -1); l = np.linalg.norm(n, axis=1); los |= l < 1e-12; n /= l.clip(1e-12)[:, None]; p, q = np.einsum("nij,nj->ni", P, n), np.einsum("nij,nj->ni", Q, n); los |= (p.max(1) <= q.min(1) + 2e-6) | (q.max(1) <= p.min(1) + 2e-6)
            raak |= ~los
    return np.stack([I[raak], J[raak]], -1)


def stand(V, F, U, holte, eiland=None):
    s, om, vlak = rek(V, F, U); c = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; k = np.stack([c(U[:, (i + 1) % 4] - U[:, i], U[:, (i + 2) % 4] - U[:, (i + 1) % 4]) for i in range(4)], 1); hol = (k * np.sign(np.median(k)) <= 0).any(1)
    return dict(rek=s[:, 0], krimp=s[:, 1], om=om, hol=hol, paren=overlap(U), eiland=eilanden(U, F) if eiland is None else eiland, vlak=vlak)


def verslag(naam, r, V, F, holte):
    g = gebied(V[F].mean(1)); p = r["paren"]; t = {}
    for i, n in enumerate(NAMEN): k = (g == i) & ~holte; t[n] = dict(overlap=int((g[p[:, 0]] == i).sum()) if len(p) else 0, rek_boven_2=int((r["rek"][k] > 2).sum()), rek_boven_3=int((r["rek"][k] > 3).sum()), te_weinig_textuur=int((r["krimp"][k] < .5).sum()), grootste_rek=round(float(r["rek"][k].max()), 2))
    t["totaal"] = dict(overlap=len(p), binnen_een_eiland=int((r["eiland"][p[:, 0]] == r["eiland"][p[:, 1]]).sum()) if len(p) else 0, overlap_in_holte=int(holte[p].all(1).sum()) if len(p) else 0, hol_of_omgeklapt=int((r["hol"] | r["om"]).sum()), grootste_rek_huid=round(float(r["rek"][~holte].max()), 2), grootste_rek_holte=round(float(r["rek"][holte].max()), 2), rek_p95_huid=round(float(np.quantile(r["rek"][~holte], .95)), 2))
    for k, q in t.items(): print("UV", naam, k, json.dumps(q))
    return t


def ontspan(V, F, U, vrij, rondes=60):
    """ARAP: elke driehoek wil zijn ware vorm houden en mag alleen draaien. Punten buiten 'vrij' staan vast."""
    ids = np.arange(len(F) * 4).reshape(-1, 4); s = np.concatenate([F.ravel()[:, None], np.round(U.reshape(-1, 2) * 1e6)], 1); _, eerste, nr = np.unique(s, axis=0, return_index=True, return_inverse=True); nr = nr.reshape(-1, 4); P = U.reshape(-1, 2)[eerste].copy(); los = vrij[F.ravel()[eerste]] if vrij.ndim == 1 else vrij.ravel()[eerste]
    k = los[nr].any(1); T = np.concatenate([np.stack([nr[k][:, t], F[k][:, t]], -1) for t in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3))]); t2, t3 = T[..., 0], T[..., 1]; A, B, C = (V[t3[:, i]] for i in range(3))
    vl = lambda W: np.linalg.norm(np.cross(W[F[:, 2]] - W[F[:, 0]], W[F[:, 3]] - W[F[:, 1]]), axis=1).sum(); d1, d2 = U[:, 2] - U[:, 0], U[:, 3] - U[:, 1]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; schaal = np.sqrt(np.abs(det).sum() / vl(V)); teken = np.sign(np.median(det))
    e = B - A; l = np.linalg.norm(e, axis=1).clip(1e-9); x = e / l[:, None]; y = np.cross(np.cross(e, C - A), e); y /= np.linalg.norm(y, axis=1).clip(1e-15)[:, None]; X = np.stack([np.zeros((len(A), 2)), np.stack([l, 0 * l], -1), np.stack([((C - A) * x).sum(1), ((C - A) * y).sum(1) * teken], -1)], 1) * schaal
    paar = ((0, 1, 2), (1, 2, 0), (2, 0, 1)); w = []
    for i, j, m in paar: p, q = X[:, i] - X[:, m], X[:, j] - X[:, m]; w.append(np.clip((p * q).sum(1) / np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).clip(1e-12), .05, 6))
    kn = np.unique(t2); plek = np.full(len(P), -1); plek[kn] = np.arange(len(kn)); g = plek[t2]; L = np.zeros((len(kn), len(kn)))
    for (i, j, _), c in zip(paar, w): np.add.at(L, (g[:, i], g[:, i]), c); np.add.at(L, (g[:, j], g[:, j]), c); np.add.at(L, (g[:, i], g[:, j]), -c); np.add.at(L, (g[:, j], g[:, i]), -c)
    vr = los[kn]; Q = P[kn].copy(); vi = np.flatnonzero(vr); Lv = L[np.ix_(vi, vi)]; Lr = L[np.ix_(vi, np.flatnonzero(~vr))]; blok = np.arange(len(vi)); ei, ej = np.nonzero(Lv)
    while True:                                                   # losse blokken apart oplossen, dat scheelt veel tijd
        oud = blok.copy(); m = np.minimum(blok[ei], blok[ej]); np.minimum.at(blok, ei, m); np.minimum.at(blok, ej, m)
        if (oud == blok).all(): break
    B_ = [np.flatnonzero(blok == c) for c in np.unique(blok)]; I_ = [np.linalg.inv(Lv[np.ix_(c, c)]) for c in B_]
    for _ in range(rondes):
        S = sum(c[:, None, None] * np.einsum("ni,nj->nij", Q[g[:, i]] - Q[g[:, j]], X[:, i] - X[:, j]) for (i, j, _), c in zip(paar, w)); h = np.arctan2(S[:, 1, 0] - S[:, 0, 1], S[:, 0, 0] + S[:, 1, 1]); R = np.stack([np.stack([np.cos(h), -np.sin(h)], -1), np.stack([np.sin(h), np.cos(h)], -1)], 1); b = np.zeros_like(Q)
        for (i, j, _), c in zip(paar, w): r = c[:, None] * np.einsum("nij,nj->ni", R, X[:, i] - X[:, j]); np.add.at(b, g[:, i], r); np.add.at(b, g[:, j], -r)
        h = b[vi] - Lr @ Q[~vr]
        for c, inv in zip(B_, I_): Q[vi[c]] = inv @ h[c]
    P[kn] = Q; return P[nr]


def middelen(F, U, vrij):
    """Voor holle vierkanten: leg vrije punten binnen een eiland op het gemiddelde van hun buren (Tutte). Eilandranden blijven staan."""
    s = np.concatenate([F.ravel()[:, None], np.round(U.reshape(-1, 2) * 1e6)], 1); _, eerste, nr = np.unique(s, axis=0, return_index=True, return_inverse=True); nr = nr.reshape(-1, 4); P = U.reshape(-1, 2)[eerste].copy(); e = np.sort(np.stack([nr, np.roll(nr, -1, 1)], -1).reshape(-1, 2), 1); e, tel = np.unique(e, axis=0, return_counts=True); los = vrij[F.ravel()[eerste]]; los[e[tel == 1].ravel()] = False; g = np.bincount(e.ravel(), minlength=len(P))
    for _ in range(300): q = np.stack([np.bincount(e[:, 0], P[e[:, 1], c], len(P)) + np.bincount(e[:, 1], P[e[:, 0], c], len(P)) for c in (0, 1)], -1) / g[:, None]; P[los] = q[los]
    return P[nr]


def losse_stroken(F, U, r):
    """Waar een eiland over zichzelf vouwt, liggen twee lagen op elkaar die over het net ver uit elkaar zitten. De kleinste laag wordt een eigen eiland."""
    buur, over = {}, {}
    for x, y in buurvlakken(F).tolist():
        if r["eiland"][x] == r["eiland"][y]: buur.setdefault(x, []).append(y); buur.setdefault(y, []).append(x)
    def stappen(f):                                               # afstand over het net, in vlakken
        d, rij = {f: 0}, [f]
        for x in rij:
            for y in buur.get(x, []):
                if y not in d: d[y] = d[x] + 1; rij.append(y)
        return d
    for x, y in r["paren"].tolist(): over.setdefault(x, []).append(y); over.setdefault(y, []).append(x)
    uit, gezien = [], set()
    for s in over:
        if s in gezien: continue
        klont, rij = {s}, [s]
        while rij:
            for y in over[rij.pop()]:
                if y not in klont: klont.add(y); rij.append(y)
        gezien |= klont
        if len(klont) < 8: continue
        x = next(iter(klont)); d = stappen(x); y = max(over[x], key=lambda q: d.get(q, 0))
        if d.get(y, 0) < 3: continue
        dx, dy = d, stappen(y); k = min(({f for f in klont if dx[f] <= dy[f]}, {f for f in klont if dx[f] > dy[f]}), key=lambda q: r["vlak"][list(q)].sum())
        for _ in range(4): k |= {g for f in list(k) for g in buur[f] if sum(h in k for h in buur[g]) >= 2 and len(buur[g]) <= 3 or sum(h in k for h in buur[g]) >= 3}
        uit.append(np.array(sorted(k)))
    return uit


def staart_opnieuw(o, V, F, U, r, rand):
    """De lengtenaad onder de staart miste een ribbe bij de wortel, dus de buis kon niet openklappen. Naad afmaken, alleen dit eiland opnieuw uitvouwen."""
    st = groep(o, "deel_staart")[F].min(1) > 0; c = np.bincount(r["eiland"][st]).argmax(); k = np.flatnonzero(r["eiland"] == c); half = len(F) // 2; N = normaal(V, F); inn = np.isin(np.arange(len(F)), k); paar = buurvlakken(F); paar = paar[inn[paar].all(1)]
    for x, y in paar.tolist():
        if (x < half) != (y < half) and (N[x, 0] + N[y, 0] < 0 or N[x, 2] + N[y, 2] < -1.2 and V[F[x], 2].mean() > np.median(V[F[k], 2])):     # middenlijn, aan de kant van de bil
            o.data.edges[rand[tuple(sorted(set(F[x].tolist()) & set(F[y].tolist())))]].use_seam = True
    ids, G = np.unique(F[k], return_inverse=True); G = G.reshape(-1, 4); d = bpy.data.meshes.new("staart"); d.from_pydata(V[ids].tolist(), [], G.tolist()); h = bpy.data.objects.new("staart", d); bpy.context.scene.collection.objects.link(h)
    for e in d.edges: e.use_seam = o.data.edges[rand[tuple(sorted(int(ids[v]) for v in e.vertices))]].use_seam
    d.uv_layers.new(name="UVMap"); bpy.ops.object.select_all(action="DESELECT"); h.select_set(True); bpy.context.view_layer.objects.active = h; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0); bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", iterations=60, no_flip=True, margin=0); bpy.ops.object.mode_set(mode="OBJECT")
    T = uv_van(d); bpy.data.objects.remove(h); bpy.data.meshes.remove(d); opp = lambda Q: np.abs((Q[:, 2, 0] - Q[:, 0, 0]) * (Q[:, 3, 1] - Q[:, 1, 1]) - (Q[:, 2, 1] - Q[:, 0, 1]) * (Q[:, 3, 0] - Q[:, 1, 0])).sum(); rest = ~inn; schaal = np.sqrt(opp(U[rest]) / r["vlak"][rest].sum() * r["vlak"][k].sum() / opp(T))
    U = U.copy(); U[k] = T * schaal; U[k] = leg_vrij(U, k); print("STAART %d vlakken opnieuw uitgevouwen" % len(k)); return U


def raster(U, n):
    v = np.zeros((n, n), bool)
    for q in U * n: x0, y0 = np.floor(q.min(0)).astype(int).clip(0, n - 1); x1, y1 = np.ceil(q.max(0)).astype(int).clip(1, n); v[y0:y1, x0:x1] = True
    return v


def leg_vrij(U, k, n=512, marge=3):
    """Zoekt een lege plek in het blad waar de strook in zijn geheel past, zonder schalen; draaien per kwartslag mag."""
    rest = raster(np.delete(U, k, 0), n); R_ = np.fft.rfft2(rest.astype(float))
    for draai in range(4):
        q = U[k] @ np.array([[0, 1], [-1, 0]]) .T if draai % 2 else U[k].copy(); q = q if draai < 2 else -q; q -= q.min((0, 1)); m = raster(q, n); h, b = np.ceil(q.max((0, 1))[::-1] * n).astype(int); M_ = np.pad(m[:h, :b], marge); M_ = M_.copy()
        for _ in range(marge): M_[1:] |= M_[:-1].copy(); M_[:-1] |= M_[1:].copy(); M_[:, 1:] |= M_[:, :-1].copy(); M_[:, :-1] |= M_[:, 1:].copy()
        H, B = M_.shape; vol = np.zeros((n, n)); vol[:H, :B] = M_; raak = np.fft.irfft2(R_ * np.conj(np.fft.rfft2(vol)), (n, n))[:n - H, :n - B]      # aantal botsende pixels voor elke plek tegelijk
        y, x = np.nonzero(raak < .5)
        if len(y): return q + (np.array([x[0], y[0]]) + marge) / n
    raise SystemExit("geen vrije plek voor de strook")


def kaart(U, r, holte, pad, n=1400):
    kl = np.full((n, n, 4), (.12, .12, .13, 1), np.float32); erg = np.zeros(len(U), bool); erg[r["paren"].ravel()] = True
    for f, q in enumerate(U * n):
        x0, y0 = np.floor(q.min(0)).astype(int).clip(0, n - 1); x1, y1 = np.ceil(q.max(0)).astype(int).clip(1, n); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w = np.array([((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / max(np.hypot(*(B - A)), 1e-9) for A, B in zip(q, np.roll(q, -1, 0))]); w = w if np.median(w.sum(0)) > 0 else -w; m = w.min(0)
        t = np.clip((r["rek"][f] - 1.2) / 1.8, 0, 1); kleur = np.array((.62, .62, .62)) * (1 - t) + np.array((1, .55, 0)) * t
        if erg[f]: kleur = np.array((.9, .05, .05))
        kl[y0:y1, x0:x1][m > 0, :3] = np.where(m[m > 0][:, None] < .8, kleur * .55, kleur)
    im = bpy.data.images.new("uvkaart", n, n); im.pixels.foreach_set(kl.ravel()); im.filepath_raw = str(Path(pad).resolve()); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit", nargs="?"); p.add_argument("--beeld"); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); o = bpy.data.objects["mammoet_huid"]; me = o.data; mr = o.modifiers["Multires"]; mr.show_viewport = False
    V, F = co(me), faces(me); holte = groep(o, "holte")[F].min(1) > 0; U0 = U = uv_van(me); r = stand(V, F, U, holte); t = dict(voor=verslag("voor", r, V, F, holte))
    if a.beeld and not a.uit: kaart(U, r, holte, a.beeld)
    if not a.uit: return
    uit = Path(a.uit).resolve()
    if uit.exists(): raise SystemExit("Bestaat al: %s" % uit)
    laag = me.uv_layers["UVMap"]; schrijf = lambda U: laag.data.foreach_set("uv", U.astype(np.float32).ravel()); rand = {}
    for i, e in enumerate(me.edges): rand[tuple(sorted(e.vertices))] = i
    U = staart_opnieuw(o, V, F, U, r, rand); r = stand(V, F, U, holte)
    for _ in range(4):
        L = losse_stroken(F, U, r)
        if not L: break
        for k in L:
            U = U.copy(); U[k] = leg_vrij(U, k); tel = {}
            for f in k:
                for i in range(4): e = tuple(sorted((int(F[f, i]), int(F[f, (i + 1) % 4])))); tel[e] = tel.get(e, 0) + 1
            for e, c in tel.items():
                if c == 1: me.edges[rand[e]].use_seam = True
            print("STROOK van %d vlakken (%.0f cm2) losgemaakt bij" % (len(k), 1e4 * r["vlak"][k].sum()), np.round(V[F[k]].mean((0, 1)), 2).tolist())
        r = stand(V, F, U, holte)
    r = stand(V, F, U, holte); buur = buurvlakken(F); print("STAND na losmaken: overlap", len(r["paren"]))
    def last(z): w = np.clip(z["rek"] - 1.5, 0, None) * np.where(holte, .2, 1) + 2.0 * ((z["rek"] > 3) & ~holte) + 3 * np.clip(.6 - z["krimp"], 0, None) + 5.0 * (z["hol"] | z["om"]); np.add.at(w, z["paren"].ravel(), 5.0); return w
    for keer in range(8):                                        # slechte plekken met een steeds ruimere rand; elke plek alleen houden als hij beter wordt
        slecht = (r["rek"] > np.where(holte, 3, 1.7)) | r["hol"] | r["om"]; slecht[r["paren"].ravel()] = True
        if not slecht.any(): break
        k = slecht.copy()
        for _ in range(1 + keer // 2 % 5): k = np.isin(F, np.unique(F[k])).any(1)
        ruim = np.isin(F, np.unique(F[k])).any(1); klont = np.where(ruim, np.arange(len(F)), -1); e = buur[ruim[buur].all(1)]
        while True:                                               # losse plekken nummeren
            m = np.minimum(klont[e[:, 0]], klont[e[:, 1]]); oud = klont.copy(); np.minimum.at(klont, e[:, 0], m); np.minimum.at(klont, e[:, 1], m)
            if (oud == klont).all(): break
        vrij = np.zeros(len(V), bool); vrij[np.unique(F[k])] = True; N = middelen(F, U, vrij) if keer % 2 else ontspan(V, F, U, vrij); q = stand(V, F, N, holte, r["eiland"]); a0, a1 = last(r), last(q); goed = 0; W = U.copy()
        for c in np.unique(klont[ruim]):
            z = klont == c
            if a1[z].sum() < a0[z].sum() - 1e-3: W[z] = N[z]; goed += 1
        q = stand(V, F, W, holte, r["eiland"]); print("KEER", keer, "slecht", slecht.sum(), "plekken", len(np.unique(klont[ruim])), "beter", goed, "last %.1f -> %.1f" % (last(r).sum(), last(q).sum()))
        if last(q).sum() < last(r).sum(): U, r = W, q
    schrijf(U); t["na"] = verslag("na", r, V, F, holte); gelijk = np.abs(U - U0).max((1, 2)) < 1e-5; t["ongewijzigde_vlakken_pct"] = round(100 * float(gelijk.mean()), 1); print("UV ongewijzigd %.1f%% van de vlakken" % (100 * gelijk.mean()))
    if a.beeld: kaart(U, r, holte, a.beeld)
    mr.show_viewport = True; mr.levels = 1; uit.with_suffix(".uv.json").write_text(json.dumps(t, indent=1), encoding="utf8"); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True)


if __name__ == "__main__": main()
