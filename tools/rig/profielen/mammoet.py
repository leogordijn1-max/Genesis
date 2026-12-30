"""Skeletdefinitie van de wolharige mammoet (rustvorm, meters, neus naar -x, y < 0 = links). Alleen getallen en keuzes; de bouwers staan in tools/rig.

Bewijs per keuze: [M] gemeten aan mammoeten, [O] naar levende olifanten, [T] technische benadering, [K] eigen keuze.
Verhoudingen getoetst aan Belyaev e.a. 2024 (PMC11684385), in % van de romplengte (borst + lende + heiligbeen):
schouderblad 39,9, opperarm 47,7, onderarm 37,2, dijbeen 56,0, scheenbeen 30,8. Zie verhoudingen() in tools/rig/toets_rig.py.
De gewrichten liggen op de botten, niet op de vacht: de schoftbult bestaat voor een deel uit doornuitsteeksels en weefsel.
"""
V = (-1, 0, 0)          # vooruit
OP = (0, 0, 1)

# naam: (ouder, kop, staart, as die omhoog of vooruit wijst). "_R" wordt gespiegeld naar "_L".
BOTTEN = {
    "wortel": (None, (0, 0, 0), (-.35, 0, 0), OP),
    "bekken": ("wortel", (1.12, 0, 2.38), (.80, 0, 2.47), OP),
    "lende_1": ("bekken", (.80, 0, 2.47), (.52, 0, 2.53), OP), "lende_2": ("lende_1", (.52, 0, 2.53), (.24, 0, 2.58), OP),
    "borst_1": ("lende_2", (.24, 0, 2.58), (-.12, 0, 2.63), OP), "borst_2": ("borst_1", (-.12, 0, 2.63), (-.52, 0, 2.66), OP), "borst_3": ("borst_2", (-.52, 0, 2.66), (-.94, 0, 2.60), OP),
    "nek_1": ("borst_3", (-.94, 0, 2.60), (-1.17, 0, 2.63), OP), "nek_2": ("nek_1", (-1.17, 0, 2.63), (-1.42, 0, 2.70), OP),
    "kop": ("nek_2", (-1.42, 0, 2.70), (-1.95, 0, 2.62), OP), "kaak": ("kop", (-1.60, -.01, 2.36), (-1.98, -.03, 1.90), V),
    "buik": ("lende_2", (.25, 0, 1.75), (.25, 0, 1.15), V),                       # hulpbot: laat de buikmassa zakken en nazwaaien [T]
    # voorpoot: het schouderblad hangt in spieren aan de borstkas, zonder sleutelbeen [O]
    "schouderblad_R": ("borst_3", (-.62, .34, 2.88), (-1.00, .54, 2.06), V), "bovenarm_R": ("schouderblad_R", (-1.00, .54, 2.06), (-.745, .475, 1.20), V),
    "onderarm_R": ("bovenarm_R", (-.745, .475, 1.20), (-.825, .465, .46), V), "middenhand_R": ("onderarm_R", (-.825, .465, .46), (-.90, .48, .15), V),
    "tenen_v_R": ("middenhand_R", (-.90, .48, .15), (-1.18, .48, .05), OP), "kussen_v_R": ("middenhand_R", (-.84, .48, .14), (-.84, .48, .01), V),
    # achterpoot: lang dijbeen, laag spronggewricht [M verhouding, O stand]
    "bovenbeen_R": ("bekken", (1.21, .37, 2.10), (1.085, .37, 1.03), V), "onderbeen_R": ("bovenbeen_R", (1.085, .37, 1.03), (1.27, .365, .40), V),
    "middenvoet_R": ("onderbeen_R", (1.27, .365, .40), (1.18, .365, .14), V), "tenen_a_R": ("middenvoet_R", (1.18, .365, .14), (.93, .365, .05), OP), "kussen_a_R": ("middenvoet_R", (1.25, .365, .14), (1.25, .365, .01), V),
    "oor_1_R": ("kop", (-1.40, .43, 2.62), (-1.415, .50, 2.62), OP), "oor_boven_R": ("oor_1_R", (-1.415, .50, 2.62), (-1.41, .555, 2.80), V), "oor_onder_R": ("oor_1_R", (-1.415, .50, 2.62), (-1.43, .55, 2.43), V),
}
STAART = dict(naam="staart", ouder="bekken", punten=[(1.60, 0, 2.30), (1.76, 0, 2.17), (1.845, 0, 2.02), (1.875, 0, 1.87), (1.885, 0, 1.73), (1.888, 0, 1.61), (1.888, 0, 1.51)])
# slurf: korte botten langs de gemeten hartlijn [O: geen bot, spierhydrostaat]. De eerste 15 stukken volgen het net, de laatste 4 een vloeiende bocht door de grijppunt.
SLURF = dict(naam="slurf", ouder="kop", deling=18, vast=15, einde=[(-2.330, -.126, .280), (-2.245, -.123, .262), (-2.180, -.120, .335), (-2.150, -.118, .445)], aantal=19, begin_z=2.02, sturen=6)
# grijppunt: as door de punt (a) en de richting naar de rugvinger (b), in meters. kern: (b van, b tot, a van, a tot) = waar de huid overgaat van palm naar vinger. Gevonden met een zoektocht op de kleinste rek bij open, dicht en scheef.
GRIJPPUNT = dict(oorsprong=(-2.200, -.12, .290), as_=(.307, 0, .952), rug=(.952, 0, -.307), greep=(-2.183, -0.117, 0.514), greep_straal=.024, poort=(.35, .95), glad=2, begin=(.06, .16), grens_a=(.15, .20), grens_half=(.07, .03), vingers={
    "vinger": dict(grens=(.0, -.055), knopen=[(.075, .095), (.145, .095), (.205, .075), (.275, .020)], gewricht=(.077, .145, .205, .27), aandeel=(.3, .4, .3), capsules=[(.070, .020, .0), (.063, .034, .037), (.089, .017, .013)]),
    "duim": dict(grens=(-.08, -.055), knopen=[(.075, -.10), (.145, -.105), (.205, -.090)], gewricht=(.079, .145, .205), aandeel=(.5, .5), capsules=[(.070, .015, .0), (.030, .018, .002)], voet=(.045, .015))})
OGEN = ("oog.L", "oog.R")

# gewricht: (bovenste bot, onderste bot). Hier komt een hulpbot dat de halve hoek draait, tegen volumeverlies [T]
HALF = {"schouder_h": ("schouderblad", "bovenarm"), "elleboog_h": ("bovenarm", "onderarm"), "pols_h": ("onderarm", "middenhand"), "heup_h": ("bekken", "bovenbeen"), "knie_h": ("bovenbeen", "onderbeen"), "sprong_h": ("onderbeen", "middenvoet")}

# bereik in graden t.o.v. de ruststand: buigen (x), draaien om de lengteas (y), zijwaarts (z). Plus = de onderkant gaat naar voren (naar de neus).
# Levende olifanten gebruiken bij snel lopen 31-77% van hun grootste bereik (Ren e.a. 2008); de getallen zijn een voorzichtige keuze [O/K].
BEREIK = {
    "schouderblad": ((-14, 12), (-6, 6), (-6, 6)), "bovenarm": ((-34, 32), (-10, 10), (-12, 14)), "onderarm": ((-5, 75), (-6, 6), (-3, 3)), "middenhand": ((-80, 6), (-8, 8), (-8, 8)), "tenen_v": ((-25, 25), (0, 0), (0, 0)),
    "bovenbeen": ((-26, 38), (-10, 10), (-10, 14)), "onderbeen": ((-62, 11), (-5, 5), (-3, 3)), "middenvoet": ((-25, 28), (-6, 6), (-6, 6)), "tenen_a": ((-25, 25), (0, 0), (0, 0)),
    "nek": ((-18, 16), (-12, 12), (-22, 22)), "kop": ((-22, 20), (-16, 16), (-20, 20)), "kaak": ((-14, 0), (0, 0), (-4, 4)), "oog": ((-16, 16), (0, 0), (-24, 24)),
}
# poten voor de besturing: keten, zool (hoogte 0), teen- en hielpunt
POTEN = {
    "voor": dict(blad="schouderblad", boven="bovenarm", onder="onderarm", voet="middenhand", tenen="tenen_v", kussen="kussen_v", teen_x=-1.17, hiel_x=-.55, y=.48, buig=-1, pool=(.95, .475, 1.20)),
    "achter": dict(blad=None, boven="bovenbeen", onder="onderbeen", voet="middenvoet", tenen="tenen_a", kussen="kussen_a", teen_x=.93, hiel_x=1.50, y=.365, buig=1, pool=(-.75, .37, 1.03)),
}
# correctievormen: naam: (gewrichtsbot dat de hoek geeft, as, hoek in graden, streek (hulpbot, straal m), volume herstellen). De houding is die ene hoek, links en rechts apart.
CORRECTIES = {
    "elleboog": ("onderarm", 0, 60, ("elleboog_h", .46), True), "pols": ("middenhand", 0, -48, ("pols_h", .38), True), "knie": ("onderbeen", 0, -52, ("knie_h", .50), True), "sprong": ("middenvoet", 0, -24, ("sprong_h", .38), True),
    "schouder_voor": ("bovenarm", 0, 28, ("schouder_h", .72), True), "schouder_achter": ("bovenarm", 0, -28, ("schouder_h", .72), True), "heup_voor": ("bovenbeen", 0, 30, ("heup_h", .78), True), "heup_achter": ("bovenbeen", 0, -22, ("heup_h", .78), True),
}
ZWAARTEPUNT = (-.02, 0, 1.85)            # uit de verdeling 60% voor, 40% achter bij olifanten (Ren e.a. 2010, PMC2872429) [O]
# botlengte in procent van de romplengte bij volwassen wolharige mammoeten (Belyaev e.a. 2024, PMC11684385) [M]
VERHOUDING = {"schouderblad": 39.9, "bovenarm": 47.7, "onderarm": 37.2, "bovenbeen": 56.0, "onderbeen": 30.8}

# ---- slurf als spierorgaan (slurf_kern.py). u = plek langs de slurf, 0 = basis, 1 = punt; waarden ertussen lopen recht.
SLURFSPIER = dict(
    reactie=(.22, .05),          # seconden tot een spier volgt; punt eerst, basis later: verschil 0,2 s bij strekken (Schulz e.a., SICB) [O]
    stijf=(.92, .55), demping=(.90, .975), los=((0, 0.), (.12, .10), (.5, .65), (1, 1.)),          # basis zwaar en krachtig, punt los en snel [K]
    aandeel=((0, .10), (.35, .45), (.75, 1.), (1, .55)),          # wie buigt er mee om een doel te halen [K]
    buig_max=.72,                 # grootste bocht per stuk: 1 = de binnenkant raakt zichzelf [T]
    rek=(-.15, .20))              # rek 10-25% bij strekken (Schulz e.a. 2022, PMC9351381) [O]
# botsing: capsules aan botten. tand = uit het net gemeten; poot = straal van de huid rond het bot; vrij = (bot, begin, eind, straal) in wereldmaten van de ruststand
BOTSING = dict(tand=("slagtand_L", "slagtand_R"), tandstukken=6, poot=("bovenarm", "onderarm", "middenhand"), vrij=[("borst_3", (-1.02, 0, 1.62), (-.45, 0, 1.50), .44), ("kaak", (-1.72, -.02, 1.93), (-1.89, -.02, 1.86), .155)])
