"""Technische proefwereld: geen rivier, geen stenen, geen dier, geen weer. Toont welke namen een wereldprofiel minimaal nodig heeft."""
from .mammoetsteppe import TERREIN as _T, STEEN, SNEEUW, NEVEL, LICHT
from .mammoetsteppe_winter import BERGSTEEN          # GEBERGTE heeft ook de kleur 'puin' nodig

WIND = (0., 1.)
TERREIN = {k: v for k, v in _T.items() if k not in ("rivier", "vrij")} | dict(zaad=77, heuvel=9., heuvelgolf=120., sneeuw=.16)
STAP = dict(pas=.8, eerder=4, rand=.03); ROTSEN = ()
DICHT = dict(gras=2500, struik=40, kei=400, strooisel=200, ver=160)
GEBERGTE = (dict(afstand=7000., van=0., tot=180., voet=-60., waas=1.5, zicht=10000., grens=.35, maat=1., kaart=dict(net=(400, 90), lengte=22000., diepte=5000., hoogte=900., golf=2400., zaad=3, stappen=20, snij=.03, dicht=2., flank=(22., 40.), helt=(.8, .6), wind=WIND, breuk=48., macht=.42, fijn=2)),)
CAMERA = {"A": dict(plek=(0., -9., 1.7), doel=(0., 0., 1.2), mm=35., f=8.)}
