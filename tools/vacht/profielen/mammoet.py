"""Dierprofiel wolharige mammoet (volwassen, wintervacht). Alleen gegevens, geen generatorcode.

Lengtes in cm zijn de langste haren op die plek; door de wisseling per haar en lok is het gemiddelde ongeveer 60%. Uitgangspunt: Vereshchagin & Tikhonov 1999 (volwassen kadavers, warme jaargetijde): muts 15-20, slurf voor 7-10 met 5-6 onderwol,
slurfzijden 12-14, schoft en rug 20-25, keel 30-40, zij en heup tot 100 als rok, poten tot 20 en meer, staart 50-60, onderwol zij 6-16.
De winterverlenging, de verdeling over vier lagen en de overgangen zijn eigen reconstructie. Kijkt naar -X, linkerzijde is y < 0 (rechts wordt gespiegeld).
"""
import numpy as np


def p(plek, straal, richting, lengte, dicht=(1, 1, 1, 1), donker=0., stof=.1): return dict(plek=plek, straal=straal, richting=richting, lengte=lengte, dicht=dicht, donker=donker, stof=stof)


PUNTEN = [
    # kop: muts die naar voren en opzij valt
    p((-1.72, 0, 3.20), .17, (-1, 0, -.05), (7, 16, 30, 44), (1.5, 1.6, 1.7, 1.8), .15), p((-1.62, -.30, 3.08), .17, (-.45, -.8, -.5), (7, 16, 30, 46), (1.5, 1.6, 1.7, 1.8), .1), p((-1.45, 0, 3.08), .15, (.6, 0, -.1), (7, 15, 28, 38), (1.4, 1.5, 1.5, 1.5)), p((-1.42, -.28, 2.96), .15, (.35, -.6, -.7), (6, 14, 24, 34)),
    p((-2.02, 0, 2.92), .15, (-.35, 0, -1), (6, 15, 29, 44), (1.6, 1.8, 2, 2.2), .15), p((-1.88, -.33, 2.86), .13, (-.25, -.15, -1), (6, 13, 23, 34), (1.6, 1.8, 2, 2), .1), p((-2.20, 0, 2.66), .13, (-.1, 0, -1), (5, 11, 19, 27), (1.6, 1.8, 1.8, 1.2), .1), p((-2.10, -.26, 2.62), .11, (-.05, -.1, -1), (5, 11, 18, 24), (1.6, 1.8, 1.8, 1), .05),
    # gezicht
    p((-1.72, -.42, 2.62), .10, (.6, 0, -.8), (5, 10, 18, 26), (1.7, 1.9, 1.9, 1.1)), p((-1.95, -.36, 2.38), .10, (-.05, 0, -1), (4.5, 9, 16, 22), (1.6, 1.8, 1.7, .9)), p((-1.72, -.45, 2.25), .14, (.15, -.05, -1), (6, 15, 32, 54), (1.4, 1.6, 1.8, 2), -.05), p((-2.05, -.34, 2.10), .10, (-.05, 0, -1), (4.5, 9, 15, 20), (1.5, 1.7, 1.6, .7), .05),
    p((-1.62, -.32, 1.95), .13, (.1, 0, -1), (7, 17, 36, 60), (1.3, 1.4, 1.5, 1.8), .2), p((-1.72, 0, 1.72), .14, (0, 0, -1), (7, 17, 36, 56), (1.3, 1.4, 1.5, 1.8), .3),
    # oor: kort op het vlak
    p((-1.44, -.53, 2.62), .11, (.35, -.1, -1), (2.6, 6, 11, 16), (1.8, 2, 2, .8), -.1), p((-1.42, -.54, 2.42), .07, (.2, 0, -1), (2.6, 7, 14, 22), (1.8, 2, 2, 1), -.05),
    # slurf: kort boven, langer en grover aan zij- en onderkant, bijna kaal aan de punt
    p((-2.40, 0, 2.20), .17, (-.05, 0, -1), (4, 7.5, 11.5, 14), (1.3, 1.4, 1.3, .25), .15), p((-2.52, -.05, 1.60), .22, (0, 0, -1), (3.85, 7.8, 12.3, 15.6), (1.35, 1.5, 1.42, 0.15), .2), p((-2.60, -.10, 1.05), .22, (0, 0, -1), (3.3, 6.6, 10.4, 13), (0.9, 1.12, 1.12, 0.075), .25), p((-2.22, -.05, 1.60), .16, (.1, 0, -1), (3.3, 8.4, 16.2, 19.5), (0.9, 1.05, 1.05, 0.375), .3), p((-2.33, -.10, 1.00), .16, (.05, 0, -1), (2.75, 7.8, 15.6, 18.2), (0.675, 0.9, 0.9, 0.3), .35),
    p((-2.52, -.10, .45), .13, (.1, 0, -1), (2.2, 4.8, 7.8, 9.1), (0.525, 0.6, 0.6, 0.03), .3), p((-2.32, -.10, .20), .12, (1, 0, -.1), (1.65, 3.6, 6.5, 7.8), (0.3, 0.375, 0.45, 0), .3), p((-2.12, -.12, .40), .10, (.1, 0, 1), (1, 2, 3, 4), (.06, .08, .15, 0), .2),
    # hals, schoft, rug
    p((-1.12, 0, 2.98), .22, (.75, 0, -.2), (7, 14, 26, 34), donker=0), p((-1.18, -.45, 2.72), .22, (.35, -.4, -.9), (7, 15, 30, 46), donker=.05), p((-1.25, -.62, 2.20), .26, (.12, -.1, -1), (8, 18, 42, 76), donker=.1), p((-.62, 0, 3.20), .30, (1, 0, 0), (7, 13, 23, 28), donker=-.35, stof=.25), p((-.60, -.40, 3.02), .25, (.6, -.6, -.5), (7, 14, 26, 38), donker=-.2, stof=.2),
    p((.30, 0, 2.90), .35, (1, 0, -.05), (6, 12, 21, 25), donker=-.35, stof=.25), p((.35, -.42, 2.72), .28, (.6, -.7, -.5), (6, 14, 26, 38), donker=-.2, stof=.18), p((1.20, 0, 2.62), .30, (1, 0, -.2), (6, 12, 22, 27), donker=-.25, stof=.2), p((1.25, -.40, 2.45), .25, (.6, -.5, -.7), (6, 14, 27, 40), donker=-.1),
    # schouder, flank, heup
    p((-.75, -.82, 2.25), .32, (.18, 0, -1), (8, 18, 42, 74), donker=.05), p((-.75, -.80, 1.60), .26, (.08, 0, -1), (8, 19, 46, 84), donker=.2), p((.25, -.88, 2.20), .35, (.28, 0, -1), (8, 19, 44, 80), donker=.05), p((.25, -.86, 1.60), .28, (.12, 0, -1), (8, 21, 52, 105), (1, 1, 1, 1.2), .2), p((1.30, -.76, 2.05), .30, (.25, 0, -1), (8, 18, 42, 74), donker=.1), p((1.70, -.30, 2.10), .25, (.35, -.1, -1), (4.34, 10.5, 23.6, 39.7), donker=.15), p((1.35, -.72, 1.50), .22, (.1, 0, -1), (8, 18, 44, 80), donker=.25),
    # borst en buik
    p((-1.50, 0, 1.75), .24, (0, 0, -1), (8, 21, 54, 100), donker=.35), p((-1.30, -.35, 1.45), .20, (.05, 0, -1), (8, 21, 54, 100), donker=.35), p((-.70, 0, 1.25), .28, (.05, 0, -1), (8, 20, 50, 90), donker=.35), p((.20, -.55, 1.25), .24, (.05, 0, -1), (8, 21, 56, 118), (1, 1, 1, 1.4), .35), p((.20, 0, 1.15), .28, (.05, 0, -1), (8, 19, 48, 86), donker=.35), p((1.00, -.30, 1.05), .22, (.05, 0, -1), (8, 19, 48, 88), donker=.35),
    # poten
    p((-.80, -.70, 1.12), .17, (0, 0, -1), (7.2, 17.5, 42, 71.3), (1.6, 1.8, 2, 1.44), .35), p((-.80, -.40, 1.05), .16, (0, 0, -1), (6, 15, 33.6, 55.8), (1.6, 1.8, 2, 1.08), .35), p((-.82, -.68, .72), .15, (0, 0, -1), (6, 13.8, 28, 43.4), (1.6, 1.8, 2, 1.08), .45, .2), p((-.82, -.40, .70), .15, (0, 0, -1), (4.8, 12.5, 25.2, 37.2), (1.6, 1.8, 2, 0.72), .45, .2), p((-.85, -.66, .38), .13, (0, 0, -1), (4.64, 12.3, 28.6, 42.2), (2.72, 3.06, 3.4, 1.22), .4, .45), p((-1.02, -.52, .22), .10, (-.3, 0, -1), (2.65, 7.41, 16.7, 22), (2.45, 3.06, 3.06, 0.612), .3, .7), p((-.70, -.52, .20), .10, (.3, 0, -1), (3.18, 8.64, 19.8, 27), (2.45, 3.06, 3.4, 0.918), .3, .7), p((-.88, -.72, .20), .10, (0, -.2, -1), (2.65, 7.41, 16.7, 23.6), (2.45, 3.06, 3.06, 0.612), .3, .7),
    p((1.15, -.66, 1.08), .17, (.05, 0, -1), (7.2, 16.2, 39.2, 65.1), (1.6, 1.8, 2, 1.44), .35), p((1.20, -.30, .95), .16, (0, 0, -1), (6, 15, 33.6, 52.7), (1.6, 1.8, 2, 0.9), .35), p((1.30, -.60, .70), .15, (.05, 0, -1), (6, 13.8, 28, 43.4), (1.6, 1.8, 2, 1.08), .45, .2), p((1.30, -.55, .38), .13, (0, 0, -1), (4.64, 12.3, 28.6, 42.2), (2.72, 3.06, 3.4, 1.22), .4, .45), p((1.12, -.48, .20), .10, (-.3, 0, -1), (2.65, 7.41, 16.7, 22), (2.45, 3.06, 3.06, 0.612), .3, .7), p((1.42, -.48, .20), .10, (.3, 0, -1), (3.18, 8.64, 19.8, 27), (2.45, 3.06, 3.4, 0.918), .3, .7), p((1.28, -.68, .20), .10, (0, -.2, -1), (2.65, 7.41, 16.7, 23.6), (2.45, 3.06, 3.06, 0.612), .3, .7),
    # staart
    p((1.82, 0, 2.15), .10, (.3, 0, -1), (4, 13, 36, 60), (1, 1.2, 1.5, 1.8), .3), p((1.88, 0, 1.80), .09, (.1, 0, -1), (3, 12, 44, 80), (1, 1.4, 2.2, 3), .55), p((1.90, 0, 1.55), .07, (.05, 0, -1), (3, 12, 55, 100), (1, 1.5, 3, 4), .75),
]

VRIJ = [dict(plek=(-1.896, -.371, 2.551), ook=(-1.917, .329, 2.539), binnen=.036, buiten=.17, kort=.22, weg=.9)]
BOLLEN = [((-1.905, -.385, 2.551), .062), ((-1.926, .343, 2.539), .062)]
GROND = .012
WIRWAR = .16      # afwijking van de groeirichting in radialen


def groep(V, N): return np.where((V[:, 0] > -1.56) & (V[:, 0] < -1.30) & (np.abs(V[:, 1]) > .47) & (V[:, 2] > 2.36) & (V[:, 2] < 2.88) & (N[:, 0] > .25), 1, 0)


def gidsgewicht(V): return 1. + 3. * (V[:, 0] < -1.40) + 1.2 * (V[:, 2] < .8) + 6. * (V[:, 0] > 1.76)


STOF = dict(ruw=.34, radiaal=.42, wortel=1.25, punt=.65, verweer=.45, stof=.35)
# dichtheid = haren per m2 bij masker 1 en renderfactor 1. Diameters zijn 2 tot 3 keer die van echte haren (echt: dons .015-.07, overgang .08-.2, dek .28-.48 mm).
LAGEN = {
    "wol": dict(gidsen=dict(aantal=26000, opstaan=.62, buigen=.30, volgen=.10, wild=.45, golf=.12, ligt=.30, punten=8), rand=.0, punten=9, stof=dict(ruw=.45, radiaal=.6, punt=.8), knoppen={"Wortels: Dichtheid": 45000., "Wortels: Bundel 1": .05, "Wortels: Bundel 2": .018, "Wortels: Bundel 3": .006, "Loshaar: Deel": .12, "Lengte: Per haar": .45, "Lengte: Per lok": .25,
        "Klein: Sterkte": .55, "Klein: Krul": .0025, "Klein: Slagen": 28., "Midden: Sterkte": .35, "Midden: Golf": .10, "Midden: Golven": 12., "Groot: Sterkte": .15, "Zwaarte: Invloed": .05, "Krul: Straal": .0022, "Krul: Slagen": 38., "Kroes: Sterkte": .10, "Kroes: Fijnheid": 30., "Dikte: Diameter": .13, "Dikte: Punt": .3, "Kleur: Pigment": .36, "Kleur: Rood": .08, "Kleur: Per gebied": .6}),
    "tussen": dict(gidsen=dict(aantal=30000, opstaan=.42, buigen=.16, volgen=.12, wild=.35, golf=.18, ligt=.50, punten=10), punten=11, stof=dict(ruw=.38, radiaal=.5), knoppen={"Wortels: Dichtheid": 26000., "Wortels: Bundel 1": .055, "Wortels: Bundel 2": .020, "Wortels: Bundel 3": .007, "Loshaar: Deel": .14, "Lengte: Per haar": .40, "Lengte: Per lok": .30,
        "Klein: Sterkte": .75, "Klein: Krul": .0015, "Klein: Slagen": 12., "Midden: Sterkte": .55, "Midden: Golf": .07, "Midden: Golven": 7., "Groot: Sterkte": .30, "Groot: Golf": .05, "Groot: Golven": 4., "Zwaarte: Invloed": .06, "Krul: Straal": .0014, "Krul: Slagen": 16., "Kroes: Sterkte": .10, "Kroes: Fijnheid": 18., "Dikte: Diameter": .20, "Dikte: Punt": .2, "Kleur: Pigment": .58, "Kleur: Rood": .08}),
    "dek": dict(gidsen=dict(aantal=34000, opstaan=.30, buigen=.13, volgen=.16, wild=.30, golf=.22, ligt=.72, punten=14), punten=15, knoppen={"Wortels: Dichtheid": 24000., "Wortels: Bundel 1": .065, "Wortels: Bundel 2": .022, "Wortels: Bundel 3": .008, "Loshaar: Deel": .10, "Lengte: Per haar": .50, "Lengte: Per kleine bundel": .35, "Lengte: Per lok": .50,
        "Klein: Sterkte": .80, "Midden: Sterkte": .80, "Midden: Verloop": .55, "Midden: Golf": .06, "Midden: Golven": 5., "Midden: Krul": .006, "Midden: Slagen": 5., "Groot: Sterkte": .74, "Groot: Verloop": .6, "Groot: Golf": .09, "Groot: Golven": 2.6, "Zwaarte: Invloed": .05, "Krul: Straal": .0010, "Krul: Slagen": 8., "Kroes: Sterkte": .055, "Kroes: Fijnheid": 9., "Dikte: Diameter": .27, "Dikte: Punt": .15, "Kleur: Pigment": .76, "Kleur: Rood": .08}),
    "boven": dict(gidsen=dict(aantal=30000, opstaan=.24, buigen=.12, volgen=.20, wild=.30, golf=.25, ligt=.95, punten=18), punten=20, knoppen={"Wortels: Dichtheid": 7500., "Wortels: Bundel 1": .085, "Wortels: Bundel 2": .028, "Wortels: Bundel 3": .010, "Wortels: Rafel": .8, "Loshaar: Deel": .07, "Lengte: Per haar": .35, "Lengte: Per kleine bundel": .30, "Lengte: Per lok": .55,
        "Klein: Sterkte": .82, "Midden: Sterkte": .86, "Midden: Verloop": .5, "Midden: Golf": .045, "Midden: Golven": 3.5, "Midden: Krul": .009, "Midden: Slagen": 3., "Groot: Sterkte": .86, "Groot: Verloop": .55, "Groot: Wisseling": .35, "Groot: Golf": .10, "Groot: Golven": 1.8, "Groot: Krul": .014, "Groot: Slagen": 1.6, "Zwaarte: Invloed": .04, "Krul: Straal": .0008, "Krul: Slagen": 5., "Kroes: Sterkte": .036, "Kroes: Fijnheid": 7., "Dikte: Diameter": .38, "Dikte: Punt": .12, "Kleur: Pigment": .83, "Kleur: Rood": .08, "Kleur: Lichte haren": .07, "Kleur: Per lok": .45}),
}
