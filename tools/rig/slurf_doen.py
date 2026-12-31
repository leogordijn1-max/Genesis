"""Handelingen van de slurf voor een vrij lopend dier: hangen, tasten, ruiken, aanraken, pakken en naar de mond brengen. Bouwt op de geteste tijdlijnen van proeven_slurf.py.

D = Doen(zaad); D.begin("tasten"); w = D.stap(dt, plek=(x, y, z, koers), ...)      w = stuurwaarden voor de slurf in de wereld, plus w_kop = (kopZ, kopX of None) en mond 0-1
Alle doelen staan in de ruimte van het dier (neus naar -x) of zijn een voorwerp. Elke handeling begint bij de waarden van dat moment, dus overgaan kan altijd zonder sprong.
"""
import math, random
import proeven_slurf as PS
from slurf_regie import vloei
from leven import Drijf
HANG = dict(krul=6., krul_punt=0., zwaai=0., rol=0., tonus=.55, traag=.6, golf_x=0., doel=(-2.62, -.13, .42), doel_kracht=0., doel_richting=(0., 0., -1.), richting_kracht=0., vinger=0., duim=0., punt_x=0., punt_z=0., strek=0., wrijving=.6, kopx=None, mond=0.)
RIJ = ("doel", "doel_richting")
MOND = (-2.10, -.04, 1.92)          # hier staat de punt bij de open bek: 10 cm van het hart van de bek, 2 cm druk op lip en slurf (gezocht over 24 standen)
KOP = -.30          # rad: zo ver zakt de kop bij werk op de grond, gelijk aan KOP_LAAG in proeven_slurf.py


class Doen:
    def __init__(s, zaad=0): s.r = random.Random(zaad * 7 + 5); s.nu = dict(HANG, kopx=0.); s.wat, s.t, s.spoor, s.duur = "hangen", 0., {}, 0.; s.dr = [Drijf(s.r, 2.5, 7) for _ in range(4)]; s.merk = []; s.voer = None
    @property
    def bezig(s): return s.wat != "hangen"
    def begin(s, wat, **k):
        S, merk = getattr(s, "_" + wat)(**k); s.wat, s.t, s.merk = wat, 0., sorted(merk); s.spoor = {}; s.kopvrij = "kopx" not in {q for _, w in S for q in w}
        for t, w in sorted(S, key=lambda q: q[0]):
            for q, v in w.items(): s.spoor.setdefault(q, [(0., s.nu[q] if s.nu[q] is not None else 0.)] if t > 0 else []).append((t, v))
        for q in HANG:          # wat deze handeling niet noemt gaat rustig terug naar hangen
            if q not in s.spoor and q not in ("doel", "doel_richting") and HANG[q] is not None: s.spoor[q] = [(0., s.nu[q]), (1.5, HANG[q])]
        s.duur = max(t for t, _ in S)
    def stop(s): s.begin("terug")
    # ---- handelingen: ([(t, waarden)], [(t, merk)]). Een merk vertelt het gedrag wat er op dat moment gebeurt.
    def _kop(s, *r): return [(t, dict(kopx=h)) for t, h in r]
    def _terug(s): b = s.nu["doel_kracht"] > .3 or s.nu["rol"] > .2; return (PS.terug(0.) if b else [(0., {}), (1.6, dict(rol=0., krul=6., krul_punt=0., golf_x=0., strek=0., punt_x=0.))]) + s._kop((0., s.nu["kopx"] or 0.), (1.8, 0.)), []
    def _tasten(s, n=4):
        r = s.r; S = PS.reik(.1, (-2.6, -.1, .32), (-.35, 0, -.94), .6); t = 3.0; y = -.1
        for _ in range(n): t += r.uniform(.8, 1.7); y = max(min(y + r.uniform(.25, .6) * r.choice((-1, 1)), .4), -.55); S.append((t, dict(doel=(-r.uniform(2.6, 3.0), y, .035), punt_x=r.uniform(-14, 18))))
        S.append((t, dict(doel_kracht=1., richting_kracht=.6))); S.append((t + 1., dict(doel=(-2.75, -.2, .28), punt_x=0.))); return S + PS.terug(t + 1.) + s._kop((1.6, 0.), (3.2, KOP), (t + .8, KOP), (t + 2.6, 0.)), [(3.6, "grond")]
    def _ruiken(s, hoog=1.65, opzij=0.):
        r = s.r; t = 3.6; S = PS.reik(.1, (-2.95, opzij * .3 - .1, 1.05), rk=0.) + [(t, dict(doel=(-3.0, opzij - .1, hoog), krul_punt=0.))]
        for _ in range(r.randint(2, 3)): t += r.uniform(1., 2.); S.append((t, dict(doel=(-r.uniform(2.9, 3.1), opzij + r.uniform(-.35, .3), hoog + r.uniform(-.22, .15)), krul_punt=-r.uniform(10, 45))))
        S.append((t, dict(doel_kracht=1.))); S.append((t + .5, dict(krul_punt=0.))); return S + PS.terug(t + .5) + s._kop((1., 0.), (3., .10), (t, .10), (t + 2., 0.)), [(3.6, "lucht")]
    def _aanraken(s, punt=(-2.9, -.1, .8)):
        r = s.r; x, y, z = punt; laag = z < .7; S = PS.reik(.1, (x + .16, y, z + .05), rk=0.); t = 3.4; M = [(3.9, "raak")]
        for _ in range(r.randint(3, 5)): t += r.uniform(.6, 1.3); S.append((t, dict(doel=(x - r.uniform(-.02, .06), y + r.uniform(-.22, .22), max(z + r.uniform(-.18, .16), .05)), punt_x=r.uniform(-20, 25), vinger=r.uniform(-8, 20), duim=r.uniform(-12, 10))))
        S.append((t, dict(doel_kracht=1.))); S.append((t + .8, dict(doel=(x + .3, y, z + .12), punt_x=0., vinger=0., duim=0.))); return S + PS.terug(t + .8) + s._kop((1.6, 0.), (3.2, KOP * .7 if laag else -.06), (t + .6, KOP * .7 if laag else -.06), (t + 2.4, 0.)), M
    def _oprollen(s): t = s.r.uniform(1., 2.4); return [(0., dict(rol=0.)), (2.8, dict(rol=.5, krul=24.)), (2.8 + t, dict(rol=.5, krul=24.)), (5.6 + t, dict(rol=0., krul=6.))], [(2.8, "rol")]
    def _rust_grond(s, duur=12.): return [(0., {}), (2.2, dict(krul=62., krul_punt=26., strek=.85, tonus=.5, duim=10.)), (duur, dict(krul=52., krul_punt=26., strek=.85, tonus=.5, duim=10.)), (duur + 2.6, dict(krul=6., krul_punt=0., strek=0., tonus=.55, duim=0.))] + s._kop((.8, 0.), (3., -.40), (duur, -.36), (duur + 2.4, 0.)), [(3., "ligt")]
    def _pakken(s): return PS.pak(.2, "voer") + [(5.2, dict(doel=("voer", 0, 0, .03), krul_punt=0., krul=0., doel_kracht=1., richting_kracht=.8, **PS.DICHT)), (6.0, dict(doel=("voer", 0, 0, .14)))] + s._kop((1.7, 0.), (3.3, KOP), (6., KOP)), [(3.4, "bij"), (5.95, "greep")]
    def _naar_mond(s): return [(0., dict(krul_punt=s.nu["krul_punt"], krul=s.nu["krul"], doel_kracht=1., richting_kracht=.8, **PS.DICHT)), (1.4, dict(doel=(-2.72, -.10, .80), richting_kracht=0., krul_punt=-60.)), (2.6, dict(doel=(-2.35, -.06, 1.12), krul=20., krul_punt=-170.)), (4.2, dict(doel=MOND, krul=20., krul_punt=-180.)), (5.2, dict(doel=MOND, **PS.DICHT))] + s._kop((0., KOP), (1.6, 0.), (3., .08), (5.2, .08)) + [(1.8, dict(mond=0.)), (3.2, dict(mond=1.)), (5.2, dict(mond=1.))], [(4.9, "mond")]
    def _loslaten(s): return [(0., dict(doel=MOND, doel_kracht=1., krul=20., krul_punt=-180., mond=1., **PS.DICHT)), (.5, dict(**PS.OPEN, doel=MOND)), (1.1, dict(mond=0.)), (1.3, dict(krul_punt=-150., doel=(-2.38, -.06, 1.10))), (2.6, dict(krul=0., krul_punt=0., doel=(-2.72, -.10, .75), vinger=0., duim=0.))] + PS.terug(2.6) + s._kop((0., .08), (2.4, 0.)), [(.35, "los")]
    def _sneeuw(s): return PS.reik(.1, (-2.75, -.1, .30), PS.SCHUIN, **PS.OPEN) + [(3.6, dict(doel=(-2.78, -.1, .03), **PS.OPEN)), (4.3, dict(doel=(-2.70, .05, .03), **PS.DICHT)), (5., dict(doel=(-2.70, .05, .10), krul_punt=0., krul=0., richting_kracht=.6, **PS.DICHT)), (6.4, dict(doel=(-2.72, -.10, .80), richting_kracht=0., krul_punt=-60.)), (7.6, dict(doel=(-2.35, -.06, 1.12), krul=20., krul_punt=-170.)), (9., dict(doel=MOND, krul=20., krul_punt=-180., doel_kracht=1.)), (9.6, dict(**PS.DICHT)), (10.1, dict(**PS.OPEN, doel=MOND)), (11.2, dict(krul_punt=-150., doel=(-2.38, -.06, 1.10))), (12.5, dict(krul=0., krul_punt=0., doel=(-2.72, -.10, .75)))] + PS.terug(12.5) + s._kop((1.7, 0.), (3.3, KOP), (5., KOP), (6.8, .08), (10., .08), (12., 0.)) + [(7., dict(mond=0.)), (8.2, dict(mond=1.)), (10., dict(mond=1.)), (10.8, dict(mond=0.))], [(4., "hap"), (9.9, "slik")]
    # ----
    def _w(s, q, p):
        """Waarde van een sleutel; een voorwerp wordt een plek in de ruimte van het dier."""
        if isinstance(q, tuple) and isinstance(q[0], str):
            m = [(a + b) / 2 for a, b in zip(s.voer["a0"], s.voer["b0"])]; dx, dy, c, n = m[0] - p[0], m[1] - p[1], math.cos(p[3]), math.sin(p[3]); return dx * c + dy * n + q[1], -dx * n + dy * c + q[2], m[2] - p[2] + q[3]
        return q
    def stap(s, dt, plek, v=0., alert=0.):
        s.t += dt; gebeurd = [m for t, m in s.merk if s.t - dt < t <= s.t]; d = [q.stap(dt) for q in s.dr]
        if s.wat != "hangen":
            for q, r in s.spoor.items():
                w = s._w(r[-1][1], plek)
                for (t0, a), (t1, b) in zip(r, r[1:]):
                    if s.t < t1: f = vloei((s.t - t0) / (t1 - t0)); a, b = s._w(a, plek), s._w(b, plek); w = tuple(x + (y - x) * f for x, y in zip(a, b)) if q in RIJ else a + (b - a) * f; break
                s.nu[q] = w
            if s.t >= s.duur: gebeurd.append("klaar"); s.wat = "klaar" if s.nu["doel_kracht"] > .05 else "hangen"
        else:          # hangen: spanning, krul en zwaai dwalen langzaam; bij lopen iets meer spanning
            loop = min(abs(v) / 1.3, 1.); f = 1 - math.exp(-dt / .8); doel = dict(HANG, krul=7. + 9. * d[0] + 5. * loop, zwaai=(9. - 3. * loop) * d[1], krul_punt=14. * max(d[2], 0.), tonus=.50 + .10 * loop + .12 * alert, golf_x=8. * d[3], kopx=0.)
            for q, w in doel.items():
                if q not in RIJ: s.nu[q] += (w - s.nu[q]) * f
        c, n = math.cos(plek[3]), math.sin(plek[3]); uit = {q: w for q, w in s.nu.items() if q not in ("kopx", "mond", *RIJ)}; x, y, z = s.nu["doel"]; uit["doel"] = (plek[0] + x * c - y * n, plek[1] + x * n + y * c, plek[2] + z); x, y, z = s.nu["doel_richting"]; uit["doel_richting"] = (x * c - y * n, x * n + y * c, z)
        return uit, (None if s.wat == "hangen" or s.kopvrij else s.nu["kopx"]), s.nu["mond"], gebeurd
