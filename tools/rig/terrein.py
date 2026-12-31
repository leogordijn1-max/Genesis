"""Hoogte van de testwereld, als een som van eenvoudige vormen. Een bron voor de proeven in Python, de grondmeting en de meshes in Unreal. Gewoon Python zonder pakketten; meters."""
import math


def glad(x, a, b): t = min(max((x - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)


class Vlak:
    """Overal even hoog, met eventueel losse dingen erop."""
    dingen = ()
    def grond(s, x, y): return 0.
    def hoogte(s, x, y): h = s.grond(x, y); return max([h] + [d.top(x, y, s) for d in s.dingen if d.dichtbij(x, y)])
    def normaal(s, x, y, e=.02): a = (s.hoogte(x + e, y) - s.hoogte(x - e, y)) / (2 * e); b = (s.hoogte(x, y + e) - s.hoogte(x, y - e)) / (2 * e); n = math.sqrt(a * a + b * b + 1); return -a / n, -b / n, 1 / n


class Helling(Vlak):
    """Eerst vlak, dan omhoog met een vaste hoek, bovenop weer vlak. Looprichting -x."""
    def __init__(s, graden, begin=-3., lang=9.): s.k, s.a, s.l = math.tan(math.radians(graden)), begin, lang
    def grond(s, x, y): u = s.a - x; r = .9; f = lambda q: 0. if q < -r else (q if q > r else (q + r) ** 2 / (4 * r)); return s.k * (f(u) - f(u - s.l))


class Oneffen(Vlak):
    def __init__(s, sterk=.10): s.h = sterk
    def grond(s, x, y): return s.h * (math.sin(x * 1.9 + .6 * math.sin(y * 1.3)) * .5 + math.sin(y * 2.3 + 1.1 + x * .7) * .35 + math.sin(x * 4.1 + y * 3.3) * .15) * glad(-x, .5, 3.)


class Steen:
    """Platte bol, half in de grond."""
    def __init__(s, x, y, rx, ry, h, k=0.): s.x, s.y, s.rx, s.ry, s.h, s.c, s.s = x, y, rx, ry, h, math.cos(k), math.sin(k)
    def dichtbij(s, x, y): return abs(x - s.x) + abs(y - s.y) < 2 * max(s.rx, s.ry)
    def top(s, x, y, w): a, b = x - s.x, y - s.y; u, v = (a * s.c + b * s.s) / s.rx, (b * s.c - a * s.s) / s.ry; q = 1 - (u * u + v * v) ** 1.25; return w.grond(s.x, s.y) + s.h * math.sqrt(q) if q > 0 else -9.


class Stam:
    """Liggende boomstam dwars op de looprichting."""
    def __init__(s, x, y, half, r, k=0.): s.x, s.y, s.l, s.r, s.c, s.s = x, y, half, r, math.cos(k), math.sin(k)
    def dichtbij(s, x, y): return abs(x - s.x) + abs(y - s.y) < s.l + 1
    def top(s, x, y, w): a, b = x - s.x, y - s.y; u, v = a * s.c + b * s.s, b * s.c - a * s.s; return w.grond(s.x, s.y) + s.r * .85 + math.sqrt(s.r ** 2 - u * u) if abs(u) < s.r and abs(v) < s.l else -9.


def met(w, *d): w.dingen = d; return w


# ---- de testwereld van fase 8B: banen langs x, het dier loopt naar -x. Overal dezelfde vormen, zodat een proef in Python en in Unreal op dezelfde grond loopt.
class Wereld(Vlak):
    HELLINGEN = ((18., 5.), (27., 10.), (36., 15.))          # hart van de baan (y) en graden
    SNEEUW, DIEP = (-52., -44.), .13          # strook in y; een voet zakt zo diep weg
    def __init__(s): s.dingen = STENEN + STAMMEN
    def baan(s, y, hart, half=2.6, rand=1.6): return 1 - glad(abs(y - hart), half, half + rand)
    def grond(s, x, y):
        h = 0.
        for hart, gr in s.HELLINGEN:
            b = s.baan(y, hart)
            if b > 0: k = math.tan(math.radians(gr)); h += b * k * (rond(6. - x) - rond(-1. - x) - rond(-7. - x) + rond(-14. - x))
        b = s.baan(y, -18., 3.2)
        if b > 0: h += b * glad(abs(x), 13., 11.) * .10 * (math.sin(x * 1.9 + .6 * math.sin(y * 1.3)) * .5 + math.sin(y * 2.3 + 1.1 + x * .7) * .35 + math.sin(x * 4.1 + y * 3.3) * .15)
        if x < -24.: h += glad(-x, 24., 30.) * (.62 * math.sin(x * .42 + 1.2) * math.cos(y * .23) + .42 * math.sin(y * .37 + x * .12))          # heuvels
        return h


def rond(u, r=.9): return 0. if u < -r else (u if u > r else (u + r) ** 2 / (4 * r))          # knik met een afgeronde overgang
STENEN = tuple(Steen(x, -27. + y, a, b, h, k) for x, y, a, b, h, k in ((9., -.5, .34, .26, .13, .4), (7.2, .55, .30, .38, .17, 1.2), (5.6, -.35, .42, .30, .12, 2.), (4.1, .30, .28, .24, .19, .1), (2.4, -.65, .36, .30, .16, .9), (1.0, .60, .44, .33, .14, 2.4), (-.7, -.20, .30, .27, .20, 1.7), (-2.3, .45, .37, .29, .13, .3), (-3.9, -.55, .33, .40, .18, 1.), (-5.5, .10, .40, .28, .15, 2.2)))
STAMMEN = (Stam(4., -36., 2.4, .15, .06), Stam(-2., -36., 2.4, .17, -.10))
# smalle doorgang (twee rotsen, 3,4 m ertussen) en palen voor een slalom: (x, y, straal, hoogte). Het lijf kan er niet doorheen; de host houdt afstand.
DOORGANG = ((-6., 6.6, 1.0, 2.6), (-6., 12.0, 1.0, 2.2)); SLALOM = tuple((8. - 5.5 * i, -9. + (.6 if i % 2 else -.6), .16, 1.7) for i in range(4))
BLOK = DOORGANG + SLALOM


def vrij(x, y, r=1.25, marge=0.):
    """Duwt een punt van het lijf uit rotsen en palen: (dx, dy)."""
    dx = dy = 0.
    for bx, by, br, _ in BLOK:
        d = math.hypot(x - bx, y - by); m = br + r + marge
        if 1e-6 < d < m: dx += (x - bx) / d * (m - d); dy += (y - by) / d * (m - d)
    return dx, dy
