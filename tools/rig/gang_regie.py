"""Stuurt een lopend dier: van wens (snelheid, opzij, draaien) naar een beweging die bij zijn gewicht past, en tijdlijnen voor proeven. Gewoon Python zonder pakketten, dus ook te gebruiken in het spel."""
import math


def vloei(f): f = min(max(f, 0.), 1.); return f * f * f * (f * (6 * f - 15) + 10)
def naar(a, b, d): return a + min(max(b - a, -d), d)


class Koers:
    """De plek van het dier op de grond. pr = profiel met OPTREK, REM, DRAAI_MAX enzovoort."""
    def __init__(s, pr, x=0., y=0., koers=0.): s.pr = pr; s.x, s.y, s.koers, s.z = x, y, koers, 0.; s.v = s.zij = s.draai = s.a = 0.; s.wv = s.wz = s.wd = 0.; s.rem = pr.REM; s.aan = 0.
    def pas(s, u):
        """(steunduur, pasduur) in seconden bij deze snelheid."""
        g = s.pr.GANG; w = math.sqrt(9.81 * g["h"]); uh = min(max(u / w, .15), 1.1); T = math.sqrt(g["h"] / 9.81) / (g["Ff"] * uh ** g["Fe"]); return T * min(max(g["Bf"] - g["Bl"] * math.log10(uh), .5), .84), T
    def stap(s, dt, v=0., zij=0., draai=0., helling=0., nood=False):
        """helling: stijging in de looprichting (tan). Geeft niets terug; lees x, y, koers, v, zij, draai."""
        p = s.pr; v = min(max(v, -p.ACHTERUIT), p.SNELHEID["snel"]); v *= min(max(1 - p.HELLING_TRAAG * (helling if helling * v > 0 else -.55 * helling), .3), 1.) if v > 0 else 1.
        n = s.pas(max(abs(s.v), abs(s.draai) * 2.2))[0]; m = min(p.DRAAI_MAX, p.DRAAI_STAP / n * 1.35); s.wd = min(max(draai, -m), m); s.wz = min(max(zij, -p.OPZIJ), p.OPZIJ) * max(0., 1 - abs(s.v) / 1.); s.wv = v; q = getattr(p, "SAMEN", 0.)          # SAMEN: hoeveel draaien en achteruit moeten inleveren zolang het dier ook opzij stapt; anders kruisen de poten
        if q: o = min((abs(s.zij) + abs(s.wz)) / p.OPZIJ, 1.); s.wd *= 1 - q * o; s.wv = v = v * (1 - q * o) if v < 0 else v; s.wd *= 1 - .4 * q * min(max(-s.v, 0.) / p.ACHTERUIT, 1.)
        s.rem = p.OPTREK if abs(v) > abs(s.v) and v * s.v >= 0 else (p.NOODREM if nood else p.REM)
        wz, wd, w = s.wz, s.wd, getattr(p, "WACHT", 0.)          # WACHT: s dat het lijf nog stilstaat terwijl het gewicht al naar de andere poten gaat
        if w:
            wil, stil = max(abs(v), abs(wz), abs(wd)) > .03, max(abs(s.v), abs(s.zij), abs(s.draai)) < .02; s.aan = (min(s.aan + dt, w) if wil else 0.) if stil else w
            if s.aan < w: v = wz = wd = 0.
        g = naar(s.a, min(max((v - s.v) / .35, -s.rem), s.rem), 1.6 * dt * (2.5 if nood else 1.)); s.a = g; s.v += g * dt          # ook de versnelling zelf komt geleidelijk op gang: tonnen schieten niet weg
        s.zij = naar(s.zij, wz, p.ZIJTREK * dt); s.draai = naar(s.draai, wd, p.DRAAITREK * dt); h = s.koers + s.draai * dt / 2; c, q = math.cos(h), math.sin(h); s.x += (-s.v * c - s.zij * q) * dt; s.y += (-s.v * q + s.zij * c) * dt; s.koers += s.draai * dt
    def invoer(s): return dict(gKoers=s.koers, gVoor=s.v, gZij=s.zij, gDraai=s.draai, gWensV=s.wv, gWensZ=s.wz, gWensD=s.wd, gRem=s.rem)


class Tijdlijn:
    """Een proef: sleutels [(t, {v, zij, draai, nood, ...})]; elke waarde geldt vanaf zijn tijd. pad = [(x, y)]: loopt vanzelf langs punten."""
    def __init__(s, p): s.p = p; s.i = 0
    def wens(s, t, k):
        w = dict(v=0., zij=0., draai=0., nood=False)
        for t0, q in s.p["sleutels"]:
            if t >= t0: w.update(q)
        if s.p.get("pad") and s.i < len(s.p["pad"]):
            x, y = s.p["pad"][s.i]; dx, dy = x - k.x, y - k.y; d = math.hypot(dx, dy)
            if d < s.p.get("ruim", 2.2): s.i += 1
            h = math.atan2(-dy, -dx) - k.koers; h = (h + math.pi) % (2 * math.pi) - math.pi; w["draai"] = min(max(h * .8, -.3), .3); w["v"] *= max(.45, 1 - abs(h) * .8)
        elif s.p.get("pad"): w["v"] = 0.; w["draai"] = 0.
        return w
