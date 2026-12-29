"""Voorgrond van dichtbij: steengruis en sneeuwbrokjes, en verdorde kruiden. Kale plekken en korst zitten in terrein.py, dit strooit er los materiaal over."""
import bpy, numpy as np
from ruis import fbm, zacht
import begroeiing, rotsen


def buizen(lijst, kant=5):
    """[(P (n,3), R (n,), langs0, langs1, toeval)] -> een net van dunne buisjes."""
    V, F, A, T, o = [], [], [], [], 0
    for P, R, a0, a1, tv in lijst:
        t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; u = np.cross(t, [.31, .2, .93]); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; w = np.cross(t, u); h = np.arange(kant) * 2 * np.pi / kant; v = (P[:, None] + (u[:, None] * np.cos(h)[None, :, None] + w[:, None] * np.sin(h)[None, :, None]) * R[:, None, None]).reshape(-1, 3); i = np.arange(len(P) - 1)[:, None] * kant; j = np.arange(kant)[None]; k = (j + 1) % kant; V.append(v); F.append(np.stack([i + j, i + k, i + k + kant, i + j + kant], -1).reshape(-1, 4) + o); A.append(np.repeat(np.linspace(a0, a1, len(P)), kant)); T.append(np.full(len(v), tv)); o += len(v)
    return np.vstack(V), np.vstack(F), np.concatenate(A), np.concatenate(T)


def kruid(naam, zaad, stof, soort="scherm", hoog=.30):
    """Verdorde kruiden. scherm: holle stengel met een kaal schermpje, soms geknakt. aren: alsem met korte zijtakjes vol zaadhoofdjes."""
    r = np.random.default_rng(zaad); L = []
    def lijn(p, d, l, n, slap): d = np.array(d, float); d /= np.linalg.norm(d); P = [np.array(p, float)]; [P.append(P[-1] + (d := (lambda e: e / np.linalg.norm(e))(d + r.normal(0, slap, 3) + [.03, 0, 0])) * l / (n - 1)) for _ in range(n - 1)]; return np.array(P), d
    def knop(p, m, tv): z = np.linspace(-1, 1, 5); L.append((p + np.outer(z * m, [0, 0, 1.]) + r.normal(0, m * .1, 3), m * np.sqrt(np.maximum(1 - z ** 2, .02)) * .8, .7, 1., tv))
    for _ in range(3 if soort == "scherm" else 6):
        a = r.uniform(0, 6.28); H = hoog * r.uniform(.55, 1.15); tv = r.random(); P, d = lijn((np.cos(a) * .03, np.sin(a) * .03, -.02), (np.cos(a) * .22 + .12, np.sin(a) * .22, 1.), H, 10, .055)
        if r.random() < .3: k = r.integers(4, 8); P[k:] = P[k] + (P[k:] - P[k]) @ np.array([[.2, 0, -.6], [0, 1, 0], [.8, 0, .1]]); d = P[-1] - P[-2]; d /= np.linalg.norm(d)
        L.append((P, np.linspace(.0024, .0013, 10) * (1. if soort == "scherm" else .75), .1, .7, tv))
        if soort == "scherm":
            for i in range(r.integers(9, 15)):
                e = d + r.normal(0, .55, 3); Q, f = lijn(P[-1], e, H * r.uniform(.13, .20), 5, .10); L.append((Q, np.linspace(.0008, .0005, 5), .6, .9, tv))
                for _ in range(r.integers(3, 6)): S, _f = lijn(Q[-1], f + r.normal(0, .6, 3), .016, 3, .1); L.append((S, np.array([.0004, .0004, .0003]), .8, 1., tv)); knop(S[-1], .0016, tv)
            for q in r.integers(2, 6, 2): W, _f = lijn(P[q], r.normal(0, .8, 3) + [0, 0, .1], H * .3, 6, .30); L.append((W, np.linspace(.0010, .0004, 6), .3, .6, tv))
        else:
            for i in range(3, 10):
                for _ in range(2):
                    Q, f = lijn(P[i], d + r.normal(0, .7, 3), H * .16 * (1.3 - i / 12), 5, .12); L.append((Q, np.linspace(.0007, .0004, 5), .5, .9, tv)); [knop(Q[j] + r.normal(0, .0015, 3), r.uniform(.0014, .0024), tv) for j in range(1, 5)]
    return begroeiing.mesh(naam, *buizen(L), stof)


def strooi(TT, p, cam, hoek, fov, wh, steen, sneeuw, kruidstof):
    """Geeft (gruis, kruiden) als lijsten objecten. Gruis ligt op kale plekken, brokjes langs afdrukken en korst, kruiden aan de randen van kale grond."""
    r = np.random.default_rng(p["zaad"]); vrij = lambda x, y, m: np.all([np.hypot(x - v["midden"][0], y - v["midden"][1]) > v["straal"].max() + m for v in TT.voeten], 0) if TT.voeten else np.ones(len(x), bool); los = lambda x, y, m: np.all([np.hypot(x - s["x"], y - s["y"]) > s["straal"] * m for s in TT.rotsen], 0); hoogte = lambda x, y: TT.alles(x, y, np.full(len(x), .012)); W, B = [], []
    def bij(n): K = TT.p["kaal"]; g = np.array([k[2] for k in K]); i = r.choice(len(K), n, p=g ** 2 / (g ** 2).sum()); K = np.array([k[:3] for k in K]); return K[i, 0] + r.normal(0, .62, n) * K[i, 2], K[i, 1] + r.normal(0, .62, n) * K[i, 2]
    x, y = bij(p["gruis"]); q = hoogte(x, y); m = (TT.kaal(x, y)[0] > .30) & (q["sneeuw"] < .012) & los(x, y, .9); x, y, z = x[m], y[m], q["z"][m]; s = np.exp(r.normal(np.log(.0055), .62, len(x))).clip(.002, .032); W.append(begroeiing.strooi("steengruis", np.stack([x, y, z - s * .05], 1), r.uniform(0, 6.28, len(x)), s, r.integers(0, 5, len(x)), [rotsen.rots(f"gruis_{i}", 140 + i, 3, 12, .66, .04, steen) for i in range(5)], r.normal(0, .4, (len(x), 2)))); print("STROOI gruis", len(x))
    x, y = [], []
    for v in TT.voeten: n = p["brok"]; a = r.uniform(0, 6.28, n); d = v["straal"].max() + r.exponential(.10, n) + .01; x.append(v["midden"][0] + d * np.cos(a) - .06); y.append(v["midden"][1] + d * np.sin(a))
    a_, b_ = bij(p["brok"] * 8); x, y = np.concatenate(x + [a_]), np.concatenate(y + [b_]); q = hoogte(x, y); m = q["sneeuw"] > .008; x, y, z = x[m], y[m], q["z"][m]; s = np.exp(r.normal(np.log(.006), .6, len(x))).clip(.002, .030); W.append(begroeiing.strooi("sneeuwbrokjes", np.stack([x, y, z + s * .1], 1), r.uniform(0, 6.28, len(x)), s, r.integers(0, 4, len(x)), [rotsen.rots(f"brok_{i}", 160 + i, 3, 9, .75, .06, sneeuw) for i in range(4)], r.normal(0, .5, (len(x), 2)))); print("STROOI brokjes", len(x))
    n = p["kruid"]; a = hoek + r.uniform(-fov / 2 - .1, fov / 2 + .1, n); d = 3.2 + 30 * r.random(n) ** 1.5; e, f = bij(n // 3); x, y = np.concatenate([cam[0] + d * np.cos(a), e]), np.concatenate([cam[1] + d * np.sin(a), f]); K = TT.kaal(x, y)[0]; dc = np.hypot(x - cam[0], y - cam[1]); h = np.abs((np.arctan2(y - cam[1], x - cam[0]) - hoek + np.pi) % (2 * np.pi) - np.pi); af = p["onderwerp"]; m = (r.random(len(x)) < zacht(fbm(x, y, 4.5, 3, p["zaad"] + 5), .05, .45) * .55 + .6 * zacht(K, .05, .3)) & vrij(x, y, .15) & los(x, y, 1.05) & ~((dc < af - 1) & (h < np.arctan(2.7 / af))) & (np.hypot((x + .8) / 3.6, y / 1.7) > 1) & (TT.rivier(x, y)[0] - TT.rivier(x, y)[1] > 1); x, y = x[m], y[m]; g = hoogte(x, y)["bodem"]; B.append(begroeiing.strooi("kruiden", np.stack([x, y, g], 1), wh + r.normal(0, .7, len(x)), r.normal(1., .22, len(x)).clip(.5, 1.6), r.integers(0, 6, len(x)), [kruid(f"kruid_{i}", 180 + i, kruidstof, "scherm" if i < 3 else "aren", .34 if i < 3 else .27) for i in range(6)])); print("STROOI kruiden", len(x)); return W, B
