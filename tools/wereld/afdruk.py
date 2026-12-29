"""Voetafdrukken als vervorming van een hoogteveld. Weet niets van een dier: een zool is een middelpunt, een straal per hoek en een diepte.

Bodem van de afdruk, steile wand, ongelijke opgestuwde rand, verdichte kern en kluiten. Oude afdrukken zijn deels dichtgewaaid.
"""
import numpy as np
from ruis import zacht, perlin, fbm


def omtrek(P, hoeken=48):
    """Zoolpunten (n, 2) rond hun midden -> straal per hoek."""
    m = (P.max(0) + P.min(0)) / 2; q = P - m; h = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(*q.T); i = ((h + np.pi) / (2 * np.pi) * hoeken).astype(int) % hoeken; s = np.array([r[i == k].max() if (i == k).any() else 0 for k in range(hoeken)])
    s = np.where(s > 0, s, s[s > 0].mean()); s = (np.roll(s, 1) + 2 * s + np.roll(s, -1)) / 4; return m, s


def druk(x, y, z, bodem, voet, cel=None):
    """Past z aan en geeft (z, verdicht, rand). voet = dict(midden, straal, zool, oud, zaad, richting)."""
    dx, dy = x - voet["midden"][0], y - voet["midden"][1]; a = np.hypot(dx, dy); m = a < 1.5; ver = np.zeros(z.shape, np.float32); rand = np.zeros(z.shape, np.float32)
    if not m.any(): return z, ver, rand
    dx, dy, a, X, Y, zz, bb = dx[m], dy[m], a[m], x[m], y[m], z[m], bodem[m]; s = voet["straal"]; n = len(s); h = (np.arctan2(dy, dx) + np.pi) / (2 * np.pi) * n - .5; i = np.floor(h).astype(int); f = h - i; r = (1 - f) * s[i % n] + f * s[(i + 1) % n]; k = voet["zaad"]; oud = voet.get("oud", 0.); d = a - r * (1.02 + .05 * perlin(X * 7, Y * 7, k)); br = perlin(X * 5.3, Y * 5.3, k + 1); fijn = fbm(X, Y, .09, 3, k + 2)
    vloer = np.maximum(voet["zool"] + .010 * perlin(X * 9, Y * 9, k + 3) * (.3 + oud) + oud * np.clip(zz - voet["zool"], 0, 1) * (.42 + .25 * br), np.minimum(bb, voet["zool"])); wand = .022 + .05 * oud; w = 1 - zacht(d, -wand, wand * .8)
    r_ = voet.get("richting", (-1, 0)); duw = (dx * r_[0] + dy * r_[1]) / np.maximum(a, 1e-6); hoog = (voet.get("rand", .038) * (1 - .55 * oud)) * np.clip(.75 + .75 * br - .30 * duw, .1, 2); bult = zacht(d, -wand * .5, .035) * np.exp(-np.clip(d - .035, 0, None) / (.055 + .03 * br)) ; kluit = np.clip(fijn, 0, 1) * .045 * (1 - oud) * zacht(d, 0, .03) * np.exp(-np.clip(d, 0, None) / .12)
    diep = np.clip((zz - voet["zool"]) / .08, 0, 1)      # zonder sneeuw ook geen opgestuwde rand
    z = z.copy(); z[m] = np.where(zz > vloer, zz + w * (vloer - zz), zz) + (1 - w) * (hoog * bult + kluit) * diep; ver[m] = w * (1 - .6 * oud); rand[m] = (1 - w) * bult * diep * (1 - .5 * oud); return z, ver, rand


def groepen(P, cel=.03, minst=12):
    """Punten op de grond (n, 2 of 3) -> losse contactplekken, elk een rij puntnummers. Werkt voor elk aantal voeten, handen of klauwen; plekken dichter dan 'cel' bij elkaar gelden als een voet."""
    q = np.floor(P[:, :2] / cel).astype(int); u, w = np.unique(q, axis=0, return_inverse=True); w = w.ravel(); nr = {tuple(k): i for i, k in enumerate(u.tolist())}; lab = -np.ones(len(u), int); n = 0
    for b in range(len(u)):
        if lab[b] >= 0: continue
        stapel = [b]; lab[b] = n
        while stapel:
            x, y = u[stapel.pop()]
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k = nr.get((x + i, y + j))
                    if k is not None and lab[k] < 0: lab[k] = n; stapel.append(k)
        n += 1
    g = [np.flatnonzero(lab[w] == i) for i in range(n)]; return sorted([i for i in g if len(i) >= minst], key=lambda i: P[i, 0].min())


def spoor(voeten, pas, aantal, zaad=5):
    """Eerdere stappen: elke voet stond telkens een pas terug, tegen zijn 'richting' in. Lichte afwijking per stap, ouder = verder dichtgewaaid."""
    r = np.random.default_rng(zaad); uit = []
    for k in range(aantal, 0, -1):
        for v in voeten:
            a, b = (-float(q) for q in v.get("richting", (-1, 0))); n1, n2 = r.normal(0, .05), r.normal(0, .035); c = .006 * (pas * k) ** 1.6; uit.append({**v, "midden": (v["midden"][0] + a * pas * k + a * n1 - b * (n2 + c), v["midden"][1] + a * n2 + a * c + b * (pas * k + n1)), "oud": min(.18 + .07 * k, .85), "zaad": v["zaad"] + 31 * k, "zool": v["zool"] + .004})
    return uit
