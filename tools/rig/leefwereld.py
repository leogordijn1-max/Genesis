"""Leefwereld van fase 8C: licht golvend grasland van 90 bij 90 m met een heuvel, een sneeuwstrook, rotsen, struiken, boomstammen, stenen, takjes en plekken waar het dier niet bij kan. Zelfde opbouw als terrein.py, zodat proeven, meshes en spel dezelfde vormen gebruiken. Meters; gewoon Python.

Geen definitieve omgeving: een speelplaats om gedrag, route en contact te testen.
"""
import math
from terrein import Vlak, Steen, Stam, glad, rond, met
RAND = 42.          # tot hier komt het dier
VELD = (-62, 62, -62, 62)          # x en y van het getekende veld


class Wereld(Vlak):
    SNEEUW, DIEP, SNEEUW_X = (24., 33.), .12, (-24., 14.)
    HEUVEL = (-24., -20., 15., 2.3)          # hart, straal, hoogte
    HELLINGEN = ()
    def __init__(s): s.dingen = STENEN + STAMMEN
    def grond(s, x, y):
        h = .16 * math.sin(x * .21 + .8) * math.cos(y * .17) + .10 * math.sin(y * .33 + x * .11 + 2.) + .02 * math.sin(x * 1.1 + math.sin(y * .7)) * math.sin(y * 1.3 + .4)
        d = math.hypot(x - s.HEUVEL[0], y - s.HEUVEL[1]) / s.HEUVEL[2]
        if d < 1: h += s.HEUVEL[3] * (1 - glad(d, 0., 1.))
        r = (x ** 6 + y ** 6) ** (1 / 6)          # ruim afgeronde hoeken
        if r > RAND: h += .09 * (r - RAND) ** 1.5          # de rand loopt op, zodat het veld in een kom ligt
        return h - s.NUL
    NUL = 0.


STENEN = tuple(Steen(x, y, a, b, h, k) for x, y, a, b, h, k in ((9., -5.5, .34, .26, .11, .4), (7.4, -6.6, .30, .38, .15, 1.2), (5.8, -5.2, .42, .30, .12, 2.), (6.6, -8.3, .28, .24, .14, .1), (8.8, -8., .36, .30, .13, .9), (-9., 14., .44, .33, .14, 2.4), (-10.6, 15.2, .30, .27, .12, 1.7), (24., 10., .37, .29, .13, .3), (22.4, 11.3, .33, .40, .15, 1.), (-30., 6., .40, .28, .13, 2.2)))
STAMMEN = (Stam(12., -20., 2.4, .15, .3), Stam(-14., 4., 2.2, .16, 1.9))
Wereld.NUL = Wereld().grond(0., 0.)          # de oorsprong ligt op nul
# (x, y, straal, hoogte): lijf en route blijven hier omheen. Rotsen, dan struiken, dan palen (dode boompjes)
ROTSEN = ((-7., -9., 1.3, 2.2), (-3.8, -11.6, 1.1, 1.7), (17., 5., 1.5, 2.6), (17.4, 10.9, 1.2, 2.0), (28., -14., 1.8, 2.8), (31.2, -11.8, 1.0, 1.5), (30.9, -16.4, 1.1, 1.7), (-31., 19., 1.6, 2.4), (6., 20., 1.0, 1.4), (-20., -36., 1.4, 2.1), (25., 28., 1.7, 2.5),
          (-33.6, -4., 1.0, 1.6), (-36.6, -2.6, 1.1, 1.8), (-37., -5.8, 1.0, 1.5), (-34.3, -7.2, 1.1, 1.7))          # de laatste vier staan zo dicht bij elkaar dat er niets breeds tussendoor kan
STRUIKEN = ((-2., 12., .75, 1.3), (4.6, 13.4, .60, 1.0), (20., -4., .85, 1.4), (-18., 9., .70, 1.2), (12.5, 27., .65, 1.1), (-27., 28.5, .80, 1.3), (33., 14., .75, 1.2), (3., -27., .70, 1.2), (-6.5, -29., .85, 1.4))
PALEN = ((-12., -3.5, .16, 2.6), (10., 9., .14, 2.3), (-22., 21., .17, 2.8), (21., -25., .15, 2.4))
HARD = ROTSEN + PALEN          # hier mag geen slagtand in; door struiken mag het
DOORGANG, SLALOM = ROTSEN + STRUIKEN, PALEN; BLOK = DOORGANG + SLALOM
# takjes en vruchten: (x, y, koers van de lengte, wat). Bij de laatste twee kan het dier niet: tussen rotsen en vlak tegen een rots
VOER = ((-6., 1.5, .3, "takje"), (3.5, 5.4, 1.7, "takje"), (12.5, -2., 2.4, "takje"), (-14.5, -14., .64, "takje"), (15.5, 15.8, 2.9, "takje"), (-20., 14.5, 1.1, "takje"), (0.5, -18.5, 2.1, "takje"), (26., 1.5, .5, "takje"), (-8., 21., 2.7, "takje"), (9., 32., 1.4, "takje"), (-30., -28., .2, "takje"), (18., -31., 1.9, "takje"), (-35.3, -4.8, .8, "takje"), (28.95, -16.15, 2.2, "takje"))
# plekken die de moeite waard zijn om te bekijken: (x, y, hoogte, wat)
BEKIJK = ((-7., -9., .9, "rots"), (17., 5., 1.0, "rots"), (28., -14., 1.1, "rots"), (-2., 12., .8, "struik"), (20., -4., .8, "struik"), (-18., 9., .7, "struik"), (12., -20., .35, "stam"), (-14., 4., .35, "stam"), (-27., 28.5, .8, "struik"), (3., -27., .7, "struik"), (6., 20., .7, "rots"), (-12., -3.5, 1.2, "boompje"), (10., 9., 1.1, "boompje"), (-6.5, -29., .8, "struik"))
WATER = ((-1., 29.5),)          # sneeuw als drinken: happen uit de strook


def bewegend(t):
    """Testobject dat af en toe langsrolt: (x, y, z, zichtbaar). Elke 95 s een oversteek van 14 s."""
    n, u = divmod(t + 40., 95.); u /= 14.; k = n * 2.399963; r = 24.
    if u > 1: return 0., 0., -5., False
    a, b = (r * math.cos(k), r * math.sin(k)), (r * math.cos(k + 2.6), r * math.sin(k + 2.6)); return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, .35, True


def geluid(t):
    """Geluidsprikkel: (x, y) in de halve seconde dat hij klinkt, anders None. Onregelmatig, ongeveer elke 70 s."""
    n, u = divmod(t + 20., 71.); a = n * 3.7 + 1; return (26 * math.cos(a), 26 * math.sin(a)) if 30 < u < 30.5 else None


def vrij(x, y, r=1.25, marge=0.):
    """Duwt een punt van het lijf uit rotsen, struiken en palen: (dx, dy)."""
    dx = dy = 0.
    for bx, by, br, _ in BLOK:
        d = math.hypot(x - bx, y - by); m = br + r + marge
        if 1e-6 < d < m: dx += (x - bx) / d * (m - d); dy += (y - by) / d * (m - d)
    return dx, dy
