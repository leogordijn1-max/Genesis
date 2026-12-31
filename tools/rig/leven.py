"""Kleine levenstekens van een dier: adem, blik, knipperen, oren, staart, kauwen en rustige verschuivingen. Gewoon Python zonder pakketten, voor proeven en voor het spel.

L = Leven(profiel, zaad); uit = L.stap(dt, v=1.2, alert=.3, ...)      uit: dict(gang=invoer voor gang_kern, krom={vormsleutel: waarde}, hoek={bot: (x, y, z) in radialen}, adem=0-1)
profiel levert ADEM, BLIK en LEVEN. `eigen` (individu.py) schaalt tempo en grootte. Niets herhaalt zich precies: elke beweging trekt een nieuwe duur, grootte en pauze.
Bronnen en keuzes staan bij het profiel. Voor knipperen en oorbeweging van olifanten vond ik geen bruikbare metingen: die getallen zijn keuzes.
"""
import math, random


def vloei(f): f = min(max(f, 0.), 1.); return f * f * f * (f * (6 * f - 15) + 10)
def klem(x, a, b): return min(max(x, a), b)
def hoek(h): return (h + math.pi) % (2 * math.pi) - math.pi


class Veer:
    """Waarde die vloeiend en zonder sprong naar een doel gaat. f = eigen frequentie in Hz."""
    def __init__(s, x=0., f=1.): s.x, s.v, s.f = x, 0., f
    def naar(s, doel, dt, f=None, snel=99.):
        w = 2 * math.pi * (f or s.f); a = (doel - s.x) * w * w; s.v = (s.v + a * dt) / (1 + 2 * w * dt + w * w * dt * dt); s.v = klem(s.v, -snel, snel); s.x += s.v * dt; return s.x


class Drijf:
    """Langzaam dwalende waarde tussen -1 en 1 met steeds andere tempo's."""
    def __init__(s, r, lo, hi): s.r, s.lo, s.hi = r, lo, hi; s.a = s.b = r.uniform(-.6, .6); s.t, s.T = 0., r.uniform(lo, hi)
    def stap(s, dt):
        s.t += dt
        if s.t > s.T: s.t = 0.; s.a, s.b, s.T = s.b, s.r.uniform(-1, 1) * s.r.random() ** .5, s.r.uniform(s.lo, s.hi)
        return s.a + (s.b - s.a) * vloei(s.t / s.T)


class Leven:
    def __init__(s, pr, zaad=0, eigen=None):
        s.pr, s.r = pr, random.Random(zaad); r = s.r; s.e = dict(adem=1., blik=1., oor=1.) | (eigen or {}); s.t = r.uniform(0, 50); s.insp = 0.
        s.fase, s.ft, s.adem, s.van = "rust", r.uniform(0, 3), 1., 1.; s.nieuwe_adem()
        s.kopz, s.kopx = Veer(f=.55), Veer(f=.50); s.oz, s.ox = Veer(f=3.), Veer(f=3.); s.kaak = Veer(f=2.2); s.wang = Veer(f=2.); s.oor = [Veer(f=1.1), Veer(f=1.0)]; s.staart = Veer(f=.55); s.lid = Veer(f=1.)
        s.kn, s.kt, s.kwacht = 0., 0., r.uniform(1, 6); s.kd = .28; s.sac = (0., 0.); s.sact = 0.; s.dw = Drijf(r, 5, 14), Drijf(r, 4, 11), Drijf(r, 3, 9), Drijf(r, 3, 9); s.klap = [0., 0., 0]; s.klapt = r.uniform(4, 15); s.zw = [9., 1., 1.]; s.zwt = r.uniform(3, 12); s.kauwfase = 0.; s.kauw = Veer(f=.8)
    def nieuwe_adem(s):
        """Duur van in, uit en pauze voor de volgende teug, en hoe diep hij is."""
        A, q = s.pr.ADEM, s.insp; g = s.r.uniform(.86, 1.16) / s.e["adem"]; k = 1 / (1 + A["sneller"] * q); s.duur = dict(uit=A["uit"] * g * max(k, .56), in_=A["in_"] * g * max(k, .50), rust=A["rust"] * g * s.r.uniform(.6, 1.4) * max(1 - 1.25 * q, .02)); s.diep = klem(s.r.gauss(.62, .09) + .55 * q, .35, 1.25)
        if q < .25 and s.r.random() < .05: s.diep *= 1.5; s.duur["in_"] *= 1.3          # af en toe een zucht
    def ademen(s, dt):
        s.ft += dt; d = s.duur[s.fase]; f = min(s.ft / max(d, .01), 1.)
        if s.fase == "uit": s.adem = s.van * (1 - (1 - (1 - f) ** 2.2))
        elif s.fase == "in_": s.adem = s.diep * vloei(f) ** .85
        if f >= 1:
            s.ft = 0.; s.fase = dict(uit="in_", in_="rust", rust="uit")[s.fase]
            if s.fase == "uit": s.van = s.adem
            if s.fase == "in_": s.nieuwe_adem()
        return s.adem
    def knipper(s, dt, moe, kans=0.):
        if s.kt > 0: s.kt += dt; f = s.kt / s.kd; s.kn = vloei(f / .35) if f < .35 else 1. if f < .45 else 1 - vloei((f - .45) / .55); s.kt = s.kt if f < 1 else 0.
        else:
            s.kwacht -= dt * (1 + 6 * kans)
            if s.kwacht < 0: s.kt = 1e-4; s.kd = s.r.uniform(.24, .38) * (1 + .8 * moe); s.kwacht = .15 if s.r.random() < .12 else klem(s.r.lognormvariate(math.log(s.pr.LEVEN["knipper"]), .55), 1.2, 25) / s.e["blik"]
        return s.kn if s.kt else 0.
    def stap(s, dt, v=0., last=0., alert=0., moe=0., blik=None, kop=None, kauwt=0., mond=0., snuift=0., geluid=None):
        """v m/s; last: extra inspanning (bergop, tillen); blik: (links in rad, omhoog in rad) ten opzichte van het lijf, of None; kop: eigen stand (kopZ, kopX) die voorgaat; geluid: richting links in rad."""
        p, r = s.pr, s.r; s.t += dt; doel = klem((abs(v) / p.LEVEN["v_max"]) ** 1.5 + last, 0., 1.); s.insp += (doel - s.insp) * dt / (p.LEVEN["op"] if doel > s.insp else p.LEVEN["neer"]); adem = s.ademen(dt); stil = klem(1 - abs(v) / .5, 0., 1.); d = [q.stap(dt) for q in s.dw]
        # blik: de ogen springen eerst, dan volgt de kop; ver opzij doet het lijf de rest (gedrag)
        s.sact -= dt
        if s.sact < 0: s.sact = r.uniform(.6, 3.5) * (1 - .5 * alert); s.sac = (r.uniform(-.14, .14), r.uniform(-.06, .06))
        bz, bx = blik or (d[0] * .30 * stil + d[0] * .08, d[1] * .10); kz = klem(bz * .85, -p.BLIK["kop_z"], p.BLIK["kop_z"]); kx = klem(bx * .7, *p.BLIK["kop_x"]) + .05 * alert - .10 * moe
        if kop: kz = kop[0] if kop[0] is not None else kz; kx = kop[1] if kop[1] is not None else kx
        z0 = s.kopz.x; s.kopz.naar(kz, dt, .50 + .35 * alert, p.BLIK["snel"]); s.kopx.naar(kx, dt, .45 + .25 * alert, p.BLIK["snel"]); rz = klem(bz - s.kopz.x, -.8, .8); rx = klem(bx - s.kopx.x, -.5, .5); oz = s.oz.naar(rz + s.sac[0], dt, 3.5); ox = s.ox.naar(rx + s.sac[1], dt, 3.5); m = p.BLIK["oog"]
        # ogen aan de zijkant: het oog aan de kant van het doel volgt helemaal, het andere half. Links + = het linkeroog naar achteren
        ol, or_ = klem(-oz * (1. if oz > 0 else .5), -m[0], m[0]), klem(oz * (1. if oz < 0 else .5), -m[0], m[0]); op = klem(ox, -m[1], m[1]); kn = s.knipper(dt, moe, abs(s.kopz.v) + abs(s.kopx.v)); zwaar = s.lid.naar(klem(.30 * moe - .10 * alert, 0., .5), dt); kn = max(kn, zwaar)
        # kaak: olifanten schuiven de onderkaak vooral naar voren en achteren; hier een open-dichtslag met een voor-achterwaartse schommeling
        k = s.kauw.naar(kauwt, dt); s.kauwfase += dt * 2 * math.pi * p.LEVEN["kauw"] * (1 + .12 * d[2]); c = math.sin(s.kauwfase); op_ = s.kaak.naar(-.27 * mond, dt); kaak = op_ - k * (.035 + .045 * max(c, 0.)); w = k * (.5 + .5 * math.sin(s.kauwfase - 1.1))
        # oren: los van elkaar, af en toe wapperen; bij aandacht naar voren, het oor aan de kant van het geluid het verst
        s.klapt -= dt
        if s.klapt < 0: s.klapt = r.uniform(7, 26) / s.e["oor"]; s.klap = [r.uniform(.8, 1.9), r.uniform(.25, .55) * (.7 if alert > .5 else 1.), r.choice((0, 1, 2, 2))]; s.klap0 = s.klap[0]
        oor = []
        for i in (0, 1):
            g = 0. if geluid is None else klem((geluid if i == 0 else -geluid) * .35, 0., .25); w_ = 0.
            if s.klap[0] > 0 and s.klap[2] in (i, 2): u = s.klap0 - s.klap[0]; w_ = s.klap[1] * math.sin(u * 2 * math.pi / .85 + i * .4) * math.sin(math.pi * klem(u / s.klap0, 0, 1))
            oor.append(s.oor[i].naar(.34 * alert + g + d[2 + i] * .07 - .08 * moe + w_, dt, 1.6 if w_ else 1.0))
        s.klap[0] -= dt; s.zwt -= dt
        if s.zwt < 0: s.zwt = r.uniform(5, 20); s.zw = [0., r.uniform(1.4, 3.6), r.uniform(.15, .42)]
        s.zw[0] += dt; u = s.zw[0] / s.zw[1]; st = s.staart.naar(s.zw[2] * math.sin(s.zw[0] * 2 * math.pi / 1.3) * math.sin(math.pi * klem(u, 0, 1)) if u < 1 else 0., dt, 1.2)
        g = dict(gLeef=1., gAdem=adem, gKopZ=s.kopz.x, gKopX=s.kopx.x + .006 * (adem - .5) + .02 * d[3] * stil, gOorL=oor[0], gOorR=oor[1], gStaart=st); half, dicht = 1 - abs(2 * klem(kn, 0, 1) - 1), max(2 * min(kn, 1) - 1, 0.)
        lid = lambda q: {f"oog_{q}": (0., op, ol if q == "L" else or_), f"lid_boven_{q}": (0., op * .4, 0.), f"lid_onder_{q}": (0., op * .25, 0.)}
        return dict(gang=g, adem=adem, inspanning=s.insp, knipper=kn, krom={"adem_borst": adem * (.75 + .5 * s.insp), "adem_buik": adem, "kauw": w, **{f"knipper_{n}_{q}": x for n, x in (("half", half), ("dicht", dicht)) for q in "LR"}}, hoek={"kaak": (0., kaak, 0.), **lid("L"), **lid("R")})
