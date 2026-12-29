"""Mammoet v014: alleen de verschillen met v013 (mammoet.py). Zo blijft v013 opnieuw te bouwen en is elke wijziging na te lezen.

Extra gegevens per kampunt: op = meer rechtop bij de wortel (volume), warrig = losser, kroezer en minder netjes gebundeld.
Slurf: Vereshchagin & Tikhonov 1999 (voorkant 7-10 cm, onderwol 5-6 cm, zijkant en onderkant 12-14 cm, punt vrijwel kaal).
De bolle kap en de slurfvacht in banden zijn vergeleken met het model in het Royal BC Museum. Dat is een kunstenaarsinterpretatie, geen bewijs.
"""
import copy
import numpy as np
from . import mammoet as basis
from .mammoet import p, VRIJ, GROND, STOF, WIRWAR, gidsgewicht      # noqa: F401 (de generator leest deze namen)
import gidsen as G

PUNTEN = copy.deepcopy(basis.PUNTEN); LAGEN = copy.deepcopy(basis.LAGEN); VRIJ = copy.deepcopy(VRIJ); IVOORSLIJTAGE = .75; WEERGAVE = True


def wijzig(plek, **k):
    """Past het bestaande kampunt op precies deze plek aan."""
    q = [x for x in PUNTEN if np.allclose(x["plek"], plek)]
    if len(q) != 1: raise ValueError(f"kampunt {plek} niet gevonden")
    q[0].update(k)


# --- 1. voorhoofd en kruin: een kap als van een bizon. Alles stroomt naar voren, dus geen scheiding meer op de kruin
wijzig((-1.72, 0, 3.20), richting=(-1, .25, .1), lengte=(10, 19, 30, 40), dicht=(3.4, 3.2, 2.6, 2.0), op=.22, warrig=1.3)
wijzig((-1.62, -.30, 3.08), richting=(-.75, -.6, -.3), lengte=(10, 19, 31, 42), dicht=(3.2, 3, 2.5, 2.0), op=.18, warrig=1.2)
wijzig((-1.45, 0, 3.08), richting=(-.9, -.35, .2), lengte=(10, 18, 28, 36), dicht=(3.4, 3.2, 2.5, 1.8), op=.25, warrig=1.2)
wijzig((-1.42, -.28, 2.96), richting=(-.2, -.8, -.4), lengte=(9, 17, 27, 38), dicht=(2.6, 2.4, 2, 1.6), op=.12, warrig=.9)
wijzig((-2.02, 0, 2.92), richting=(-.4, .12, -1), lengte=(9, 20, 38, 62), dicht=(3, 3, 2.8, 2.8), op=.08, warrig=1.2)
wijzig((-1.88, -.33, 2.86), richting=(.15, -.35, -1), lengte=(7.5, 14, 22, 30), dicht=(2.6, 2.5, 2.2, 1.6), warrig=.9)
wijzig((-2.20, 0, 2.66), lengte=(7.5, 14, 26, 44), dicht=(3.2, 3.2, 3, 2.2), warrig=1.0)
wijzig((-2.10, -.26, 2.62), richting=(-.2, .25, -1), lengte=(6, 12, 19, 25), dicht=(2.4, 2.4, 2, 1), warrig=.7)
PUNTEN += [p((-1.98, -.20, 2.88), .11, (-.45, .05, -1), (8, 18, 33, 52), (3, 3, 2.7, 2.6), .12) | dict(op=.06, warrig=1.3), p((-1.28, 0, 2.98), .12, (-.3, .5, .1), (9, 17, 28, 34), (2.6, 2.4, 2, 1.4), .05) | dict(op=.25, warrig=.9)]

# --- 2. slurf: dichte onderwol, kort grof haar voor, franje opzij en onder
wijzig((-2.40, 0, 2.20), lengte=(5.5, 9, 13, 17), dicht=(3.0, 2.8, 2.6, .5), warrig=.6)
wijzig((-2.52, -.05, 1.60), lengte=(5, 8.5, 10.5, 12), dicht=(3.0, 2.9, 2.8, .3), warrig=.5)
wijzig((-2.60, -.10, 1.05), lengte=(4.5, 7.5, 9.5, 11), dicht=(2.6, 2.5, 2.5, .25), warrig=.5)
wijzig((-2.22, -.05, 1.60), lengte=(6, 13, 26, 34), dicht=(2.6, 2.7, 3, 2.6), warrig=.5)
wijzig((-2.33, -.10, 1.00), lengte=(5.5, 12, 25, 32), dicht=(2.4, 2.5, 3, 2.6), warrig=.5)
wijzig((-2.52, -.10, .45), lengte=(3, 6, 9, 11), dicht=(1.5, 1.5, 1.5, .1))
wijzig((-2.32, -.10, .20), lengte=(2, 4.5, 7.5, 9), dicht=(.7, .8, .9, .05))
PUNTEN += [p((-2.38, -.24, 1.70), .13, (.1, -.25, -1), (5.5, 11, 18, 23), (2.8, 2.7, 2.7, 1.5), .2) | dict(warrig=.5), p((-2.46, -.22, 1.10), .12, (.1, -.2, -1), (5, 10, 17, 22), (2.5, 2.5, 2.7, 1.5), .25) | dict(warrig=.5)]

# --- 3. lichaam: volume door langere onderwol op schouder en borst, warriger flank, minder gelijke rok
for q in ((-1.18, -.45, 2.72), (-1.25, -.62, 2.20), (-.75, -.82, 2.25), (-.60, -.40, 3.02)): x = next(y for y in PUNTEN if np.allclose(y["plek"], q)); wijzig(q, lengte=(x["lengte"][0] * 1.5, x["lengte"][1] * 1.3, x["lengte"][2], x["lengte"][3]), op=.12, warrig=.7)
wijzig((-1.12, 0, 2.98), lengte=(10, 18, 30, 38), dicht=(1.6, 1.5, 1.4, 1.2), op=.15, warrig=.7)
wijzig((-.62, 0, 3.20), lengte=(10, 17, 27, 32), op=.12, warrig=.6)
wijzig((-1.50, 0, 1.75), lengte=(13, 28, 58, 104), op=.12, warrig=.7); wijzig((-1.30, -.35, 1.45), lengte=(12, 27, 57, 104), op=.10, warrig=.7)
for q in ((-.75, -.80, 1.60), (.25, -.88, 2.20), (.25, -.86, 1.60), (1.30, -.76, 2.05), (1.35, -.72, 1.50)): wijzig(q, warrig=.6)
for q in ((.30, 0, 2.90), (.35, -.42, 2.72), (1.20, 0, 2.62), (1.25, -.40, 2.45)): wijzig(q, warrig=.3)
# voeten: het onderbeen hangt over de voet, de voet zelf is korter en ligt plat; kleur en stof lopen geleidelijk door
for q in ((-.85, -.66, .38), (1.30, -.55, .38)): wijzig(q, lengte=(5, 13, 27, 38), dicht=(2.7, 3, 3.1, 1.2), donker=.42, stof=.32, warrig=.4)
for q in ((-1.02, -.52, .22), (-.88, -.72, .20), (1.12, -.48, .20), (1.28, -.68, .20)): wijzig(q, lengte=(3.2, 8, 13.5, 16.5), dicht=(3.6, 4, 3.8, .8), richting=tuple(np.multiply(next(y for y in PUNTEN if np.allclose(y["plek"], q))["richting"], (.4, .4, 1))), donker=.38, stof=.48)
for q in ((-.70, -.52, .20), (1.42, -.48, .20)): wijzig(q, lengte=(3.5, 8.5, 15, 19), dicht=(3.4, 3.8, 3.8, 1), richting=(.12, 0, -1), donker=.38, stof=.48)
# staart: donkerder en langer, met kortere en lichtere haren op de achterhand eromheen
wijzig((1.70, -.30, 2.10), lengte=(4, 8.5, 14, 19), donker=-.25)
wijzig((1.82, 0, 2.15), lengte=(3.5, 11, 27, 42), dicht=(1.2, 1.5, 2, 2.4), donker=.45, op=.15); wijzig((1.88, 0, 1.80), straal=.12, richting=(.55, 0, -1), lengte=(6, 20, 52, 90), dicht=(3, 5, 8, 8), donker=.9, op=.35, warrig=1.5); wijzig((1.90, 0, 1.55), straal=.12, richting=(.4, 0, -1), lengte=(8, 24, 66, 112), dicht=(3, 6, 8, 8), donker=1.05, op=.40, warrig=1.8)

# grotere, ongelijke lokken die elkaar kruisen; zwerf laat ze tijdens het hangen zijwaarts drijven
LAGEN["boven"]["gidsen"].update(zwerf=.50, buigen=.14, wild=.34); LAGEN["dek"]["gidsen"].update(zwerf=.38, buigen=.14, wild=.32); LAGEN["tussen"]["gidsen"].update(zwerf=.30)
LAGEN["boven"]["knoppen"].update({"Wortels: Bundel 1": .125, "Wortels: Bundel 2": .040, "Wortels: Rafel": 1.1, "Groot: Sterkte": .92, "Groot: Verloop": .45, "Midden: Sterkte": .9, "Groot: Golf": .13, "Groot: Krul": .024, "Groot: Wisseling": .28, "Midden: Golf": .065, "Loshaar: Deel": .09, "Lengte: Per lok": .62})
LAGEN["dek"]["knoppen"].update({"Wortels: Bundel 1": .085, "Wortels: Bundel 2": .027, "Wortels: Rafel": .9, "Groot: Golf": .13, "Groot: Krul": .010, "Groot: Slagen": 2.2, "Groot: Sterkte": .86, "Groot: Verloop": .5, "Midden: Sterkte": .86, "Groot: Wisseling": .3, "Loshaar: Deel": .10})
VRIJ[0].update(binnen=.040, buiten=.20, kort=.20); BOLLEN = [(c, .078) for c, _ in basis.BOLLEN]


def groep(V, N):
    """Oorrand en staart krijgen eigen gidsen. Anders mengt de staartpluim met de haren van de achterhand."""
    return np.where((V[:, 0] > 1.79) & (np.abs(V[:, 1]) < .062) & (V[:, 2] < 2.12), 2, basis.groep(V, N))


def dichtfactor(V, F, N):
    """Slurf: haar op de ruggen van de plooien, minder in de groeven. Zo blijven de huidplooien leesbaar in een dichtere vacht."""
    h = np.zeros(len(V)); t = np.zeros(len(V))
    for i in range(4): j, k = F[:, i], F[:, (i + 1) % 4]; e = V[k] - V[j]; np.add.at(h, j, (e * N[j]).sum(1)); np.add.at(h, k, -(e * N[k]).sum(1)); np.add.at(t, j, 1); np.add.at(t, k, 1)
    h /= np.maximum(t, 1)
    for _ in range(4):
        s = np.zeros(len(V))
        for i in range(4): np.add.at(s, F[:, i], h[F[:, (i + 1) % 4]] + h[F[:, (i + 3) % 4]])
        h = .3 * h + .7 * s / np.maximum(2 * np.bincount(F.ravel(), minlength=len(V)), 1)
    slurf = G.zacht(-V[:, 0], 2.10, 2.25) * (1 - G.zacht(V[:, 2], 2.25, 2.6)); m = slurf > .5; q = h / (np.percentile(np.abs(h[m]), 80) + 1e-9); return 1 - slurf * .45 * G.zacht(q, .3, 1.3)


def lengtefactor(V, N):
    """Ongelijke onderrand langs buik en flank: vlekken van 25 tot 60 cm die tot een derde korter of een kwart langer zijn."""
    laag = (1 - G.zacht(V[:, 2], 1.5, 2.1)) * G.zacht(V[:, 2], .85, 1.05) * G.zacht(V[:, 0], -1.7, -1.4); r = np.clip(.7 * G.ruis(V, .55, 91)[:, 0] + .5 * G.ruis(V, .22, 92)[:, 0], -1, 1); f = 1 + laag * np.where(r < 0, .36, .24) * r
    return np.stack([np.ones(len(V)), 1 + .3 * (f - 1), f, f], 1)
