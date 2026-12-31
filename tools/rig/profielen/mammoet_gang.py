"""Biomechanisch profiel van de mammoet voor gang_kern.py: gewicht, gang, spronghoogtes en grenzen. Alleen getallen en waar ze vandaan komen.

[M] bewijs van mammoeten   [O] gemeten aan levende olifanten   [R] reconstructie: olifantmeting omgerekend naar deze mammoet   [K] eigen artistieke of technische keuze
Niet gevonden: gemeten gangen van een wolharige mammoet. Ook voor olifanten vond ik geen metingen van achteruit lopen, opzij stappen, draaien op de plaats, hellingen of sneeuw. Alles daarover is dus [K].
"""
BRONNEN = dict(
    H06="Hutchinson e.a. 2006, J Exp Biol 209:3812, doi 10.1242/jeb.02443: ruim 2400 passen van Afrikaanse en Aziatische olifanten, 0,4-6,8 m/s",
    R08="Ren e.a. 2008, J Exp Biol 211:2735, doi 10.1242/jeb.018820: hoeken van elleboog, pols, knie en enkel",
    G10="Genin e.a. 2010, J Exp Biol 213:694, doi 10.1242/jeb.035436: krachtplaten, 34 Aziatische olifanten, 0,4-5,0 m/s",
    R10="Ren e.a. 2010, PNAS 107:7078, doi 10.1073/pnas.0911396107: kracht per poot, ongeveer 60% op de voorpoten (alleen samenvatting gelezen)",
    W06="Weissengruber e.a. 2006, J Anat 209:781, PMC2048995: voetkussen (alleen samenvatting gelezen)",
    L16="Larramendi 2016, Acta Palaeontol Pol 61:537, doi 10.4202/app.00136.2014: schofthoogte en gewicht van slurfdieren")
HOOGTE = 3.20            # schofthoogte met vacht, m
MASSA = 6200.            # kg [R]: Europese stieren gemiddeld ruim 6000 kg bij 3,15 m (L16)
HEUP = 2.10              # m, heupgewricht tot grond; de maat waarmee H06 alles deelt
VOORDEEL = .58           # deel van het gewicht op de voorpoten [O] R10, G10
# deel van het lichaamsgewicht per stuk [K, orde van grootte uit olifantmodellen]: alleen voor het debugbeeld van het zwaartepunt
MASSADEEL = dict(bekken=.17, lende_2=.20, borst_2=.27, nek_2=.05, kop=.11, bovenarm=.026, onderarm=.012, middenhand=.006, bovenbeen=.040, onderbeen=.012, middenvoet=.006)

# de waarden met [R08] in de buurt zijn met een zoektocht zo gekozen dat elleboog, pols, knie en enkel bij 1,3 en 2,1 m/s zo dicht mogelijk bij REN uitkomen
GANG = dict(h=HEUP,
    Lf=2.05, Ff=.528, Fe=.66,          # staplengte / heuphoogte = 2,05 u^0,34; frequentie x wortel(h/g) = 0,485 u^0,66 bij olifanten; hier 9% hoger en de pas dus 8% korter, omdat deze poten anders overstrekken [R], met u = snelheid / wortel(g h); midden van Afrikaans en Aziatisch [O] H06
    Bf=.52, Bl=.32, Bdiff=.015,        # steunduur = 0,52 - 0,32 log10(u); voor 0,03 langer dan achter [O] H06
    Pf=.16, Pl=.042,                   # voorvoet landt 16% van de pas na de achtervoet aan dezelfde kant, + 4% x u [O] H06
    span=.948,                         # de voet legt tijdens de steun hooguit ongeveer de heuphoogte af [O] G10: helft daarvan
    hoog_v=.096, hoog_a=.065,            # voetlift op vlakke grond [K]; olifanten tillen weinig
    rol_af=.854, rol_top_v=.669, rol_top_a=.500, rol_neer=.300,          # voethoek: 41 graden bij loslaten, 58 in de zwaai, 14 teen omhoog bij neerzetten [O] R08
    zak0=.035, zak1=.088,              # het lijf hangt al lopend iets lager zodat de poten reiken [K]
    sway=.13,                          # zijwaarts naar de dragende poten [K]; G10 vindt weinig zijwaartse arbeid
    voor=.06, smal=.16, wijk=0.,       # iets voorover bij snelheid, smaller spoor bij snelheid [K]
    blad_k=.180, blad_max=.26,          # schouderblad draait mee, hooguit 15 graden [K, bereik uit het rigprofiel]
    rug_rol=.028, rug_koers=.055,      # bekken en borst rollen en draaien een paar graden [K]
    teen=.42,                          # eerst rolt de voet 24 graden over de bal, daarna over de teen [T]
    bekken_x=1.18, borst_x=-.84, mid_v=-.050, mid_a=.080, los_a=.155, los_b=.634, zool=.0055,
    vorm=0., op_v=.35, neer_v=.45, op_a=.35, neer_a=.45, duur=0., af_t=.5, af_p=1.8, zr_a=.34, zr_b=.38, zr_c=.96, vrij_a=0., vrij_v=0., vrij_l=0., Px=0., voorlast=0., wacht=0.)
VERTICAAL = "0,03 m op en neer bij 0,4-1,3 m/s, 0,01 m bij 5 m/s; hoogste punt op 40 en 90% van de pas, bij snel lopen verschoven [O] G10"

# naam: snelheid m/s. Froude = v^2 / (g h)
SNELHEID = dict(zeer_langzaam=.40, ontspannen=.85, normaal=1.30, stevig=2.10, snel=3.40)          # [O] bereik van volwassen dieren van 3,3-4,6 ton: tot 3,7-4,1 m/s (H06, tabel 1); 3,4 is voor 6,2 ton voorzichtig [R]
ACHTERUIT, OPZIJ = .50, .22             # m/s [K]
OPTREK, REM, NOODREM, ZIJTREK = .40, .60, 1.15, .25          # m/s2 [K]
DRAAI_STAP, DRAAI_MAX, DRAAITREK = .30, .26, .22          # rad per steunfase, rad/s, rad/s2 [K]: een poot draait hooguit zoveel terwijl hij staat
HELLING_TRAAG = 1.9                     # snelheid x (1 - k x helling) bergop, minder bergaf [K]
HELLING_MAX = .46                       # rad; steiler loopt hij niet
OPSTAP = .42                            # hoogste ding waar hij overheen stapt, m [K]

# naveren: naam: (ouder, eigen frequentie Hz, demping, grootste uitslag als deel van de lengte). Eerst de buik. Ouder = botnaam.
VEREN = {"buik": ("lende_2", 1.9, .32, .10), "oor_1_L": ("kop", 2.6, .30, .35), "oor_1_R": ("kop", 2.4, .30, .35), "oor_onder_L": ("oor_1_L", 2.1, .24, .55), "oor_onder_R": ("oor_1_R", 2.0, .24, .55), "oor_boven_L": ("oor_1_L", 3.1, .35, .3), "oor_boven_R": ("oor_1_R", 3.0, .35, .3),
    **{f"staart_{i:02d}": ("bekken" if i == 1 else f"staart_{i - 1:02d}", 2.1 - .07 * i, .34, .40, .10 + .07 * i) for i in range(1, 7)}}
# hoeken uit R08, stap bij u = 0,25-0,50: landen, midden, loslaten, kleinste en grootste in de zwaai, in graden (180 = gestrekt)
REN = dict(elleboog=(150, 157, 146, 122, 148), pols=(177, 186, 162, 123, 178), knie=(160, 152, 134, 122, 163), enkel=(128, 117, 130, 126, 141))

# spiergroepen als bolling op de huid: (poot, nummer in gAct): (begin, eind van de spierbuik in de rechterpoot, straal m, bolling m, naam). Plek en namen naar olifantanatomie [O]; de dikte van de bolling is een schatting [K]
SPIEREN = {("voor", 0): ((-.62, .62, 1.78), (-.68, .60, 1.32), .15, .035, "triceps: houdt de elleboog gestrekt"), ("voor", 1): ((-.30, .72, 2.30), (-.42, .74, 1.85), .19, .026, "brede rugspier en getande spier: trekken het lijf over de poot"),
    ("voor", 2): ((-1.02, .62, 1.50), (-.98, .56, 1.12), .11, .026, "biceps en onderarmbuigers: tillen de voorvoet"), ("voor", 3): ((-.95, .66, 2.25), (-1.06, .66, 1.80), .16, .030, "deltaspier en schouderkam: brengen de poot naar voren"),
    ("achter", 0): ((.92, .60, 1.72), (.90, .56, 1.24), .15, .033, "quadriceps: houdt de knie gestrekt"), ("achter", 1): ((1.42, .52, 2.12), (1.42, .54, 1.52), .18, .035, "bil en hamstrings: duwen af"),
    ("achter", 2): ((1.30, .50, 1.05), (1.33, .46, .68), .11, .023, "kuit en knieholte: buigen de knie"), ("achter", 3): ((.86, .66, 2.12), (.86, .66, 1.72), .16, .026, "heupbuigers: brengen het dijbeen naar voren")}
