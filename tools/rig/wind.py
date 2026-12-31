"""Wind als functie van de tijd: een rustige basis met vlagen die over elkaar heen schuiven, en een langzaam draaiende richting. Zelfde tijd en zaad geven dezelfde wind.

wind(t, sterkte, zaad) -> (vx, vy, vz) in m/s, wereld in meters. sterkte is de gemiddelde snelheid in m/s of een naam uit STERKTE.
De vlagen zijn een eigen ontwerp (som van sinussen met perioden die niet op elkaar passen), geen gemeten wind.
"""
import math
STERKTE = dict(stil=0., licht=1.5, matig=4., stevig=8.)


def wind(t, sterkte="licht", zaad=0, richting=2.4):
    v = STERKTE.get(sterkte, sterkte) if isinstance(sterkte, str) else float(sterkte)
    if v <= 0: return 0., 0., 0.
    f = zaad * 1.7; vlaag = .5 + .28 * math.sin(t * .37 + f) + .22 * math.sin(t * .83 + 2 * f + 1.1); m = v * (.55 + .8 * vlaag * vlaag * 1.3 + .10 * math.sin(t * 2.9 + f) + .06 * math.sin(t * 6.7 + 1.3 * f)); a = richting + .35 * math.sin(t * .071 + f) + .12 * math.sin(t * .53 + f)
    return m * math.cos(a), m * math.sin(a), m * .06 * math.sin(t * 1.3 + f)


if __name__ == "__main__":
    for n in STERKTE: L = [math.hypot(*wind(i * .1, n)[:2]) for i in range(6000)]; print(f"{n:7s} gemiddeld {sum(L) / len(L):.2f}  laagst {min(L):.2f}  hoogst {max(L):.2f} m/s")
