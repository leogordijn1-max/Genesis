"""Losse huidplooien met vaste toevalswaarden: elke plooi heeft een eigen plaats, lengte, helling en diepte.

Een golfpatroon geeft overal dezelfde ringen. Hier is elke plooi een apart lijntje op het oppervlak met
s = plaats langs het lichaamsdeel en phi = hoek eromheen (0 = voorkant). Plooien dempen uit aan de uiteinden,
en door hun helling lopen buren in elkaar over. Zelfde zaadgetal = zelfde plooien."""
import numpy as np


def plooiveld(s, phi, zaad, van, tot, stap, diepte, breedte, bereik=(.7, 2.6), rond=0.0, schuin=1.6, boog=1.0, golf=1.0):
    """stap(s), diepte(s) en breedte(s) zijn functies: afstand, diepte en breedte per plaats."""
    r = np.random.default_rng(zaad); uit = np.zeros(len(s)); plek = van
    # trage golving, voor alle plooien gelijk, zodat buren elkaar grotendeels volgen
    w = golf * (np.sin(2 * phi + s * .031 + zaad) + .6 * np.sin(3 * phi - s * .052 + 2 * zaad))   # hele getallen: sluit rondom
    while plek < tot:
        st = stap(plek)
        half = r.uniform(*bereik); mid = r.normal(0, rond) if half < 2.2 else r.normal(0, .3)
        d = diepte(plek) * r.uniform(.35, 1.25); b = breedte(plek) * r.uniform(.75, 1.35)
        hel, kr, f = r.normal(0, schuin), r.normal(.5, .6) * boog, r.uniform(0, 6.3)
        m = np.abs(s - plek) < 5 * st + 8
        dp = (phi[m] - mid + np.pi) % (2 * np.pi) - np.pi
        lijn = plek + w[m] + hel * dp + kr * dp ** 2 + .35 * st * .4 * np.sin(4.3 * dp + f)
        # uitdoven naar de uiteinden, en onderweg wisselend diep
        v = np.clip((half - np.abs(dp)) / .55, 0, 1); v = v * v * (3 - 2 * v) * (.75 + .25 * np.sin(2.6 * dp + f))
        x = (s[m] - lijn) / b
        uit[m] += d * v * (-np.exp(-x ** 2) + .33 * np.exp(-((np.abs(x) - 2.0) / 1.0) ** 2))   # groef met zachte wallen
        plek += st * r.uniform(.55, 1.5)
    # samenkomende groeven niet onbegrensd dieper maken
    g = 1.35 * max(diepte(van), diepte(tot), diepte((van + tot) / 2))
    return g * np.tanh(uit / g)
