"""Kleine gereedschapskist voor impliciete vormen (afstandsvelden), alleen numpy.

Een afstandsveld geeft per punt de afstand tot het oppervlak: negatief is binnen.
Het voordeel voor organisch werk: twee volumes samenvoegen kan met een vloeiende
overgang waarvan de breedte k per aansluiting te kiezen is.
Punten zijn een tuple (x, y, z) van even grote arrays.
"""
import numpy as np

VER = 1e3


def smin(a, b, k):
    """Vloeiend samenvoegen. k = breedte van de overgang."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


def carve(a, b, k):
    """Haal vorm b vloeiend uit a."""
    return smax(a, -b, k)


def ver_weg(p, lo, hi, marge=48.0):
    """Ligt dit hele pakket punten te ver van een volume om invloed te hebben? Scheelt veel rekentijd."""
    return any(p[i].min() > hi[i] + marge or p[i].max() < lo[i] - marge for i in range(3))


def ellipsoide(p, c, r, hoek=0.0, giro=0.0):
    """hoek = kanteling in zijaanzicht (graden), giro = draaiing in bovenaanzicht."""
    R = max(r)
    if ver_weg(p, [q - R for q in c], [q + R for q in c]):
        return np.full(p[0].shape, VER)
    x, y, z = p[0] - c[0], p[1] - c[1], p[2] - c[2]
    if giro:
        g = np.radians(giro); x, y = np.cos(g) * x + np.sin(g) * y, -np.sin(g) * x + np.cos(g) * y
    if hoek:
        a = np.radians(hoek); x, z = np.cos(a) * x + np.sin(a) * z, -np.sin(a) * x + np.cos(a) * z
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return np.where(k0 < 1e-3, -min(r), k0 * (k0 - 1) / np.maximum(k1, 1e-6))


def pchip(t, v, q):
    """Monotone kubische interpolatie: vloeiend, zonder doorschieten tussen meetpunten."""
    t, v, q = np.asarray(t, float), np.asarray(v, float), np.asarray(q, float)
    h, d = np.diff(t), np.diff(v) / np.diff(t)
    m = np.empty_like(v); m[0], m[-1] = d[0], d[-1]
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    gelijk = d[:-1] * d[1:] > 0
    with np.errstate(divide="ignore", invalid="ignore"):
        m[1:-1] = np.where(gelijk, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0)
    i = np.clip(np.searchsorted(t, q) - 1, 0, len(h) - 1)
    s = np.clip((q - t[i]) / h[i], 0, 1)
    return ((1 + 2 * s) * (1 - s) ** 2 * v[i] + s * (1 - s) ** 2 * h[i] * m[i]
            + s * s * (3 - 2 * s) * v[i + 1] + s * s * (s - 1) * h[i] * m[i + 1])


class Loft:
    """Doorsneden langs een as, zoals een scheepsromp op spanten.

    Per station: centrum en halve maten in de twee dwarsrichtingen, los voor de
    min- en pluskant. De exponent bepaalt de doorsnede (2 = ellips, hoger = voller).
    """
    N = 2048

    def __init__(self, t, u_lo, u_c, u_hi, v_lo, v_c, v_hi, n=(2, 2, 2, 2), glad=0.0, rond=0.0):
        t = np.asarray(t, float)
        self.t0, self.t1 = t[0], t[-1]
        q = np.linspace(self.t0, self.t1, self.N)
        k = []
        for c in (u_lo, u_c, u_hi, v_lo, v_c, v_hi):
            a = pchip(t, c, q)
            if glad:                                   # stations vloeiend in elkaar laten overgaan
                w = max(1, int(glad / (self.t1 - self.t0) * self.N))
                kern = np.hanning(2 * w + 1); kern /= kern.sum()
                a = np.convolve(np.pad(a, w, mode="reflect", reflect_type="odd"), kern, "valid")
            k.append(a)
        ul, uc, uh, vl, vc, vh = k
        self.q = q
        self.tab = dict(uc=uc, vc=vc, a0=np.maximum(uc - ul, 1.5), a1=np.maximum(uh - uc, 1.5),
                        b0=np.maximum(vc - vl, 1.5), b1=np.maximum(vh - vc, 1.5))
        self.der = {n_: np.gradient(a, q) for n_, a in self.tab.items()}
        self.n, self.rond = n, rond

    def __call__(self, t, u, v):
        tc = np.clip(t, self.t0, self.t1)
        g = lambda n_: np.interp(tc, self.q, self.tab[n_])
        dg = lambda n_: np.interp(tc, self.q, self.der[n_])
        du, dv = u - g("uc"), v - g("vc")
        pu, pv = du > 0, dv > 0
        a, da = np.where(pu, g("a1"), g("a0")), np.where(pu, dg("a1"), dg("a0"))
        b, db = np.where(pv, g("b1"), g("b0")), np.where(pv, dg("b1"), dg("b0"))
        n = np.where(pv, np.where(pu, self.n[3], self.n[2]), np.where(pu, self.n[1], self.n[0]))
        U, V = np.abs(du) / a, np.abs(dv) / b
        r = np.maximum((U ** n + V ** n) ** (1 / n), 1e-4)
        ru, rv = (U / r) ** (n - 1), (V / r) ** (n - 1)
        # helling langs de as, bekeken op het oppervlak zelf (r = 1). Begrensd: anders lijkt een
        # snel toelopend uiteinde ook ver naast de romp dichtbij en ontstaan er valse bulten.
        gt = ru * (-np.sign(du) * dg("uc") / a - U / r * da / a) + rv * (-np.sign(dv) * dg("vc") / b - V / r * db / b)
        dwars = (ru / a) ** 2 + (rv / b) ** 2
        grad = np.sqrt(dwars + np.minimum(gt ** 2, 2.0 * dwars))
        d = (r - 1) / np.maximum(grad, 1e-4)
        if self.rond:                                  # uiteinde afronden, anders blijft een richel zichtbaar
            return smax(d, np.abs(t - (self.t0 + self.t1) / 2) - (self.t1 - self.t0) / 2, self.rond)
        uit = np.abs(t - tc)
        return np.where(uit > 0, np.hypot(np.maximum(d, 0), uit), d)


def spline(pts, m=6):
    """Centripetale-achtige Catmull-Rom door de punten, m deelstukken per segment."""
    P = np.asarray(pts, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    uit = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for s in np.linspace(0, 1, m, endpoint=False):
            uit.append(0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s
                              + (3 * b - a - 3 * c + d) * s ** 3))
    uit.append(P[-1])
    return np.array(uit)


def buis(p, pts):
    """Taps toelopende buis. pts: rijen (x, y, z, straal in vlak, straal zijwaarts)."""
    best = np.full(p[0].shape, VER); R = pts[:, 3:].max()
    if ver_weg(p, pts[:, :3].min(0) - R, pts[:, :3].max(0) + R):
        return best
    for A, B in zip(pts[:-1], pts[1:]):
        if ver_weg(p, np.minimum(A[:3], B[:3]) - R, np.maximum(A[:3], B[:3]) + R):
            continue
        ab = B[:3] - A[:3]
        s = np.clip(sum((p[i] - A[i]) * ab[i] for i in range(3)) / max(ab @ ab, 1e-9), 0, 1)
        q = [p[i] - (A[i] + s * ab[i]) for i in range(3)]
        ra, rb = A[3] + s * (B[3] - A[3]), A[4] + s * (B[4] - A[4])
        vlak2 = q[0] ** 2 + q[2] ** 2
        e = np.sqrt(vlak2 / ra ** 2 + q[1] ** 2 / rb ** 2)
        g = np.sqrt(vlak2 / ra ** 4 + q[1] ** 2 / rb ** 4)
        best = np.minimum(best, np.where(e < 1e-3, -np.minimum(ra, rb), e * (e - 1) / np.maximum(g, 1e-6)))
    return best


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
