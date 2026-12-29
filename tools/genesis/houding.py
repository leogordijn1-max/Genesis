"""Een vaste houding als gegevens. Algemene versie van tools/mammoet/houding.py: drie soorten stappen, in volgorde toegepast.

    dict(soort="keten", plek=(x, y), reeksen=[(as, hoogte van, tot, graden)], gewicht=f)    buigt een hangend deel: slurf, nek, staart, tentakel
    dict(soort="draai", as_=(0, 0, 1), punt=(x, y, z), graden=9, gewicht=f)                 kop, oor, vleugel, arm
    dict(soort="schuif", vector=(x, y, z), gewicht=f)                                        romp, voet

gewicht(R) krijgt de punten in rust en geeft 0 tot 1. Harde delen (tand, oog, nagel) moeten geheel in gewicht 0 of 1 liggen, dan blijven ze star.
'alleen' beperkt een stap tot bepaalde soorten onderdelen. Geen rig: goed voor een stilstaand beeld, niet voor animatie.
"""
import numpy as np


def zacht(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def draai(P, as_, punt, hoek):
    a = np.array(as_, float); q = P - punt; c, s = np.cos(hoek)[:, None], np.sin(hoek)[:, None]; return q * c + np.cross(a, q) * s + a * (q @ a)[:, None] * (1 - c) + punt


def pas_toe(R, stappen, deel="huid"):
    P = R.copy(); z = R[:, 2]
    for s in stappen:
        if deel not in s.get("alleen", (deel,)): continue
        w = s["gewicht"](R)
        if s["soort"] == "schuif": P = P + np.array(s["vector"], float) * w[:, None]
        elif s["soort"] == "draai": P = draai(P, s["as_"], np.array(s["punt"], float), np.radians(s["graden"]) * w)
        elif s["soort"] == "keten":
            n = s.get("delen", 10); b = s.get("band", .09); H = [(h, tuple(as_), g / n) for as_, van, tot, g in s["reeksen"] for h in np.linspace(van, tot, n)]
            for h, as_, g in sorted(H): P = draai(P, as_, np.array([*s["plek"], h]), np.radians(g) * zacht(h - z, -b, b) * w)
        else: raise ValueError("onbekende stap " + str(s["soort"]))
    return P
