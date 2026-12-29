"""Wolharige mammoet: het eerste volledig uitgewerkte wezenprofiel. Alleen gegevens, geen rekenwerk en geen bpy.

De vier lagen staan apart, omdat je ze bij een volgend dier om verschillende redenen verandert:
    SOORT      geldt voor elke mammoet
    INDIVIDU   geldt voor dit ene dier
    KUNST      smaak: mag anders zonder dat het dier onjuist wordt
    TECHNIEK   hoe de vorm berekend wordt
De omgeving staat in profielen/werelden. Verwijzingen zoals "vacht/profielen.mammoet_v014" zijn modules voor genesis.haal().
Bron per keuze: F = fossiel bewijs, A = analogie met olifanten of andere levende dieren, O = eigen ontwerpkeuze.
"""
NAAM = "Wolharige mammoet"; STATUS = "getest"

SOORT = dict(
    wetenschappelijk="Mammuthus primigenius",
    maat=dict(schofthoogte=3.20, lengte_as="x", kijkt_naar="-x", eenheid="m"),
    kenmerken=(("hoge koepel op de kop en aflopende rug", "F"), ("kleine oren en korte staart", "F"), ("gedraaide slagtanden", "F"), ("wintervacht in lagen met onderwol", "F"), ("rimpels en looppatroon", "A")),
    verhoudingen="mammoet/maten",                    # getallen in beeldpunten van het eigen zijaanzicht
    ledematen=(dict(soort="poot", aantal=4, eind="zool met nagels"), dict(soort="slurf", aantal=1, eind="twee vingers")),
    bedekking=("huid", "vacht"),                     # andere mogelijkheden staan in genesis/schema.py
    harde_delen=("slagtand", "nagel", "oog"),
    huid=dict(plooiregels="dier/lijfvelden:REGELS", stoffen="dier/stoffen"),
    vacht="vacht/profielen.mammoet_v014")

INDIVIDU = dict(
    asymmetrie=1.0,                                  # 0 = perfect gespiegeld; vervorming in mammoet/vorm:Mammoet.scheef
    slagtand_links_korter=.972, oor_links_kleiner=.965, ooglid_rechts_lager=.055,
    littekens="dier/kaarten:LITTEKENS",
    zaad=dict(sneeuw=7))

KUNST = dict(
    vachtkleur="donker roodbruin dek over lichtere wol (O, binnen de spreiding van gevonden haren)",
    houding="gewicht op links voor, kop naar de kijker, slurf in een lichte S (O)",
    licht="wereld/profielen.mammoetsteppe_winter:LICHT")


def _overgang(q, a, b, van, tot): t = min(max((q - a) / (b - a), 0.), 1.); return van + (tot - van) * t * t * (3 - 2 * t)


# Vormbeschrijving voor genesis.vormbouw. Eenheid: beeldpunten van 7,09 mm.
TECHNIEK = dict(
    vorm=dict(map="mammoet", klasse="vorm:Mammoet", args=("neutraal", 1.0)), schaal=3.20 / 451.5, oorsprong=(600., 0., 0.), laag=(215., -142., -8.), hoog=(890., 142., 462.), grond=0.,
    dicht=(lambda q: _overgang(q, 405, 450, .66, 1.2), lambda q: _overgang(abs(q), 74, 100, .84, 1.2), lambda q: .84),      # fijn bij kop en voeten, grover op de flank
    net="retopo/net", huidkaart_pixels=8192)

# Wat een wereld over dit dier moet weten (gebruikt door wereld/scene.py). Meters, zolen op z = 0. Hoort bij de houding van v014-stap.
STAND = dict(
    richting=(-1, 0), zool=dict(aantal=4, hoogte=.045, vanaf_x=-2.0, naar_midden=.33, straal=.62),      # vanaf_x houdt de slurfpunt buiten de voeten
    kern=dict(x=.2, rek=1.5, bodem=(1.4, 3.4), sneeuw=(1.2, 3.6)), vlakte=(1, 0, 5, 70),
    raakt=((-2.84, -.3, .28),),                        # hier hangt de slurf boven de grond
    graas=(.2, 2.4, 1.2), struikvrij=(-.8, 3.6, 1.7), zicht=2.9)

# Sneeuw en vocht op de vacht (gebruikt door vacht/sneeuw.py). Hoogten in meters.
VERWERING = dict(cel=.012, vakken=460, hoek=(-3.2, -2.6, -.3), laag=(.12, .55), contact=(.10, .24), kop=(2.1, 2.9), nat=(.06, .42))


def houding():
    """De stand van v014 als stappen voor genesis.houding.pas_toe."""
    import numpy as np
    from genesis.houding import zacht
    kop = lambda R: np.maximum(zacht(-R[:, 0] + .6 * (np.minimum(R[:, 2], 2.4) - 2.4), .85, 1.42), zacht(-R[:, 0], 1.60, 1.80)); nek = (-1.12, 0, 2.50)
    def voet(a, b, zij): return lambda R: (1 - zacht(R[:, 2], .24, 1.50)) * zacht(R[:, 0], a - .10, a + .08) * (1 - zacht(R[:, 0], b - .08, b + .10)) * zacht(R[:, 1] * zij, .0, .14) * (1 - kop(R))
    return [dict(soort="keten", alleen=("huid",), plek=(-2.40, -.08), gewicht=lambda R: zacht(-R[:, 0], 1.98, 2.08), reeksen=[((1, 0, 0), 1.85, 1.35, -9.), ((1, 0, 0), 1.35, .78, 17.), ((0, 1, 0), 1.85, 1.40, -5.), ((0, 1, 0), 1.25, .78, 13.)]),
            dict(soort="draai", as_=(0, 1, 0), punt=nek, graden=-3.5, gewicht=kop), dict(soort="draai", as_=(1, 0, 0), punt=nek, graden=3., gewicht=kop), dict(soort="draai", as_=(0, 0, 1), punt=nek, graden=13., gewicht=kop),
            dict(soort="schuif", vector=(-.045, -.075, -.018), gewicht=lambda R: np.maximum(zacht(R[:, 2], .16, 1.30), kop(R))),
            dict(soort="schuif", vector=(-.21, 0, 0), gewicht=voet(-1.42, -.30, 1)), dict(soort="schuif", vector=(.17, 0, 0), gewicht=voet(.70, 1.80, -1))]


# Eisen voor genesis.keuring: (laagste, hoogste) in meters
KEUR = dict(hoogte=(3.15, 3.60), breedte=(1.6, 2.1), voeten=4, schoft=(3.15, 3.22), schoft_x=(-.78, -.28))          # ondergrens iets ruimer: de houding laat de romp 18 mm zakken

BESTANDEN = dict(model="models/local/mammoth-v014-stap.blend", gebakken="models/local/mammoet-bak-vol.blend", winter="models/local/mammoet-winter-vol.blend", studio="models/local/studio-v014-houding.blend")
VERSLAGEN = ("docs/fase1", "docs/fase1.5", "docs/fase2.1", "docs/fase2", "docs/fase3a", "docs/fase3b", "docs/fase5", "docs/fase5.1")
