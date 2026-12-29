"""Algemeen deel 1: kampunten omzetten naar velden op de huid, en gidsharen laten groeien.

Weet niets van een mammoet. Alles wat dierspecifiek is komt uit een profiel (zie profielen/).
Een kampunt is een plek op het dier met een groeirichting en waarden (lengte en dichtheid per laag, kleur).
Tussen de punten wordt vloeiend gemengd, daardoor bestaan er geen harde grenzen tussen gebieden.
"""
import numpy as np
from mathutils.bvhtree import BVHTree


def een(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ruis(P, golf, zaad, n=10):
    """Vloeiende vectorruis van ongeveer -1 tot 1 met golflengte 'golf' in meters."""
    r = np.random.default_rng(zaad); k = een(r.normal(size=(3, n, 3))) * (2 * np.pi / golf) * r.uniform(.6, 1.6, (3, n, 1)); f = r.uniform(0, 2 * np.pi, (3, n))
    return np.stack([np.sin(P @ k[i].T + f[i]).sum(1) for i in range(3)], 1) / np.sqrt(n / 2) * .6


def veld(V, N, punten, sleutels):
    """Mengt kampunten: gewicht = afstand (straal per punt) maal overeenkomst van de huidnormaal. Punten met y ongelijk 0 worden gespiegeld."""
    L = []
    for p in punten:
        L.append(p)
        if abs(p["plek"][1]) > 1e-6: L.append({**p, "plek": tuple(np.multiply(p["plek"], (1, -1, 1))), "richting": tuple(np.multiply(p["richting"], (1, -1, 1)))})
    lg = np.empty((len(V), len(L)), np.float32)
    for i, p in enumerate(L):
        q = np.array(p["plek"], float); j = np.argmin(((V - q) ** 2).sum(1)); n = N[j]
        lg[:, i] = -((V - V[j]) ** 2).sum(1) / (2 * p["straal"] ** 2) + np.log(.08 + np.clip(N @ n, 0, 1))
    g = np.exp(lg - lg.max(1, keepdims=True)); g /= g.sum(1, keepdims=True); uit = {k: g @ np.array([p[k] for p in L], float) for k in sleutels}
    r = g @ np.array([een(np.array(p["richting"], float)) for p in L]); r -= N * (r * N).sum(1, keepdims=True); uit["richting"] = een(r); return uit


def plekken(V, F, dichtheid, aantal, zaad):
    """Willekeurige punten op de huid, gewogen met een dichtheid per punt. Geeft driehoek en barycentrische gewichten."""
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); hoek = np.concatenate([np.tile([0, 1, 2], (len(F), 1)), np.tile([0, 2, 3], (len(F), 1))]); vlak = np.tile(np.arange(len(F)), 2)
    A = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2 * dichtheid[T].mean(1); r = np.random.default_rng(zaad); c = np.cumsum(A)
    i = np.searchsorted(c, (np.arange(aantal) + r.random(aantal)) / aantal * c[-1]).clip(0, len(T) - 1); a, b = r.random((2, aantal)); s = a + b > 1; a[s], b[s] = 1 - a[s], 1 - b[s]
    return T[i], vlak[i], hoek[i], np.stack([1 - a - b, a, b], 1)


class Lijf:
    """Botslichaam: huid, extra objecten (slagtanden) en bollen die vrij moeten blijven (ogen)."""
    def __init__(s, V, F, extra=(), bollen=(), grond=None): s.b = BVHTree.FromPolygons(V.tolist(), F.tolist()); s.x = [BVHTree.FromPolygons(v.tolist(), [list(p) for p in f]) for v, f in extra]; s.bollen = bollen; s.grond = grond

    @staticmethod
    def _duw(boom, P, D, ver, ook=None):
        for i in (range(len(P)) if ook is None else np.flatnonzero(ook)):
            q, n, _, a = boom.find_nearest(P[i], ver)
            if q is None: continue
            d = (P[i][0] - q[0]) * n[0] + (P[i][1] - q[1]) * n[1] + (P[i][2] - q[2]) * n[2]; d = a if d > 0 else -a
            if d < D[i]: P[i] += np.array(n) * (D[i] - d)

    def duw(s, P, D):
        s._duw(s.b, P, D, .30)
        for x in s.x: s._duw(x, P, np.full(len(P), .012), .12)
        for c, r in s.bollen: v = P - np.array(c); a = np.linalg.norm(v, axis=1); m = a < r; P[m] = np.array(c) + v[m] / a[m, None] * r
        if s.grond is not None: P[:, 2] = np.maximum(P[:, 2], s.grond)


def groei(P0, N0, D0, L, dikte, lijf, punten=14, opstaan=.5, buigen=.15, volgen=.3, wild=.2, golf=.35, zaad=1, zwerf=0.):
    """Laat gidsen stap voor stap groeien. Geen simulatie: een vaste regel per stap.

    opstaan  0 = plat langs de huid, 1 = recht omhoog      buigen  lengte (m) waarover zwaartekracht de haar omlaag trekt
    zwerf    zijwaartse trek tijdens het hangen (deel van de zwaartekracht); laat lokken naar elkaar toe en over elkaar heen lopen
    opstaan, wild en zwerf mogen ook een waarde per haar zijn
    volgen   lengte (m) waarover de haar de groeirichting overneemt      dikte  afstand tot de huid waarop de laag gaat liggen (m, per haar)
    """
    R = np.random.default_rng(zaad); opstaan, wild, zwerf = (np.broadcast_to(np.asarray(x, float), (len(P0),))[:, None] for x in (opstaan, wild, zwerf)); T = een(N0 * opstaan + D0 * (1 - opstaan) + wild * ruis(P0, golf, zaad) + .5 * wild * ruis(P0, golf / 4, zaad + 1)); U = np.empty((len(P0), punten, 3)); P = P0 - N0 * .003; U[:, 0] = P; ds = (L / (punten - 1))[:, None]; D = dikte * R.uniform(.55, 1.35, len(P0)) * (1 + .35 * ruis(P0, .16, zaad + 2)[:, 0])
    for k in range(1, punten):
        trek = np.array([0, 0, -1.]) + (zwerf * (ruis(P, .42, zaad + 5) + .5 * ruis(P, .15, zaad + 6)) if zwerf.any() else 0.); T = een(T + trek * ds / buigen + D0 * ds / volgen); Q = P + T * ds; lijf.duw(Q, D * zacht(k * ds[:, 0], 0, .10)); T = een(Q - P); P = P + T * ds
        if lijf.grond is not None: P[:, 2] = np.maximum(P[:, 2], lijf.grond)
        U[:, k] = P
    return U
