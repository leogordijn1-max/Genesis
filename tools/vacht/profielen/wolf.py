"""Startprofiel wolf: twee lagen. Een voorbeeld dat laat zien dat de generator niets van de mammoet weet. Maten zijn een eerste schatting, nog niet op bronnen gecontroleerd."""
from profielen.mammoet import p
PUNTEN = [p((0, 0, .95), .25, (1, 0, 0), (4, 9), (1, 1), .5), p((0, -.35, .60), .25, (.7, 0, -.6), (3.5, 6.5), (1, 1), 0.), p((0, 0, .25), .25, (.8, 0, -.2), (3, 5), (1, 1), -1.4), p((-.7, 0, .6), .25, (0, 0, -1), (4, 8), (1, 1), -.3), p((.7, 0, .6), .25, (.3, 0, -1), (4, 7), (1, 1), 0.)]
VRIJ = []; BOLLEN = []; GROND = None; WIRWAR = .10
STOF = dict(ruw=.32, wortel=.55, punt=1.5, verweer=0.)       # wolf: lichte basis en donkere punten, omgekeerd aan de mammoet
def gidsgewicht(V): return V[:, 0] * 0 + 1.
_b = {"Wortels: Bundel 1": .035, "Wortels: Bundel 2": .013, "Wortels: Bundel 3": .005}
LAGEN = {"wol": dict(gidsen=dict(aantal=5000, opstaan=.55, buigen=.6, volgen=.05, wild=.4, ligt=.35, punten=8), punten=9, knoppen={**_b, "Wortels: Dichtheid": 90000., "Klein: Sterkte": .5, "Krul: Straal": .0012, "Krul: Slagen": 40., "Kroes: Sterkte": .08, "Dikte: Diameter": .10, "Kleur: Pigment": .14, "Kleur: Rood": .1}),
         "dek": dict(gidsen=dict(aantal=6000, opstaan=.30, buigen=.6, volgen=.05, wild=.25, ligt=.6, punten=10), punten=10, knoppen={**_b, "Wortels: Dichtheid": 60000., "Klein: Sterkte": .6, "Midden: Sterkte": .5, "Groot: Sterkte": .3, "Kroes: Sterkte": .02, "Lengte: Per haar": .35, "Dikte: Diameter": .16, "Kleur: Pigment": .34, "Kleur: Rood": .15, "Kleur: Per haar": .8})}
