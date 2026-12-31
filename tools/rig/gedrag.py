"""Zelfstandig gedrag: kiest wat een dier gaat doen en voert dat stap voor stap uit. Gewoon Python zonder pakketten; draait los in een proef en in het spel.

B = Brein(geest, wereldmodule, kaart, zaad); uit = B.stap(dt, zicht)
  zicht   dict(x, y, z, koers, v, prikkels=[...], greep=bool, slurf=[merken van slurf_doen])
  uit     dict(wens={v, draai, zij, nood}, blik, kop, alert, moe, kauwt, slurf=(naam, waarden) of None)

Opbouw: elke behoefte geeft elk gedrag een score (utility). De hoogste wint, met een toeslag voor wat al bezig is, een aftrek voor wat net gedaan is en een beetje toeval. Het gekozen gedrag is een reeks stappen
(een Python-generator) die pas verder gaat als de vorige stap echt klaar is: eerst aankomen, dan stilstaan, dan pakken. Een prikkel met meer gewicht dan het lopende gedrag onderbreekt; het gedrag ruimt dan eerst zijn slurf op.
Waarom deze vorm: een gedragsboom of toestandsmachine groeit per nieuw gedrag met verbindingen; hier is een nieuw gedrag een functie en een scoreregel. GOAP zoekt zelf ketens, maar is lastig te sturen en te controleren voor vier of vijf vaste ketens.
"""
import math, random
from leven import hoek, klem
NAMEN = {"staan": "rustig stilstaan", "kijken": "omgeving bekijken", "wandelen": "rondwandelen", "kiezen": "bestemming kiezen", "onderzoeken": "plek onderzoeken", "tasten": "grond aftasten", "zoeken": "voedsel zoeken", "naar_voer": "naar voedsel lopen", "pakken": "voedsel pakken", "mond": "naar de mond brengen", "kauwen": "kauwen", "ontspannen": "slurf ontspannen", "volgen": "kijken naar beweging", "luisteren": "kijken naar geluid", "ontwijken": "obstakel ontwijken", "keren": "van richting veranderen", "alert": "waakzaam", "herstellen": "tot rust komen", "elders": "naar een andere plek", "rusten": "rusten", "ruiken": "geuren opvangen", "drinken": "sneeuw happen", "vast": "loskomen", "oprollen": "slurf oprollen"}


class Brein:
    def __init__(s, geest, W, kaart, zaad=0, eigen=None):
        s.g, s.W, s.k = geest, W, kaart; s.r = random.Random(zaad * 13 + 1); s.e = dict(tempo=1., nieuws=1., schrik=1., eetlust=1.) | (eigen or {}); r = s.r
        s.nood = dict(honger=r.uniform(.3, .6), dorst=r.uniform(0, .3), rust=r.uniform(0, .3), nieuws=r.uniform(.3, .7), energie=0.); s.t = 0.; s.alert = 0.; s.uitwijk = None; s.gedrag, s.sinds, s.stapnaam = "staan", 0., "staan"; s.gedaan = {}; s.gezien = {}; s.mislukt = {}; s.voer = {}; s.log = []; s.wens = dict(v=0., draai=0., zij=0., nood=False); s.blik = None; s.kauwt = 0.; s.moe = 0.; s.slurf = None; s.doel = None; s.weg = []; s.bezig = None; s.kans = 0.; s.punt = None; s.stil_op = (0., 0., 0.); s.prikkel = None; s.gewend = {}; s.vast = 0; s.route_n = 0; s.recent = []; s.opzij = None; s.hervat = None; s.plan = []; s.wie = zaad          # plan: gedragingen die eerst aan de beurt komen (demonstratie, proeven)
        for i, q in enumerate(W.VOER): s.voer[i] = dict(x=q[0], y=q[1], koers=q[2], wat=q[3], op=False)
    # ---- hulpjes
    def meld(s, naam, **k):
        if naam != s.stapnaam or k: s.stapnaam = naam; s.log.append(dict(t=round(s.t, 1), wat=naam, x=round(s.z["x"], 1), y=round(s.z["y"], 1), **k))
    def lokaal(s, x, y): dx, dy, c, n = x - s.z["x"], y - s.z["y"], math.cos(s.z["koers"]), math.sin(s.z["koers"]); return dx * c + dy * n, -dx * n + dy * c
    def richting(s, x, y): return hoek(math.atan2(s.z["y"] - y, s.z["x"] - x) - s.z["koers"])          # links +
    def kijk(s, x, y, h=1.): d = max(math.hypot(x - s.z["x"], y - s.z["y"]), .5); s.blik = (s.richting(x, y), math.atan2(h + s.z["z"] * 0 - 2.4, d))
    def stop(s): s.wens = dict(v=0., draai=0., zij=0., nood=False)
    def wacht(s, t):
        e = s.t + t
        while s.t < e: yield
    def slurf_af(s, naam, **k):
        """Begin een handeling en wacht tot hij klaar is. Geeft de merken terug."""
        s.slurf = (naam, k); M = set(); yield; yield
        while True:
            M |= set(s.z.get("slurf", ()))
            if "klaar" in M: return M
            yield
    # ---- lopen
    def tussen(s):
        """Iets hards dat binnen de zwaai van de slagtanden voor hem staat, of None."""
        return next((b for b in getattr(s.W, "HARD", ()) if math.hypot(b[0] - s.z["x"], b[1] - s.z["y"]) < b[2] + 4.2 and abs(s.richting(b[0], b[1])) < 1.1), None) if getattr(s.g, "TANDEN", ()) else None
    def vrijmaken(s):
        """Staat er iets hards binnen de zwaai van de slagtanden, dan eerst achteruit, met dat ding midden tussen de tanden. Meteen draaien zou er een tand doorheen halen."""
        e = s.t + 9.
        while (b := s.tussen()) and s.t < e:
            c, n = math.cos(s.z["koers"]), math.sin(s.z["koers"]); f = s.richting(b[0], b[1])
            if not s.k.vrij(s.z["x"] + 1.3 * c, s.z["y"] + 1.3 * n): break
            s.wens = dict(v=-.45 if abs(f) < .16 else -.12, draai=klem(f * .9, -.2, .2), zij=0., nood=False); yield
        s.stop()
    def draai_naar(s, h, marge=.12, tot=14.):
        """Draai op de plaats tot de koers klopt."""
        if abs(hoek(h - s.z["koers"])) > max(marge, .3): yield from s.vrijmaken()
        e = s.t + tot
        while abs(hoek(h - s.z["koers"])) > marge and s.t < e: f = hoek(h - s.z["koers"]); s.wens = dict(v=0., draai=klem(f * 1.1, -.26, .26), zij=0., nood=False); s.blik = (klem(f, -.9, .9), -.05); yield
        s.stop()
    def loop(s, doel, v, ruim=.6, eind=None):
        """Loop naar doel om alles heen. eind = koers waarin hij aan moet komen. Geeft True als hij er is."""
        zt = s.k.zoek((s.z["x"], s.z["y"]), doel); s.route_n += 1
        for _ in zt: s.stop(); yield
        if not zt.weg: return False
        s.weg = list(zt.weg); yield from s.vrijmaken()
        if eind is not None: s.weg = s.weg[:-1] + ([p] if (p := (doel[0] + 3.2 * math.cos(eind), doel[1] + 3.2 * math.sin(eind))) and s.k.vrij(*p) and math.dist((s.z["x"], s.z["y"]), doel) > 4.5 else []) + [doel]          # ervoor een aanlooppunt, zodat hij al goed staat
        t0 = s.t; vast = (s.t, s.z["x"], s.z["y"], s.z["koers"]); drift = s.r.uniform(.94, 1.06) * s.e["tempo"]; pogingen = 0
        while s.weg:
            x, y = s.weg[0]; d = math.hypot(x - s.z["x"], y - s.z["y"]); laatste = len(s.weg) == 1
            if d < (ruim if laatste else 1.5): s.weg.pop(0); vast = (s.t, s.z["x"], s.z["y"], s.z["koers"]); continue
            f = s.richting(x, y); rest = d + sum(math.dist(a, b) for a, b in zip(s.weg, s.weg[1:])); vv = min(v * drift, math.sqrt(2 * .22 * max(rest - ruim * .5, .02)) + .08); vv *= max(0., 1 - abs(f) / 1.15) if abs(f) < 1.15 else 0.
            if laatste and d < 1.6 and abs(f) > .9: break
            s.wens = dict(v=vv, draai=klem(f * .85, -.28, .28), zij=0., nood=False)
            if s.punt is None: s.blik = (klem(f * 1.1, -.8, .8), -.10 + .03 * math.sin(s.t * .6))
            if s.t - vast[0] > 5.:          # komt hij nog vooruit?
                if math.hypot(s.z["x"] - vast[1], s.z["y"] - vast[2]) < .35 and abs(hoek(s.z["koers"] - vast[3])) < .2:
                    pogingen += 1; s.vast += 1; s.meld("vast", poging=pogingen)
                    if pogingen > 2: s.stop(); return False
                    e = s.t + 3.5
                    while s.t < e: s.wens = dict(v=-.4, draai=.10 * (1 if pogingen % 2 else -1), zij=0., nood=False); yield
                    zt = s.k.zoek((s.z["x"], s.z["y"]), doel)
                    for _ in zt: s.stop(); yield
                    if not zt.weg: return False
                    s.weg = list(zt.weg)
                vast = (s.t, s.z["x"], s.z["y"], s.z["koers"])
            if s.t - t0 > 150: s.stop(); return False
            yield
        s.stop(); return True
    def sta_stil(s, tot=5.):
        s.stop(); e = s.t + tot
        while abs(s.z["v"]) > .02 and s.t < e: yield
        yield from s.wacht(.4)
    def schuif(s, x, y, plek, tot=30.):
        """Laatste centimeters: zet het punt (x, y) precies op `plek` in de ruimte van het dier, met kleine passen."""
        g, e = s.g, s.t + tot; goed = 0.
        while s.t < e:
            a, b = s.lokaal(x, y); ex, ey = plek[0] - a, b - plek[1]          # vooruit is -x
            if abs(ex) < g.SPELING[0] and abs(ey) < g.SPELING[1]:
                s.stop(); goed += 1; yield
                if goed > 40 and abs(s.z["v"]) < .02: return True
                continue
            goed = 0.; h = -math.atan2(ey, -plek[0]) if abs(ey) > .16 else 0.; s.wens = dict(v=klem(ex * .9, -.30, .42) if abs(ex) > .06 else 0., draai=klem(h * 1.5, -.16, .16), zij=klem(ey * 1.2, -.16, .16) if abs(ey) > .05 and abs(ey) <= .30 else 0., nood=False); s.kijk(x, y, .1); yield
        s.stop(); return abs(ex) < g.SPELING[0] * 1.6 and abs(ey) < g.SPELING[1] * 1.6
    def tandruimte(s, x, y, koers, kop=0.):
        """Kleinste afstand (m) tussen de slagtanden en iets hards als het dier zo zou staan en zijn kop zo ver draait (rad, links +). Zonder TANDEN in het profiel: altijd ruimte."""
        T = getattr(s.g, "TANDEN", ()); c, n = math.cos(koers), math.sin(koers); d = 9.; ck, nk = math.cos(kop), math.sin(kop); X = -1.45          # nek
        for bx, by, r, h in getattr(s.W, "HARD", ()):
            dx, dy = bx - x, by - y
            if dx * dx + dy * dy > (r + 5.) ** 2: continue
            a, b = dx * c + dy * n, -dx * n + dy * c; a, b = X + (a - X) * ck + b * nk, abs(-(a - X) * nk + b * ck); d = min(d, min(math.hypot(a - p, b - q) for p, q, _ in T) - r - T[0][2]) if T else d
        return d
    def tandwacht(s, dt):
        """Kijkt een seconde vooruit. Zou een slagtand iets raken, dan kiest hij voor even een andere beweging: rechtdoor, stilstaan of achteruit."""
        w, z = s.wens, s.z; h = z["koers"]
        if s.uitwijk and s.t < s.uitwijk[1]: s.wens = dict(s.uitwijk[0]); return
        s.uitwijk = None
        if not (w["v"] or w["draai"] or w["zij"]): return
        def na(v, d, zij=0.): k = h + d * .6; return s.tandruimte(z["x"] - (v * math.cos(k) + zij * math.sin(k)) * 1.2, z["y"] - (v * math.sin(k) - zij * math.cos(k)) * 1.2, h + d * 1.2)
        nu, straks = s.tandruimte(z["x"], z["y"], h), na(w["v"], w["draai"], w["zij"])
        if straks > .15 or straks >= nu: return
        d = w["draai"]; K = [(0., d), (0., d * .5), (-.4, 0.), (-.4, d * .7), (0., -d), (-.4, -d), (w["v"], 0.), (min(w["v"], .4), -d)]; q = max(K, key=lambda q: min(na(*q), .3) - (.12 if q[0] > 0 else 0.)); s.uitwijk = (dict(v=q[0], draai=q[1], zij=0., nood=False), s.t + .7); s.wens = dict(s.uitwijk[0])
    def kopwacht(s, blik):
        """Draait de kop niet verder dan de slagtanden toelaten. De kop neemt 85% van de blik voor zijn rekening (leven.py); hij kijkt dan dus minder ver opzij."""
        z = s.z; ruim = lambda f: s.tandruimte(z["x"], z["y"], z["koers"], klem(f * .85, -.9, .9))
        if ruim(0.) > 2.5: return blik
        b = s.tussen()
        if b and b[2] < .4: return (klem(blik[0], -.08, .08), *blik[1:]) if blik else (0., -.05)          # een paal tussen de tanden: kop recht tot hij erachter weg is, ook tijdens het achteruit lopen
        if not blik: return None if min(ruim(.4), ruim(-.4)) > .12 else (0., -.05)          # ook zonder doel dwaalt de kop wat
        goed = 0.
        for u in (.1, .2, .3, .4, .55, .7, .85, 1.):          # de hele zwaai telt, niet alleen waar hij uitkomt
            if ruim(blik[0] * u) < .16: break
            goed = u
        return (blik[0] * goed, *blik[1:])
    def standplaats(s, x, y, koersen, af=None):
        """Waar moet het lijf staan om bij (x, y) te kunnen? Kiest uit de koersen de beste vrije plek, of geeft None: dan kan het niet."""
        px, py = s.g.REIK if af is None else (-af, -.05); K = []
        for h in koersen:
            c, n = math.cos(h), math.sin(h); a, b = x - (px * c - py * n), y - (px * n + py * c)
            if max(abs(a), abs(b)) > s.W.RAND - 1 or not s.k.vrij(a, b): continue
            if s.k.ruimte(a - 1.9 * c, b - 1.9 * n) < (-.85 if af is None else -2.5) or s.k.ruimte(a + .9 * c, b + .9 * n) < -.5 or s.tandruimte(a, b, h) < .06: continue          # kop met slagtanden en achterhand moeten er ook passen
            hoog = abs(s.k.w.grond(x, y) - s.k.w.grond(a, b))
            if af is None and hoog > getattr(s.g, "HOOGTE", 9.): continue          # te hoog of te laag voor de slurf
            K.append((hoog * 12 + math.hypot(a - s.z["x"], b - s.z["y"]) + 2.2 * abs(hoek(h - math.atan2(s.z["y"] - y, s.z["x"] - x))), a, b, h))
        return min(K)[1:] if K else None
    # ---- gedragingen
    def _staan(s): s.meld("staan"); yield from s.sta_stil(); yield from s.wacht(s.r.uniform(4, 11))
    def _kijken(s):
        yield from s.sta_stil(); s.meld("kijken"); K = sorted(s.W.BEKIJK, key=lambda q: abs(math.hypot(q[0] - s.z["x"], q[1] - s.z["y"]) - 9) + s.r.uniform(0, 9))[:s.r.randint(2, 4)]
        for q in K:
            f = s.richting(q[0], q[1])
            if abs(f) > 2.2: continue
            e = s.t + s.r.uniform(1.8, 4.2)
            while s.t < e: s.kijk(q[0], q[1], q[2]); yield
        s.blik = None
    def bestemming(s, ver=(7., 20.)):
        """Een plek om heen te gaan: liefst een eind weg, ongeveer vooruit, en niet waar hij net was."""
        K = []
        for _ in range(26):
            a, d = s.z["koers"] + math.pi + s.r.gauss(0, 1.15), s.r.uniform(*ver); x, y = s.z["x"] + d * math.cos(a), s.z["y"] + d * math.sin(a)
            if max(abs(x), abs(y)) < s.W.RAND - 4 and s.k.vrij(x, y): K.append((sum(max(0, 1 - math.dist((x, y), p) / 9) for p in s.recent[-14:]) + s.k.kost[s.k.cel(x, y)] * .4 + s.r.uniform(0, .7), x, y))
        return min(K)[1:] if K else (0., 0.)
    def _wandelen(s, naam="wandelen", ver=(7., 20.)):
        s.meld("kiezen"); s.stop(); d = s.bestemming(ver); e = s.t + s.r.uniform(.8, 2.2); s.doel = d; f = s.richting(*d)
        while s.t < e: s.blik = (klem(f, -1., 1.), -.05); yield
        if abs(f) > 1.2: s.meld("keren"); yield from s.draai_naar(s.z["koers"] + f * .75, .25)
        s.meld(naam); ok = yield from s.loop(d, s.g.SNELHEID["wandel" if naam == "elders" else "kuier"] * s.r.uniform(.95, 1.2), 1.2)
        if not ok: s.mislukt[tuple(round(q) for q in d)] = s.t
        s.recent.append((s.z["x"], s.z["y"])); yield from s.sta_stil()
    def _elders(s): yield from s._wandelen("elders", (18., 34.))
    def _onderzoeken(s):
        K = [(q, i) for i, q in enumerate(s.W.BEKIJK) if s.t - s.gezien.get(i, -999) > 260 and s.t - s.mislukt.get(("b", i), -999) > 400]
        if not K: yield from s._kijken(); return
        q, i = min(K, key=lambda k: math.hypot(k[0][0] - s.z["x"], k[0][1] - s.z["y"]) + s.r.uniform(0, 10)); straal = next((b[2] for b in s.W.BLOK if math.dist(b[:2], q[:2]) < .1), .2); rots = q[3] == "rots"; af = straal + 4.15 if rots else straal + 2.85 if straal > .3 else 2.85; s.doel = q[:2]
        e = s.t + s.r.uniform(.8, 1.8); s.meld("kiezen", doel=q[3])
        while s.t < e: s.kijk(*q[:3]); yield
        p = s.standplaats(q[0], q[1], [k * math.pi / 8 for k in range(16)], af)
        if p is None: s.mislukt["b", i] = s.t; s.meld("ontwijken", doel=q[3], reden="geen plek om te staan"); return
        s.meld("elders"); paal = any(math.dist(b[:2], q[:2]) < .1 for b in getattr(s.W, "HARD", ())) and not rots; p1 = (p[0] + 2.6 * math.cos(p[2]), p[1] + 2.6 * math.sin(p[2])) if paal else p[:2]          # tussen de slagtanden past iets smals alleen als hij er recht op af loopt
        ok = yield from s.loop(p1, s.g.SNELHEID["wandel"], .7, p[2])
        if not ok: s.mislukt["b", i] = s.t; return
        yield from s.draai_naar(math.atan2(s.z["y"] - q[1], s.z["x"] - q[0]), .10); yield from s.schuif(q[0], q[1], (-af, -.05), 22. if paal else 14.); yield from s.sta_stil(); s.meld("onderzoeken", doel=q[3]); s.gezien[i] = s.t; x, y = s.lokaal(q[0], q[1]); e = s.t + s.r.uniform(.8, 2.)
        while s.t < e: s.kijk(*q[:3]); yield
        s.punt = q[:3]; h = klem(q[2], .25, 1.25)
        if rots: yield from s.slurf_af("ruiken", hoog=h + .25, opzij=klem(y, -.4, .3))          # de slagtanden steken verder uit dan de slurf reikt: een rots ruikt hij van een afstand
        else: yield from s.slurf_af("aanraken", punt=(max(x + straal, -3.15), klem(y, -.4, .3), h))
        s.punt = None
        s.meld("ontspannen"); s.nood["nieuws"] *= .25; yield from s.wacht(s.r.uniform(1, 3))
        if s.r.random() < .5: s.meld("tasten"); yield from s.slurf_af("tasten", n=s.r.randint(3, 5))
    def _tasten(s): yield from s.sta_stil(); s.meld("tasten"); s.blik = (0., -.5); yield from s.slurf_af("tasten", n=s.r.randint(3, 6)); s.nood["nieuws"] *= .6; s.meld("ontspannen"); yield from s.wacht(1.5)
    def _ruiken(s): yield from s.sta_stil(); s.meld("ruiken"); yield from s.slurf_af("ruiken", hoog=s.r.uniform(1.35, 1.8), opzij=s.r.uniform(-.4, .4)); s.nood["nieuws"] *= .7; s.meld("ontspannen"); yield from s.wacht(1.)
    def _oprollen(s): s.meld("oprollen"); yield from s.slurf_af("oprollen")
    def _drinken(s):
        W = s.W.Wereld; x = klem(s.z["x"] + s.r.uniform(-4, 4), W.SNEEUW_X[0] + 4, W.SNEEUW_X[1] - 4); y = W.SNEEUW[0] + (3.4 if s.z["y"] > sum(W.SNEEUW) / 2 else 0.); s.doel = (x, y); s.meld("elders", doel="sneeuw"); p = s.k.dichtbij(x, y - 1.2, 3.)
        if not p or not (yield from s.loop(p, s.g.SNELHEID["wandel"], .8, -math.pi / 2)): s.mislukt["sneeuw"] = s.t; return
        yield from s.draai_naar(-math.pi / 2, .2); yield from s.sta_stil(); s.meld("drinken")
        for _ in range(s.r.randint(2, 3)): yield from s.slurf_af("sneeuw"); s.kauwt = .6; yield from s.wacht(s.r.uniform(2, 4)); s.kauwt = 0.
        s.nood["dorst"] = 0.; s.meld("ontspannen")
    def _rusten(s):
        d = s.r.uniform(22, 46); yield from s.sta_stil(); s.meld("rusten"); e = s.t + d; s.blik = None
        if s.r.random() < .6: yield from s.wacht(3); s.slurf = ("rust_grond", dict(duur=max(d - 9, 6.)))
        while s.t < e: s.moe = min(s.moe + .003, 1.); s.nood["rust"] = max(s.nood["rust"] - .0008, 0); s.nood["energie"] = max(s.nood["energie"] - .0006, 0); yield
        s.moe = 0.; s.nood["rust"] = 0.
        while s.z.get("slurf_bezig"): yield
    def zie_voer(s):
        """Voedsel dat hij kan zien: dichtbij en niet achter zijn rug, of eerder gezien."""
        K = []
        for i, q in s.voer.items():
            if q["op"] or q.get("van", s.wie) != s.wie or s.t - s.mislukt.get(("v", i), -999) < 300: continue
            d = math.hypot(q["x"] - s.z["x"], q["y"] - s.z["y"])
            if d < s.g.ZICHT and (abs(s.richting(q["x"], q["y"])) < 2.3 or d < 6 or q.get("gezien")): q["gezien"] = True; K.append((d + 3 * abs(s.richting(q["x"], q["y"])), i))
        return sorted(K)
    def _eten(s):
        s.meld("zoeken"); e = s.t + s.r.uniform(1.5, 3.5); zij = s.r.choice((-1, 1))
        while s.t < e: s.blik = (zij * .7 * math.cos((e - s.t) * 1.6), -.35); yield
        K = s.zie_voer()
        if not K: s.nood["zoek"] = s.t; yield from s._wandelen("zoeken", (10., 24.)); return
        i = K[0][1]; v = s.voer[i]; s.doel = (v["x"], v["y"]); p = s.standplaats(v["x"], v["y"], [v["koers"] + math.pi / 2 + a for a in (0., math.pi, .3, -.3, math.pi + .3, math.pi - .3)])
        if p is None: s.mislukt["v", i] = s.t; s.meld("ontwijken", doel=i, reden="hij past er niet bij"); e = s.t + 3.5; yield from s.sta_stil(); s.kijk(v["x"], v["y"], .1); yield from s.wacht(2.); return
        v["van"] = s.wie; s.meld("naar_voer", doel=i); ok = yield from s.loop(p[:2], s.g.SNELHEID["doel"], .55, p[2])
        if not ok: s.mislukt["v", i] = s.t; return
        yield from s.draai_naar(p[2], .10); ok = yield from s.schuif(v["x"], v["y"], s.g.REIK); yield from s.sta_stil()
        for poging in range(3):
            if not ok: ok = yield from s.schuif(v["x"], v["y"], s.g.REIK, 12.); yield from s.sta_stil()
            if not ok: continue
            s.meld("pakken", doel=i, poging=poging + 1); s.kijk(v["x"], v["y"], .1); yield from s.slurf_af("pakken", voer=i)
            if s.z.get("greep"): break
            s.meld("ontspannen"); yield from s.slurf_af("terug"); ok = False
        if not s.z.get("greep"): s.mislukt["v", i] = s.t; s.meld("ontspannen", mislukt=i); yield from s.slurf_af("terug"); return
        v["bezig"] = True; s.meld("mond", doel=i); s.blik = None; yield from s.slurf_af("naar_mond")
        if not s.z.get("greep"): v["bezig"] = False; v.update(op=True, sinds=s.t); s.meld("ontspannen", verloren=i); yield from s.slurf_af("terug"); return          # onderweg gevallen: dit takje laat hij liggen
        s.slurf = ("loslaten", {}); v["op"] = True; v["sinds"] = s.t; s.nood["honger"] = max(s.nood["honger"] - s.g.ETEN["vol"], 0.); s.meld("kauwen", doel=i); e = s.t + s.r.uniform(*s.g.ETEN["kauwen"]); s.kauwt = 1.
        while s.t < e: s.kauwt = 1. if s.r.random() > .0025 else .3; yield
        s.kauwt = 0.; s.meld("ontspannen"); yield from s.wacht(s.r.uniform(1, 2.5))
        while s.z.get("slurf_bezig"): yield
    # ---- prikkels
    def _luisteren(s):
        x, y = s.prikkel[1:3]; s.stop(); s.meld("luisteren"); s.alert = max(s.alert, .75 * s.e["schrik"]); yield from s.wacht(s.r.uniform(.15, .4)); e = s.t + s.r.uniform(3, 5.5); f = s.richting(x, y)
        while s.t < e:
            s.blik = (klem(s.richting(x, y), -1.3, 1.3), 0.)
            if abs(f) > 1.1 and abs(s.richting(x, y)) > .5 and s.t > e - 4 and not s.tussen(): s.wens = dict(v=0., draai=klem(s.richting(x, y), -.2, .2), zij=0., nood=False)
            else: s.stop()
            yield
        yield from s._herstellen()
    def _volgen(s):
        s.stop(); s.meld("volgen"); s.alert = max(s.alert, .6 * s.e["schrik"]); eerst = True
        while s.prikkel and s.prikkel[0] == "beweging":
            x, y = s.prikkel[1:3]; f, d = s.richting(x, y), math.hypot(x - s.z["x"], y - s.z["y"]); s.blik = (klem(f, -1.2, 1.2), -.12)
            if d < 7 and eerst and s.nood["honger"] < 2: eerst = False; s.meld("alert"); s.alert = 1.
            s.wens = dict(v=-.4 if d < 5 and abs(f) < 1. else 0., draai=klem(f * .5, -.22, .22) if abs(f) > .55 and not s.tussen() else 0., zij=0., nood=False); yield
        yield from s._herstellen()
    def _herstellen(s):
        s.stop(); s.meld("herstellen"); e = s.t + s.r.uniform(2.5, 5)
        while s.t < e: s.blik = (s.blik[0] * .985, 0.) if s.blik else None; yield
        s.blik = None
        if s.r.random() < .25 and not s.z.get("slurf_bezig"): s.meld("ruiken"); yield from s.slurf_af("ruiken", hoog=s.r.uniform(1.3, 1.7), opzij=0.)
    # ---- kiezen
    def scores(s):
        n, e = s.nood, s.e; net = lambda q, t: max(0., 1 - (s.t - s.gedaan.get(q, -999)) / t); voer = bool(s.zie_voer()); S = dict(
            staan=.52, kijken=.46 + .25 * n["nieuws"], wandelen=.42 + .30 * n["nieuws"] - .3 * n["energie"], elders=.18 + .36 * n["nieuws"] - .4 * n["energie"], onderzoeken=(.22 + .62 * n["nieuws"]) * e["nieuws"], tasten=.40 + .24 * n["nieuws"] + .1 * n["honger"], ruiken=.30 + .22 * n["nieuws"], oprollen=.50,
            eten=(1.5 * n["honger"] ** 2 * e["eetlust"]) * (1. if voer else .7), drinken=1.2 * n["dorst"] ** 2 - (1 if s.t - s.mislukt.get("sneeuw", -999) < 200 else 0), rusten=1.1 * max(n["rust"], n["energie"]) ** 2)
        rem = dict(staan=45, kijken=70, wandelen=60, elders=120, onderzoeken=75, tasten=80, ruiken=110, oprollen=160, eten=12, drinken=150, rusten=150); return {q: w * (1 - .92 * net(q, rem[q])) + s.r.uniform(0, .26) for q, w in S.items()}
    def let_op(s):
        """Kijkt of een prikkel het lopende gedrag mag onderbreken. Een prikkel die vaker komt went."""
        P = s.z.get("prikkels") or []; zwaar = s.stapnaam in ("pakken", "mond")
        nu = next((p for p in P if p[0] == "beweging" and math.hypot(p[1] - s.z["x"], p[2] - s.z["y"]) < 17), None) or next((p for p in P if p[0] == "geluid" and math.hypot(p[1] - s.z["x"], p[2] - s.z["y"]) < 45), None)
        if s.prikkel and s.prikkel[0] == "beweging": s.prikkel = nu if nu and nu[0] == "beweging" else None
        if nu is None or zwaar or s.gedrag in ("volgen", "luisteren"): return
        w = s.gewend.get(nu[0], -999)
        if s.t - w < (80 if nu[0] == "beweging" else 60) / s.e["schrik"]: return
        s.gewend[nu[0]] = s.t; d = math.hypot(nu[1] - s.z["x"], nu[2] - s.z["y"])
        if nu[0] == "geluid" and (s.gedrag in ("eten", "drinken") or d > 24 or s.r.random() < .3): s.opzij = (nu[1], nu[2], s.t + s.r.uniform(1.6, 3.)); s.alert = max(s.alert, .45 * s.e["schrik"]); s.log.append(dict(t=round(s.t, 1), wat=s.stapnaam, x=round(s.z["x"], 1), y=round(s.z["y"], 1), opkijken=True)); return          # bezig of ver weg: alleen even opkijken
        s.hervat = s.gedrag if s.gedrag in ("eten", "onderzoeken", "drinken", "wandelen", "elders") else None; s.prikkel = nu; s.wissel("volgen" if nu[0] == "beweging" else "luisteren")
    def wissel(s, naam):
        if s.bezig: s.bezig.close()
        [q.pop("van") for q in s.voer.values() if q.get("van") == s.wie]
        s.gedaan[s.gedrag] = s.t; s.gedrag, s.sinds = naam, s.t; s.kauwt = 0.; s.punt = None; s.moe = 0. if naam != "rusten" else s.moe; s.weg = []; opruimen = s.z.get("slurf_bezig") and naam != "eten"; s.stop(); s.blik = None
        if opruimen: s.slurf = ("terug", {})
        s.bezig = getattr(s, "_" + naam)()
    def wijk(s, dt):
        """Andere dieren: inhouden als er een vlak voor de kop loopt, en na een paar seconden iets anders gaan doen."""
        voor = [d for x, y in s.z.get("anderen", ()) if (d := math.hypot(x - s.z["x"], y - s.z["y"])) < 7.5 and abs(s.richting(x, y)) < .75]
        if voor and s.wens["v"] > 0: s.wens = dict(s.wens, v=s.wens["v"] * klem((min(voor) - 5.4) / 2., 0., 1.)); s.kans += dt
        else: s.kans = max(s.kans - dt, 0.)
        if s.kans > 5 and s.gedrag != "volgen": s.kans = 0.; s.plan = ["elders"] if s.r.random() < .5 else ["kijken", "elders"]; s.wissel("herstellen")
    def stap(s, dt, zicht):
        s.t += dt; s.z = zicht; n, N = s.nood, s.g.NOOD; loopt = min(abs(zicht["v"]) / 1.2, 1.5)
        for k in ("honger", "dorst", "nieuws"): n[k] = min(n[k] + dt * N[k], 1.)
        n["rust"] = min(n["rust"] + dt * N["rust"] * (.5 + loopt), 1.); n["energie"] = min(max(n["energie"] + dt * N["energie"] * (loopt * 1.6 - .5), 0.), 1.); s.alert = max(s.alert - dt / 9., 0.); s.slurf = None
        for i, q in s.voer.items():
            if q["op"] and s.t - q["sinds"] > 210 and math.hypot(q["x"] - zicht["x"], q["y"] - zicht["y"]) > 9: q.update(op=False, bezig=False, terug=True)          # na een tijd ligt er weer iets
        s.let_op()
        if s.bezig is None: s.wissel("staan")
        try: next(s.bezig)
        except StopIteration:
            S = s.scores()
            if s.hervat: S[s.hervat] += .45; s.hervat = None          # weer verder met waar hij mee bezig was
            s.wissel(s.plan.pop(0) if s.plan else max(S, key=S.get)); s.keuze = S
            try: next(s.bezig)
            except StopIteration: pass
        s.wijk(dt); s.tandwacht(dt)
        if s.opzij: s.opzij = s.opzij if s.t < s.opzij[2] else None
        return dict(wens=s.wens, blik=s.kopwacht((klem(s.richting(*s.opzij[:2]), -1.2, 1.2), 0.) if s.opzij else s.blik), alert=s.alert, moe=s.moe, kauwt=s.kauwt, slurf=s.slurf, gedrag=NAMEN[s.stapnaam])
