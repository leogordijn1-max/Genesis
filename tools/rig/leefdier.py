"""Een dier dat uit zichzelf leeft: gedrag, levenstekens en slurfhandelingen samen, los van Blender en Unreal. leef_sim.py en leef_spel.py voeden dezelfde klasse.

D = Leefdier(profiel, geest, W, kaart, N, zaad)
u = D.voor(dt, x, y, z, koers, v, prikkels)      voor het rekenen: wens (lopen), gang (invoer gang_kern), krom, hoek, slurf (stuurwaarden), obstakels, grijp
D.na(dt, P, QS, raak, kop)                          na het rekenen: heeft de slurf iets vast, valt er iets, ligt het in de bek. kop = (plek, draaiing) ten opzichte van de rust
D.dingen()                                           [(nummer, a, b, zichtbaar)] van al het voer
Een voorwerp hecht alleen als vinger en duim het allebei echt raken (slurf_regie.py). Pas bij de open bek gaat het van slurf naar kaak.
"""
import math
import gedrag, leven, slurf_doen, slurf_regie as RG
TAK = (.4045, .016)          # lengte van het hart en straal van een takje, m
BEK = (-1.93, -.03, 1.93)          # waar het takje de bek in gaat, ruststand; daarna schuift het naar binnen
BEK_IN = (.52, 0., .26)


class Leefdier:
    def __init__(s, profiel, geest, W, kaart, N, zaad=0, eigen=None, vloer=None, L=None, samen=None):
        e = eigen or {}; s.W, s.zaad, s.N, s.L = W, zaad, N, L; s.hoog = vloer or (lambda x, y: kaart.w.hoogte(x, y)); s.brein = gedrag.Brein(geest, W, kaart, zaad, e.get("geest")); s.leven = leven.Leven(profiel, zaad, e.get("leven")); s.doen = slurf_doen.Doen(zaad); s.merk = []; s.regie = None; s.i = None; s.tk = 0.; s.gepakt = 0; s.log = []; s.ding = {i: s.leg(q) for i, q in s.brein.voer.items()}; s.t = 0.; s.verlies = 0
        if samen: s.brein.voer, s.ding = samen.brein.voer, samen.ding          # hetzelfde voer als een ander dier in deze wereld
    def leg(s, q): c, n, h = math.cos(q["koers"]) * TAK[0] / 2, math.sin(q["koers"]) * TAK[0] / 2, TAK[1]; return dict(a=(q["x"] - c, q["y"] - n, s.hoog(q["x"] - c, q["y"] - n) + h), b=(q["x"] + c, q["y"] + n, s.hoog(q["x"] + c, q["y"] + n) + h), r=h, wat="takje", grijp=True, weg=False)
    @property
    def greep(s): return s.regie is not None and s.regie.d["voer"]["staat"] == "vast"
    def pak(s, i): s.i = i; d = s.ding[i]; s.regie = RG.Regie(dict(sleutels=[], dingen=dict(voer={k: d[k] for k in ("a", "b", "r", "wat", "grijp")})), RG.STANDAARD, s.N); s.regie.vloer = s.hoog; s.regie.L = s.L; s.doen.voer = s.regie.d["voer"]
    def voor(s, dt, x, y, z, koers, v, prikkels=(), last=0., hand=None, anderen=()):
        """hand: iemand anders stuurt (dict met wens en eventueel slurf en blik); adem, ogen, oren en staart blijven leven."""
        s.t += dt; s.dt = dt; s.plek = (x, y, z, koers); B, D = s.brein, s.doen
        for i, q in B.voer.items():
            if q.pop("terug", None): s.ding[i] = s.leg(q)
        zicht = dict(x=x, y=y, z=z, koers=koers, v=v, prikkels=prikkels, greep=s.greep, slurf=s.merk, slurf_bezig=D.bezig, anderen=anderen)
        if hand is None: u = B.stap(dt, zicht)
        else: B.z = zicht; B.bezig = None; B.blik = None; u = dict(dict(blik=None, alert=0., moe=0., kauwt=0., slurf=None, gedrag="handbediening"), **hand)
        s.merk = []
        if u["slurf"]:
            n, a = u["slurf"]; a = dict(a)
            if "voer" in a: s.pak(a.pop("voer"))
            D.begin(n, **a)
        w, kopx, mond, s.merk = D.stap(dt, s.plek, v, u["alert"])
        if "greep" in s.merk: s.log.append((round(s.t, 2), "greep", s.greep))
        if "mond" in s.merk and s.greep: s.log.append((round(s.t, 2), "mond", round(s.bek_af(), 3)))
        l = s.leven.stap(dt, v=v, last=last, alert=u["alert"], moe=u["moe"], blik=u["blik"], kop=None if kopx is None else (None if kopx > -.05 else .0, kopx), kauwt=u["kauwt"], mond=mond, geluid=u["blik"][0] if u["blik"] and u["alert"] > .4 else None)
        g_ = s.brein.k.w.grond; obst = [((bx, by, g_(bx, by)), (bx, by, g_(bx, by) + max(h - r * .8, .2)), r * .93, 3) for bx, by, r, h in s.W.BLOK if math.hypot(bx - x, by - y) < r + 4.2][:4]
        obst += [((q.x + q.l * q.s, q.y - q.l * q.c, g_(q.x + q.l * q.s, q.y - q.l * q.c) + q.r * .85), (q.x - q.l * q.s, q.y + q.l * q.c, g_(q.x - q.l * q.s, q.y + q.l * q.c) + q.r * .85), q.r, 3) for q in s.W.STAMMEN if math.hypot(q.x - x, q.y - y) < 6.5]
        d = s.regie.d["voer"] if s.regie else None; g = [] if d is None or d["staat"] == "bek" else [(d["la"], d["lb"], d["r"], 1.) if d["staat"] == "vast" else (d["a"], d["b"], d["r"], 0.)]
        return dict(u, gang=l["gang"], krom=l["krom"], hoek=l["hoek"], adem=l["adem"], inspanning=l["inspanning"], leef=u, slurf={k: q for k, q in w.items()}, obstakels=obst, grijp=g)
    def in_bek(s, diep):
        """Lijn van het takje in de bek: dwars erin, en steeds dieper."""
        p, q = s.kop; m = tuple(a + b * diep for a, b in zip(BEK, BEK_IN)); f = lambda e: tuple(a + b for a, b in zip(p, RG.qdraai(q, tuple(c - o for c, o in zip(e, s.KOP0))))); return f((m[0] - .10, m[1] - .02, m[2] - .16)), f((m[0] + .10, m[1] + .02, m[2] + .20))
    KOP0 = (-1.42, 0., 2.70)
    def bek_af(s):
        """Afstand van het takje in de slurf tot de bek, m."""
        d = s.regie.d["voer"]; a, b = s.in_bek(0.); m = tuple((x + y) / 2 for x, y in zip(a, b)); return RG.af(m, d["a"], d["b"])[0]
    def na(s, dt, P, QS, raak, kop):
        s.kop = kop
        if not s.regie: return
        d = s.regie.d["voer"]; D = s.doen
        if d["staat"] != "bek":
            was = d["staat"]; s.regie.na(s.t, dt, P, QS, None, raak)
            if was != "vast" and d["staat"] == "vast": s.gepakt += 1
            if was == "vast" and d["staat"] == "valt": s.verlies += 1; s.log.append((round(s.t, 2), "verloren", D.wat))
            if d["staat"] == "vast" and D.wat == "loslaten" and D.t > .2: d["staat"] = "bek"; s.tk = 0.; d["a1"], d["b1"] = d["a"], d["b"]
        else:
            s.tk += dt; f = RG.vloei(s.tk / .9); a, b = s.in_bek(RG.vloei((s.tk - .7) / 6.)); d["a"], d["b"] = tuple(x + (y - x) * f for x, y in zip(d["a1"], a)), tuple(x + (y - x) * f for x, y in zip(d["b1"], b))
            if s.tk > 7.: s.ding[s.i]["weg"] = True; s.regie = None
        if s.i is not None and d is not None: s.ding[s.i].update(a=d["a"], b=d["b"])
    def dingen(s): return [(i, d["a"], d["b"], not d["weg"]) for i, d in s.ding.items()]
