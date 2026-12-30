"""Slurfpunt van de mammoet: de houding herstellen en de punt anatomisch verfijnen. Zelfde punten, vlakken en uv, dus huidkaarten en een latere rig blijven passen.

blender -b BRON.blend --python-exit-code 1 -P tools/mammoet/slurfpunt.py -- UIT.blend

Werkt op het ontwerpbestand (vormsleutels) en op het uitgerekende bakbestand (attribuut 'rust', haren in de houding). De bron verandert niet.

Waarom: houding.warp liet het gewicht van de slurfbuiging tussen x = -2,08 en -1,98 aflopen. De vinger ligt daar, dus een deel bleef achter en rekte 2,2x uit.
De punt draait hier als geheel mee met de duim, die wel volledig meeboog.
Vorm: vinger circa 11,5 cm en spits toelopend, duim circa 5,5 cm en breed (Midden-Kolyma-dier: 10 en 5 cm), rand die beide verbindt, twee diepe neusgaten met tussenschot.
Plooien, vocht en kleurverloop zijn naar analogie met levende olifanten, de exacte maten zijn een ontwerpkeuze.
"""
import sys
from pathlib import Path
import numpy as np

WEB, MIDDEN = .448, -.113          # hoogte van de rand tussen vinger en duim, en het midden opzij (rust, m)
VINGER, DUIM = .158, .077          # lengte boven de rand in het oude model


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def normalen(P, F):
    n = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]); N = np.zeros_like(P)
    for i in range(4): np.add.at(N, F[:, i], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def ribben(F): E = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); return np.unique(np.sort(E, 1), axis=0)


def strijk(P, E, w, n, k=.5):
    graad = np.bincount(E.ravel(), minlength=len(P))[:, None]
    for i in range(n):
        for s in (k, -k * 1.03):
            S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); P = P + s * w[:, None] * (S / graad - P)
    return P


def zacht_lap(P, E, w, n):
    graad = np.bincount(E.ravel(), minlength=len(P))[:, None]
    for _ in range(n): S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); P = P + .5 * w[:, None] * (S / graad - P)
    return P


def ruis(P, maat, zaad):
    """Zachte waarderuis, -1 tot 1."""
    q = P / maat + zaad * 7.31; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); uit = np.zeros(len(P))
    for e in np.ndindex(2, 2, 2):
        j = i + np.array(e); h = np.sin((j * [127.1, 311.7, 74.7]).sum(1) + zaad) * 43758.5453; uit += np.prod(np.where(np.array(e), f, 1 - f), 1) * (h - np.floor(h))
    return uit * 2 - 1


def punt(R):
    """Hoeveel een punt bij de slurfpunt hoort (rust). De neergaande slurf vlak achter de duim hoort er niet bij."""
    x, y, z = R.T; grens = np.interp(z, [.30, .38, .60], [-2.250, -2.297, -2.305]); return (x > grens) * (np.abs(y - MIDDEN) < .16) * (x < -1.9) * (z < .70) * zacht(z, .27, .36)


def vorm(R, F):
    """Nieuwe rustvorm. Geeft (punten, vocht 0-1, binnenkant 0-1)."""
    P = R.copy().astype(float); N0 = normalen(P, F); x, l, t = R[:, 0].astype(float), R[:, 1] - MIDDEN, R[:, 2] - WEB; al = np.abs(l)
    w = punt(R) * (1 - zacht(N0[:, 0], -.15, .15) * zacht(-x, 2.236, 2.250) * zacht(-t, -.06, .0))          # de slurf vlak achter de duim kijkt naar +x: niet meenemen
    E = ribben(F); stap = np.full(len(R), 99)          # neusgaten: tel ribben vanaf het diepste punt, dan hoort het tussenschot er vanzelf niet bij
    for kant in (-1, 1):
        k = np.flatnonzero((np.hypot((x + 2.163) / .045, (al - .026) / .03) < 1) & (l * kant > 0) & (t < -.05) & (t > -.15)); stap[k[t[k].argmin()]] = 0
    for i in range(1, 60):
        for a, b in ((0, 1), (1, 0)): k = E[stap[E[:, a]] == i - 1, b]; stap[k] = np.minimum(stap[k], i)
    st = stap.astype(float); gat = 1 - zacht(st, 30, 40); dicht = 1 - gat
    # vinger: korter, breed aan de basis, spits en iets naar binnen gebogen
    vf = zacht(x, -2.170, -2.125) * w * dicht; s = np.clip(t / VINGER, 0, 1); hart = np.interp(s, [0, .3, .7, .9, 1], [-2.082, -2.078, -2.084, -2.0925, -2.094])
    breed = 1 + .10 * np.sin(np.pi * np.clip(s / .75, 0, 1)) ** 2 - .30 * zacht(s, .55, 1); dik = 1 - .34 * zacht(s, .1, .9)
    dx = hart + (x - hart) * dik - .022 * s ** 2 + .006 * np.sin(np.pi * s) - x; dl = l * (breed - 1); dt = -.34 * np.where(t > .04, t - .02, np.clip(t, 0, 1) ** 2 / .08)
    P += np.c_[dx, dl, dt] * vf[:, None]
    # duim: korter, breder en platter
    vd = zacht(-x, 2.185, 2.215) * w * dicht; s = np.clip(t / DUIM, 0, 1); hart = -2.245
    P += np.c_[(x - hart) * -.12 * zacht(s, 0, .8) + .010 * s ** 2, l * (.26 * zacht(s, 0, .7)), np.where(t > 0, -t * .30, 0)] * vd[:, None]
    # rand opzij: vinger en duim lopen in elkaar over, het midden wordt een ondiepe kom
    zij = zacht(st, 20, 46) * zacht(al, .028, .060) * np.exp(-(np.abs(x + 2.155) / .066) ** 3) * zacht(t, -.085, -.005) * (1 - zacht(t, .03, .08)) * w; P[:, 2] += .024 * zij; P[:, 1] += np.sign(l) * .006 * zij
    kom = (1 - zacht(al, .035, .055)) * np.exp(-((x + 2.160) / .040) ** 2) * zacht(t, -.02, .0) * zacht(N0[:, 2], .2, .7) * w * dicht; P[:, 2] -= .006 * kom
    # neusgaten: ruimer en dieper, tussenschot blijft
    P[:, 2] += gat * (np.minimum(t, 0) * .45 - .004); P[:, 2] -= .012 * gat * zacht(-t, .06, .08) * (1 - st / 40); P[:, 0] += gat * (x + 2.1685) * .12 * zacht(t, -.09, -.02)
    P = strijk(P, E, w * zacht(R[:, 2], .34, .42) * zacht(st, 26, 36), 30)
    lip = zacht(st, 14, 26) * (1 - zacht(st, 50, 59)); P = strijk(P, E, lip, 90)
    hoek = zacht(-x, 2.200, 2.225) * zacht(al, .030, .050) * zacht(t, .010, .035) * w; P = strijk(P, E, np.clip(hoek, 0, 1), 120)      # hoeken van de duim rond in plaats van scherp
    # plooien: dwars, dichter naar de punt, sterk aan de rug en de zijkant, onderbroken en ongelijk van diepte
    N = normalen(P, F); q = P.copy(); u = P[:, 2] - WEB; hoogte = u + .45 * np.maximum(al - .02, 0) ** 1.35 * np.where(x > -2.16, 1, -.6) + .0045 * ruis(q, .030, 1) + .0022 * ruis(q, .010, 2)
    binnen = np.clip(zacht(-(N[:, 0] * np.where(x > -2.165, 1, -1)), .05, .55) * zacht(t, -.01, .02) + kom + gat, 0, 1) * (w > .3); rug = 1 - binnen
    fase = np.cumsum(np.r_[0, 1 / np.interp(np.linspace(-.2, .16, 721), [-.2, 0, .13], [.016, .0115, .0075])[1:] * .0005]); fase = np.interp(hoogte, np.linspace(-.2, .16, 721), fase)
    k1 = np.clip(1 - np.abs((fase % 1) - .5) * 2 / .55, 0, 1) ** 1.6; k2 = np.clip(1 - np.abs(((fase * 2.3 + .37 + .6 * ruis(q, .02, 5)) % 1) - .5) * 2 / .5, 0, 1) ** 1.5
    flank = zacht(al, .035, .06); sterk = .52 + .5 * ruis(q * [1, 1, .4], .024, 3) - .12 * flank + .25 * ruis(q, .011, 4); eind = 1 - .75 * zacht(np.where(x > -2.16, u / .11, u / .054), .72, 1.)
    dal = (.0036 * k1 * np.clip(sterk + .25, 0, 1) + .0012 * k2) * (rug * .92 + .12) * eind * w * zacht(R[:, 2], .30, .40) * dicht
    straal = np.arctan2(al - .026, x + 2.163); dal += .0011 * (.5 + .5 * np.sin(straal * 11 + 2 * ruis(q, .02, 6))) ** 3 * kom
    P -= N * dal[:, None]; P += N * (.0011 * ruis(q, .018, 8) * w * rug)[:, None]
    P = zacht_lap(P, E, zacht(st, 18, 26) * (1 - zacht(st, 40, 50)), 25)          # afgeronde rand om elk neusgat
    vocht = np.clip(gat + kom * .85 + binnen * .45 * (1 - zacht(np.abs(u), .05, .11)), 0, 1)
    return P, strijk1(vocht, E, 6), strijk1(binnen, E, 4)


def strijk1(v, E, n):
    g = np.bincount(E.ravel(), minlength=len(v))
    for _ in range(n): v = .5 * v + .5 * (np.bincount(E[:, 0], v[E[:, 1]], len(v)) + np.bincount(E[:, 1], v[E[:, 0]], len(v))) / np.maximum(g, 1)
    return v


def star(A, B):
    """Beste draaiing en verschuiving van A naar B."""
    a, b = A.mean(0), B.mean(0); U, _, W = np.linalg.svd((A - a).T @ (B - b)); D = np.diag([1, 1, np.sign(np.linalg.det((U @ W).T))]); Q = (U @ D @ W).T; return Q, b - Q @ a


def houding(R, V, P):
    """Nieuwe houding V' bij rust P. De hele punt volgt de draaiing van de duim; onder de rand gaat dat vanzelf over in de bestaande houding."""
    d = np.linalg.norm(R - [-2.227, -.07, .475], axis=1); k = np.argsort(d)[:600]; Q, v = star(R[k], V[k]); fout = np.abs(R[k] @ Q.T + v - V[k]).max()
    if fout > 1e-3: raise SystemExit(f"de duim is niet star meegedraaid ({fout * 1e3:.2f} mm)")
    # alles wat onder de scheve weging viel (x > -2,085) en alles in de punt; overal elders is V al goed
    w = (R[:, 0] < -1.9) * (np.abs(R[:, 1] - MIDDEN) < .20) * (R[:, 2] < .70) * np.maximum(zacht(R[:, 0], -2.12, -2.085) * (R[:, 2] > .1), (punt(R) > 0) * zacht(R[:, 2], .27, .36)); return V + ((P @ Q.T + v) - V) * w[:, None], w


def haren(X, V, W, w, N0, N1, binnen, vocht):
    """X = haarpunten (haren, punten, 3) in de oude houding. Elke haar gaat star mee met het dichtstbijzijnde huidpunt; haren in de neusgaten en op de natte binnenkant vallen weg.
    Geeft (rijen, nieuwe punten, weg)."""
    from mathutils.kdtree import KDTree
    raak = np.flatnonzero((w > 1e-4) & (np.linalg.norm(W - V, axis=1) > 1e-5) | (vocht > .3)); lo, hi = V[raak].min(0) - .02, V[raak].max(0) + .02; rij = np.flatnonzero(((X[:, 0] > lo) & (X[:, 0] < hi)).all(1))
    buurt = np.flatnonzero(((V > lo - .03) & (V < hi + .03)).all(1)); boom = KDTree(len(buurt)); [boom.insert(V[i], j) for j, i in enumerate(buurt)]; boom.balance(); k = buurt[np.array([boom.find(X[r, 0])[1] for r in rij], int)]
    m = np.linalg.norm(W[k] - V[k], axis=1) > 1e-5; a, b = N0[k], N1[k]; v = np.cross(a, b); c = (a * b).sum(1)[:, None]; U = X[rij] - V[k][:, None]; vv = v[:, None]          # draai van oude naar nieuwe normaal
    D = U * c[:, None] + np.cross(np.broadcast_to(vv, U.shape), U) + vv * (U * vv).sum(-1, keepdims=True) / (1 + np.maximum(c, -.98))[:, None]; Y = np.where(m[:, None, None], W[k][:, None] + D, X[rij])
    kans = np.abs(np.sin(rij * 12.9898) * 43758.5453) % 1; lang = np.linalg.norm(np.diff(Y, axis=1), axis=2).sum(1); return rij, Y, (vocht[k] > .35) | ((lang > .045) & (w[k] > .6)) | (kans < np.maximum(binnen[k] * .85, .5 * np.clip(w[k], 0, 1)))


def stof(ob):
    """Natte, warmere binnenkant: twee attributen sturen kleur en ruwheid in elke huidstof, dus ook in de gebakken kaarten."""
    for m in ob.data.materials:
        for b in ([g.node_tree for g in m.node_tree.nodes if g.type == "GROUP" and g.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in g.node_tree.nodes)] or [m.node_tree]):
            if "slurfpunt" in [n.label for n in b.nodes]: continue
            K, L = b.nodes, b.links; at = K.new("ShaderNodeAttribute"); at.attribute_name = "slurfpunt_vocht"; at.label = "slurfpunt"; bi = K.new("ShaderNodeAttribute"); bi.attribute_name = "slurfpunt_binnen"; bi.label = "slurfpunt"
            for bs in [n for n in K if n.type == "BSDF_PRINCIPLED"]:
                for naam, fac, doel in (("Base Color", bi, (.150, .088, .072, 1)), ("Base Color", at, (.085, .042, .036, 1)), ("Roughness", bi, .52), ("Roughness", at, .27)):
                    i = bs.inputs[naam]; oud = i.links[0].from_socket if i.links else None; x = K.new("ShaderNodeMix"); x.data_type = "RGBA" if naam == "Base Color" else "FLOAT"; A, B, uit = ((x.inputs[6], x.inputs[7], x.outputs[2]) if naam == "Base Color" else (x.inputs[2], x.inputs[3], x.outputs[0]))
                    if oud: L.new(oud, A)
                    else: A.default_value = i.default_value
                    v = K.new("ShaderNodeMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = .62 if naam == "Base Color" else .9; L.new(fac.outputs["Fac"], v.inputs[0]); L.new(v.outputs[0], x.inputs[0]); B.default_value = doel; L.new(uit, i)


def main():
    import bpy
    uit = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al; kies een nieuwe versie")
    ob = bpy.data.objects["huid"]; d = ob.data; n = len(d.vertices); F = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 4)

    def haal(q, soort, naam="co"): v = np.empty(n * 3, np.float32); q.foreach_get(naam, v); return v.reshape(-1, 3).astype(float)
    sk = d.shape_keys; R = haal(sk.reference_key.data if sk else d.attributes["rust"].data, 0, "co" if sk else "vector")
    # reken alleen met de slurf; de rest van het dier blijft exact gelijk
    doos = (R[:, 0] < -1.9) & (R[:, 2] < .80) & (np.abs(R[:, 1] - MIDDEN) < .30); f = F[doos[F].all(1)]; i = np.unique(f); inv = np.full(n, -1); inv[i] = np.arange(len(i)); f = inv[f]; P, vocht, binnen = vorm(R[i], f)

    def zet(naam, v): a = d.attributes.get(naam) or d.attributes.new(naam, "FLOAT", "POINT"); q = np.zeros(n, np.float32); q[i] = v; a.data.foreach_set("value", q)
    zet("slurfpunt_vocht", vocht); zet("slurfpunt_binnen", binnen)
    if sk:
        for b in sk.key_blocks:
            V = haal(b.data, 0)
            if b == sk.reference_key: V[i] = P
            elif b.name in ("houding", "stap"): V[i] = houding(R[i], V[i], P)[0]
            else: V[i] += P - R[i]
            b.data.foreach_set("co", V.astype(np.float32).ravel()); print("SLURF sleutel", b.name)
        d.vertices.foreach_set("co", haal(sk.reference_key.data, 0).astype(np.float32).ravel())
    else:
        V = haal(d.vertices, 0); W = V.copy(); W[i], w_ = houding(R[i], V[i], P); w = np.zeros(n); w[i] = w_; vo = np.zeros(n); vo[i] = vocht; bi = np.zeros(n); bi[i] = binnen; N0, N1 = np.zeros_like(V), np.zeros_like(V); N0[i] = normalen(V[i], f); N1[i] = normalen(W[i], f); d.vertices.foreach_set("co", W.astype(np.float32).ravel())      # 'rust' blijft de oude ruststand: daar rekent de huidstof mee
        for o in [o for o in bpy.data.objects if o.type == "CURVES"]:
            c = o.data; m = len(c.points) // len(c.curves); X = np.empty(len(c.points) * 3, np.float32); c.attributes["position"].data.foreach_get("vector", X); X = X.reshape(-1, m, 3); rij, Y, weg = haren(X, V, W, w, N0, N1, bi, vo); X[rij] = Y; c.attributes["position"].data.foreach_set("vector", X.ravel()); r = np.empty(len(c.points), np.float32); c.attributes["radius"].data.foreach_get("value", r); r = r.reshape(-1, m); r[rij[weg]] = 0; c.attributes["radius"].data.foreach_set("value", r.ravel()); print("SLURF haren", o.name, len(rij), "verplaatst,", int(weg.sum()), "weg (straal 0)")
    stof(ob); d.update(); bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True, copy=True); print("KLAAR", uit.name, round(uit.stat().st_size / 1e6), "MB")


if __name__ == "__main__": main()
