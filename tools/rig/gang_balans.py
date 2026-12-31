"""Meet of een lopend dier zijn gewicht op tijd verplaatst: python tools/rig/gang_balans.py GANG.json [prof=mammoet_leeft] [sleutel=waarde uit gMaat ...]

marge   afstand (cm) van het zwaartepunt tot de rand van het steunvlak van de voeten die staan; min = erbuiten (dat mag alleen in vaart)
opzij   zijwaartse plek (cm) van het zwaartepunt op het moment dat een voorpoot of achterpoot loskomt, plus = naar de kant die blijft staan
De voet telt als een schijf van 22 cm.
"""
import importlib, json, math, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H / "profielen")]
import gang_sim as GS, gang_regie as GR, terrein as TR


def marge(P, q, r=.22):
    """Afstand van q tot de rand van de bolle vorm om de punten P, plus = binnen."""
    P = [np.array(p) for p in P]
    if len(P) < 2: return r - float(np.linalg.norm(P[0] - q)) if P else -9.
    if len(P) == 2: a, b = P; t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return r - float(np.linalg.norm(q - a - (b - a) * t))
    m = sum(P) / len(P); P.sort(key=lambda p: math.atan2(*(p - m)[::-1])); d = 9.
    for a, b in zip(P, P[1:] + P[:1]): n = np.array([-(b - a)[1], (b - a)[0]]); n = n / np.linalg.norm(n); d = min(d, float((q - a) @ n))
    return d + r


def een(a):
    gang, prof, naam, v, maat = a; G = importlib.import_module(prof); Z = importlib.import_module(getattr(G, "LIJF", "mammoet")).ZWAARTEPUNT; g = GS.Gang(gang, TR.Vlak(), maat); k = GR.Koers(G); M, O, Y, vorig = [], [], [], [0] * 4
    for f in range(60 * 16):
        t = f / 60; k.stap(1 / 60, v=v if t > 1 else 0.); g.stap(1 / 60, k.x, k.y, 0., **k.invoer()); L = g.los["gLijf"]; c, s = math.cos(k.koers), math.sin(k.koers); x, y = L.x + Z[0], L.y + Z[1]; q = np.array([k.x + x * c - y * s, k.y + x * s + y * c]); los = list(g.g["gLos"]); st = [tuple(p)[:2] for p, l in zip(g.g["gVP"], los) if not l]
        if t > .9: M.append(marge(st, q)); Y.append(L.y)
        for i in range(4):
            if los[i] and not vorig[i]: O.append((t, i, L.y * (-1 if i > 1 else 1)))
        vorig = los
    eerste = O[0][2] if O else 0.; M = np.array(M); return naam, dict(marge_min=round(float(M[180:].min() * 100), 1), marge_p5=round(float(np.quantile(M[180:], .05) * 100), 1), buiten=round(float((M[180:] < 0).mean()), 3), eerste_opzij=round(eerste * 100, 1), eerste_t=round(O[0][0] - 1, 2) if O else None, opzij=round(float(np.mean([o[2] for o in O[4:]])) * 100, 1), slinger=round(float(np.ptp(Y[240:]) * 100), 1))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x]; o = dict(x.split("=") for x in sys.argv[1:] if "=" in x); prof = o.pop("prof", "mammoet_leeft"); maat = {k: float(v) for k, v in o.items()}
    with Pool(5) as p: [print(n, json.dumps(r)) for n, r in p.imap(een, [(a[0], prof, n, v, maat) for n, v in (("zeer", .4), ("ontspannen", .85), ("normaal", 1.3), ("stevig", 2.1), ("achteruit", -.5))])]
