"""Projectiedoel voor de retopologie: v005 plus vier herstelde plekken. v005 zelf blijft onaangetast.

1. De onderkaak van v005 bestaat uit twee losse takken met een gat ertussen. Hier is de kaakbodem gesloten.
2. v005 heeft geen mondholte. Hier loopt de ruimte tussen kaak en gehemelte door tot een zakje achter de kiezen.
3. Nagelgroeven liepen door over de zool. Die is hier vlak.
4. De gekrulde slurfpunt was versmolten met de slurf erachter. Hier zit een smalle spleet, zodat de punt later los kan bewegen.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mammoet"))
import maten as M
from sdf import buis, carve, ellipsoide, smin, smooth, spline, ver_weg
from vorm import Mammoet, Z, _pad


class Doel(Mammoet):
    # Voor het leggen van punten zijn ooglidspleet, tandgat en neusgaten dicht. Anders springt een punt van de huid
    # naar de binnenwand van zo'n gat, want die ligt soms dichterbij.
    dicht = True

    def __init__(self, stand="neutraal", asym=0.0):
        super().__init__(stand, asym)
        fijn = lambda P, n=4: spline(P[::1], n)               # tussenpunten, zodat knikken geen ringen worden
        self.koker, self.kaak, self.jukboog = fijn(self.koker, 3), fijn(self.kaak, 4), fijn(self.jukboog, 3)
        self.bodem = _pad([(398, 176, 0, 15, 26), (378, 184, 0, 13, 25), (358, 190, 0, 11, 20), (340, 200, 0, 9.5, 14), (324, 211, 0, 7.5, 10)], 12)
        s = [(x, y, 0, r, q) for x, y, r, q in M.SLURF]; self.slurf_neer, self.slurf_bocht, self.slurf_op = _pad(s[6:10], 5), _pad(s[9:12], 5), _pad(s[11:], 5)
        self.holte = _pad([(334, 172, 0, 8, 11), (350, 163, 0, 9, 17), (368, 155, 0, 9, 18), (386, 148, 0, 7, 14)], 8)

    def oog(self, p, d):
        if not self.dicht: return super().oog(p, d)
        oud, self._oogspleet = self._oogspleet, lambda x, z: (np.full(x.shape, 9.0), x - M.OOG[0], z - Z(M.OOG[1]))
        try: return super().oog(p, d)
        finally: self._oogspleet = oud

    def kasrand(self, p, d):
        if not self.dicht: return super().kasrand(p, d)
        import vorm; echt = vorm.carve
        vorm.carve = lambda a, b, k: a
        try: return super().kasrand(p, d)
        finally: vorm.carve = echt

    def slurfpunt(self, p, d):
        if not self.dicht or ver_weg(p, (278, -14, Z(425)), (314, 14, Z(372)), 30): return super().slurfpunt(p, d) if not self.dicht else d
        d = smin(smin(d, buis(p, self.vinger), 5), buis(p, self.duim), 5)
        return carve(d, ellipsoide(p, (294.3, 0, Z(389)), (4.6, 7.5, 7.5), 4), 4.5)

    def kop(self, p):
        d = super().kop(p)
        if ver_weg(p, (320, -30, Z(222)), (405, 30, Z(135)), 30): return d
        d = smin(d, buis(p, self.bodem), 9)                   # gesloten kaakbodem, met een goot voor de tong
        return carve(d, buis(p, self.holte), 6)

    def __call__(self, p):
        d = super().__call__(p); q = (p[0], np.abs(p[1]), p[2])
        if not ver_weg(q, (262, 0, Z(420)), (296, 20, Z(372)), 6):
            a, b, bocht = buis(q, self.slurf_neer), np.minimum(buis(q, self.slurf_op), buis(q, self.duim)), buis(q, self.slurf_bocht)
            # alleen waar beide delen dichtbij zijn: ver weg zijn beide afstanden oneindig en lijkt hun verschil nul
            d = np.where((a < 5) & (b < 5), np.maximum(d, np.minimum(.8 - np.abs(a - b) * .5, (bocht - 1.5) * .5)), d)
        return d

    def plooien(self, P, N=None):
        u = super().plooien(P)
        if N is None: return u
        i = P[:, 2] < 34                                      # zool: alleen de zijkant van de voet krijgt nagelgroeven
        u[i] *= smooth(N[i, 2], -.75, -.25)
        return u


_m = None


def _start(asym):
    global _m
    _m = Doel(asym=asym), Doel(asym=1.0)


def _deel(a):
    P, e, links = a; m = _m[links]; f = lambda Q: m((Q[:, 0], Q[:, 1], Q[:, 2])); d = f(P); g = []
    for i in range(3):
        Q = P.copy(); Q[:, i] += e; g.append((f(Q) - d) / e)
    return np.stack(g, -1), d


class Rekenaar:
    """Verdeelt het rekenwerk over losse processen. Buren in de ruimte bij elkaar, dan valt veel vorm buiten bereik."""
    def __init__(self, asym=0.0, n=6):
        import multiprocessing as mp
        exe = Path(sys.prefix) / "bin/python.exe"; ctx = mp.get_context("spawn")
        if exe.is_file(): ctx.set_executable(str(exe))
        hoofd = sys.modules["__main__"]; oud = hoofd.__dict__.pop("__file__", None); spec, hoofd.__spec__ = getattr(hoofd, "__spec__", None), None
        try: self.pool = ctx.Pool(n, _start, (asym,))
        finally:
            hoofd.__spec__ = spec
            if oud: hoofd.__file__ = oud

    def helling(self, P, e=.3, stuk=700, links=False):
        if len(P) == 0: return np.zeros((0, 3)), np.zeros(0)
        k = np.lexsort((P[:, 1] // 22, P[:, 2] // 22, P[:, 0] // 22)); r = self.pool.map(_deel, [(P[k[i:i + stuk]], e, links) for i in range(0, len(P), stuk)], 1)
        G, d = np.empty((len(P), 3)), np.empty(len(P)); G[k] = np.concatenate([q[0] for q in r]); d[k] = np.concatenate([q[1] for q in r]); return G, d


def naar_vlak(rk, P, n=8, stap=6.0, plat=None, links=False):
    """Newton: leg punten op het oppervlak. plat: masker van punten die op hun eigen hoogte blijven. links: met het afwijkende linkeroor."""
    P = P.copy()
    for _ in range(n):
        G, d = rk.helling(P, links=links)
        if plat is not None: G[plat, 2] = 0
        P -= (np.clip(d, -stap, stap) / np.maximum((G ** 2).sum(1), .2))[:, None] * G
    G, d = rk.helling(P, links=links); return P, G / np.maximum(np.linalg.norm(G, axis=1), 1e-6)[:, None], d
