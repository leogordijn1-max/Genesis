"""Zoekt botsingen tussen de poten: kleinste ruimte tussen onderbenen en voeten, als capsules om de botten. Zonder Blender, dus honderden bochten in een minuut.

python tools/rig/gang_bots.py GEGEVENS.json [n=88] [zaad=1] [gang=A|B|C] [MAAT=waarde ...]      vaste lijst van bochten, daarna n willekeurige ritten
De stralen komen uit de huid in ruststand (90% van de afstand huid tot bot). Negatief = de poten zitten in elkaar.
"""
import importlib, json, math, os, random, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "profielen")]
import gang_sim as GS, gang_regie as GR, terrein as TR
STRAAL = dict(achter=(.25, .27, .26), voor=(.25, .26, .27))          # scheen halverwege, enkel, voet
VAST = {f"{n}_{k}": dict(v=v, draai=d * s, zij=0.) for n, v, d in (("plaats", 0., .3), ("traag_scherp", .4, .3), ("rustig_scherp", .85, .3), ("rustig_ruim", .85, .12), ("normaal_scherp", 1.3, .3), ("normaal_ruim", 1.3, .12), ("stevig", 2.1, .3), ("snel", 3.4, .3), ("achteruit", -.5, .3)) for k, s in (("links", 1), ("rechts", -1))} | {f"zij_{k}": dict(v=0., zij=.22 * s, draai=0.) for k, s in (("rechts", 1), ("links", -1))} | {f"zij_draai_{k}": dict(v=0., zij=.22 * s, draai=.3) for k, s in (("a", 1), ("b", -1))} | {f"recht_{v}": dict(v=v, draai=0., zij=0.) for v in (.4, .85, 1.3, 2.1, 3.4, -.5)}


def afstand(a, b, c, d):
    """Kleinste afstand tussen lijnstukken ab en cd, elk (n, 3), en waar op elk stuk."""
    u, v, w = b - a, d - c, a - c; A, B, C = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1); D, E = (u * w).sum(1), (v * w).sum(1); q = A * C - B * B; s = np.clip(np.where(q > 1e-9, (B * E - C * D) / np.maximum(q, 1e-9), 0), 0, 1); t = np.clip((B * s + E) / np.maximum(C, 1e-9), 0, 1); s = np.clip((B * t - D) / np.maximum(A, 1e-9), 0, 1); return np.linalg.norm(a + u * s[:, None] - c - v * t[:, None], axis=1), s, t


def ruimte(PP, PQ):
    """PP (n, 24, 3) en PQ (n, 24, 4) uit de kern -> per paar poten de kleinste ruimte per beeld."""
    P = []
    for i in range(4):
        r = STRAAL["voor" if i % 2 else "achter"]; k, e, b = PP[:, i * 6 + 2], PP[:, i * 6 + 3], PP[:, i * 6 + 4]; k = (k + e) / 2; P.append(((k, e, r[0], r[1]), (e, b, r[1], r[2])))
    uit = {}
    for i, j, n in ((0, 2, "achter-achter"), (1, 3, "voor-voor"), (0, 1, "links"), (2, 3, "rechts"), (0, 3, "kruis"), (2, 1, "kruis2")):
        d = [lambda: 0]; d = []
        for a, b, r0, r1 in P[i]:
            for c, e, q0, q1 in P[j]: m, s, t = afstand(a, b, c, e); d.append(m - (r0 + (r1 - r0) * s) - (q0 + (q1 - q0) * t))
        uit[n] = np.min(d, axis=0)
    return uit


def rit(a):
    geg, maat, prof, naam, w = a; PG = importlib.import_module(prof); fps = 60
    if isinstance(w, int):          # willekeurige rit: elke 1,5-5 s een andere wens, ook op een helling of hobbelig
        r = random.Random(w); t, S = 0., []
        while t < 24: S.append((t, dict(v=r.choice((0., 0., .4, .85, 1.3, 1.3, 2.1, 3.4, -.5, -.3)), draai=r.choice((0., 0., .1, -.1, .2, -.2, .3, -.3)), zij=r.choice((0., 0., 0., .22, -.22)), nood=r.random() < .15))); t += r.uniform(1.5, 5.)
        ter = r.choice((TR.Vlak(), TR.Vlak(), TR.Helling(10.), TR.Oneffen(.10)))
    else: S = [(0., {}), (.5, w), (12., {k: (0. if k == "v" else -x) for k, x in w.items()} if "scherp" in naam else {}), (15., {})]; ter = TR.Vlak()
    g = GS.Gang(geg, ter, maat); k = GR.Koers(PG, 2., 0., 0.); P, Q, T, R = [], [], [], []; tl = GR.Tijdlijn(dict(sleutels=S)); n = int((24 if isinstance(w, int) else 16) * fps)
    for f in range(n): t = f / fps; e = .4; h = (ter.grond(k.x - e * math.cos(k.koers), k.y - e * math.sin(k.koers)) - ter.grond(k.x + e * math.cos(k.koers), k.y + e * math.sin(k.koers))) / (2 * e); k.stap(1 / fps, **tl.wens(t, k), helling=h); g.stap(1 / fps, k.x, k.y, ter.grond(k.x, k.y), **k.invoer()); P.append([tuple(q) for q in g.g["gPP"]]); R.append([max(g.g["gRek"]), k.v, k.draai, sum(g.g["gLos"])])
    P, R = np.array(P), np.array(R); q = ruimte(P, None); b = min(q, key=lambda n: q[n].min()); f = int(q[b].argmin()); v = np.diff(P[:, (3, 9, 15, 21)], axis=0) * fps; ac = np.linalg.norm(np.diff(v, axis=0) * fps, axis=2)
    return naam, dict(ruimte_cm={n: round(float(x.min() * 100), 1) for n, x in q.items()}, ergst=[b, round(f / fps, 2), round(float(q[b][f] * 100), 1)], raak=round(float((np.min(list(q.values()), axis=0) < 0).mean() * 100), 1), rek=round(float(R[:, 0].max()), 3), acc=round(float(ac.max())), los=int(R[:, 3].max()))


def alles(geg, maat=None, n=88, zaad=1, prof="mammoet_leeft", kern=None):
    with Pool(kern or min(os.cpu_count() - 1, 11)) as p: return dict(p.imap_unordered(rit, [(geg, maat or {}, prof, k, w) for k, w in VAST.items()] + [(geg, maat or {}, prof, f"zaad_{zaad + i}", zaad + i) for i in range(n)], chunksize=2))


if __name__ == "__main__":
    a = sys.argv[1:]; o = dict(x.split("=") for x in a if "=" in x); n, z = int(o.pop("n", 88)), int(o.pop("zaad", 1)); toon, var, prof = o.pop("toon", "1"), o.pop("gang", None), o.pop("prof", "mammoet_leeft"); PG = importlib.import_module(prof); R = alles(a[0], {**({**importlib.import_module("mammoet_gang").GANG, **PG.VARIANTEN[var]} if var else {}), **{k: float(v) for k, v in o.items()}}, n, z, "mammoet_gang" if var == "A" else prof)
    if toon == "1": [print(f"{k:22s}", json.dumps(R[k])) for k in VAST]
    W = sorted((k for k in R if k.startswith("zaad")), key=lambda k: R[k]["ergst"][2]); [print(f"{k:22s}", json.dumps(R[k])) for k in W[:6]]; print("vast raak", sum(R[k]["raak"] > 0 for k in VAST), "van", len(VAST), "| willekeurig raak", sum(R[k]["raak"] > 0 for k in W), "van", len(W), "| rek max", max(q["rek"] for q in R.values()), "| acc max", max(q["acc"] for q in R.values()))
