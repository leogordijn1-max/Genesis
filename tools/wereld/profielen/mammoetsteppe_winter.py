"""Fase 6B: dezelfde steppe en camera als fase 6A, met winterse verfijning. Alleen de verschillen staan hier.

Windrichting: WIND wijst waar de lucht naartoe gaat. In beeld is dat van links achter naar rechts voor. De mammoet loopt dus schuin tegen de wind in, en gras, hopen, adem en stuifsneeuw gaan naar rechts.
"""
import copy
from .mammoetsteppe import *

LICHT = copy.deepcopy(LICHT)
# A: zelfde zon, maar licht mag vaker weerkaatsen tussen sneeuw en vacht. Dat is geen extra lamp, alleen minder afkappen.
LICHT["sneeuwlicht"] = {**LICHT["gouden"], "stuiter": dict(max=12, diffuus=6, klem=12., volume=4), "hemel": .235, "belichting": .42}
# B: daarbij een hoge, door de zon beschenen sluier achter de camera, en de zon 12 graden verder opzij zodat hij de slurf raakt.
LICHT["wolkbank"] = {**LICHT["sneeuwlicht"], "hoek": -18., "bank": dict(hoek=-128., hoogte=30., breed=38., sterk=1.15, kleur=(1., .93, .84)), "belichting": .30}

# Drie ketens met een eigen karakter: lage ronde voorbergen, een hoekige hoofdketen en een bleke verre keten.
_B = dict(helt=(.8, .6), wind=WIND, breuk=48., macht=.42, fijn=2)
DAL = dict(laag=1 / 9000., laagdikte=170., laagvoet=-20.)          # nevel die aan de bergvoet blijft hangen
GEBERGTE = (
    dict(afstand=6300., van=-25., tot=205., voet=-70., dalnevel=DAL, waas=1.8, zicht=9000., grens=.40, maat=.8, kaart=dict(_B, net=(900, 160), lengte=27000., diepte=4900., hoogte=330., golf=1500., zaad=5, stappen=40, snij=.030, dicht=2.2, flank=(12., 24.))),
    dict(afstand=11000., van=-25., tot=205., voet=-90., dalnevel=DAL, waas=2.1, zicht=11500., grens=.30, maat=1.5, kaart=dict(_B, net=(1100, 230), lengte=52000., diepte=10500., hoogte=1500., golf=3300., zaad=16, stappen=55, snij=.030, dicht=2.0, flank=(27., 47.))),
    dict(afstand=24000., van=-25., tot=205., voet=-200., dalnevel=DAL, waas=2.1, zicht=11500., grens=.32, maat=2.6, kaart=dict(_B, net=(1000, 160), lengte=96000., diepte=16000., hoogte=3300., golf=6200., zaad=56, stappen=40, snij=.030, dicht=1.8, flank=(24., 44.))))
BERGSTEEN_OUD = BERGSTEEN
BERGSTEEN = dict(steen=((.115, .108, .105), (.200, .186, .172), (.078, .074, .073)), puin=(.225, .215, .205))

# Voorgrond: plekken waar de wind de bevroren grond heeft vrijgelegd (x, y, straal), met gebroken korst eromheen.
TERREIN = {**TERREIN, "kaal": ((-8.35, -3.55, .95), (-5.7, -6.35, .75), (-8.0, -6.6, .55), (-10.2, -6.1, .55), (-5.6, -2.9, .60), (-1.2, -3.3, .9)), "korst": dict(plaat=.17, kantel=.09)}
DETAIL = dict(zaad=606, gruis=26000, brok=150, kruid=420, steen=((.190, .165, .135), (.310, .275, .230), (.110, .096, .082)))

# Weer. Alles gaat met WIND mee, in beeld dus naar rechts. Neusgaten: gemeten aan de slijmvliesvlakken van de slurfpunt.
WEER = {
    "ADEM": dict(zaad=4, neus=((-2.690, -.325, .335), (-2.675, -.275, .335)), richting=(.42, -.22, .55), hoek=(-.45, -.95, -.32), doos=(2.3, 1.5, 1.25), cel=.010, deeltjes=1500000, duur=2.0, puls=((0., .25, .7, 1.1, 1.5, 2.), (.55, 1., .8, .45, .25, .05)), straal=1.5, rem=.20, windsnelheid=.60, stijgt=.16, wervel=.42, lost_op=.80, dicht=15.),
    "STUIFSNEEUW": dict(zaad=9, vak=(-13., -9.5, 34., 32.), cel=(.075, .035), hoog=.13, dicht=5.),
    "KRISTALLEN": dict(zaad=12, lucht=9000, spring=26000, ver=22., hoogte=1.6, maat=.0016, glinster=.25)}

# Zelfde kijklijn met een langere lens: verder weg, dier even groot in beeld, bergen groter en rustiger.
CAMERA = {**CAMERA, "C85": dict(plek=(-19.6, -21.3, 1.75), doel=(-3.35, .35, 1.72), mm=85., f=5.6)}
VOORGROND = {**VOORGROND, "C85": VOORGROND["C"]}; VOORGRAS = {**VOORGRAS, "C85": VOORGRAS["C"]}

# Lage nevel boven de vlakte, en twee dunne wolkenlagen: hoge sluiers en een lagere bank bij de horizon.
NEVEL = {**NEVEL, "laag": 1 / 75., "laagdikte": 7., "helder": 2.9}
WOLKEN = (dict(maat=1.5, rek=4.2, hoek=.62, van=.44, tot=.60, dicht=.75, schaduw=1.3, licht=(.60, .60, .64), donker=(.36, .40, .48), gloed=(1.15, .82, .58)),
          dict(maat=2.6, rek=3.0, hoek=.35, van=.48, tot=.60, dicht=.85, schaduw=2.0, licht=(.62, .58, .58), donker=(.27, .31, .39), gloed=(1.3, .80, .50), laag=.03))
LICHT["wolkbank"].update(wolken=WOLKEN, wolk=(.44, .74, .20))

# Afwerking: zelfde licht, andere ontwikkeling van de foto.
LICHT["contrast"] = {**LICHT["wolkbank"], "look": "AgX - High Contrast", "belichting": .38}
LICHT["winterfoto"] = {**LICHT["wolkbank"], "belichting": .36, "wit": 7200., "curve": ((.22, .195), (.72, .745))}
UITVOER = "//../../renders/fase6b/"

# Met de volle vacht viel het gezicht te donker uit. De wolkenbank staat daarom meer voor het dier dan voor de flank, en de curve laat de schaduwen met rust.
LICHT["gezicht"] = {**LICHT["winterfoto"], "bank": dict(hoek=-158., hoogte=24., breed=42., sterk=3.2, kleur=(1., .93, .84)), "belichting": .30, "curve": ((.22, .215), (.72, .745))}
LICHT["gezicht_zon"] = {**LICHT["gezicht"], "hoek": -30.}
