"""Karakter en behoeften van de mammoet voor gedrag.py. Alles [K]: over het gedrag van mammoeten is niets gemeten. De verhouding tussen eten, lopen en rusten is ingekort, zodat er in een paar minuten genoeg te zien is."""
SNELHEID = dict(kuier=.75, wandel=1.05, doel=1.25, vlot=1.7)          # m/s
REIK = (-2.73, -.10)          # waar een voorwerp op de grond moet liggen, in de ruimte van het dier
SPELING = (.08, .06, .22)          # m vooruit, m opzij en rad: zo precies moet hij staan voordat hij pakt
TANDEN = ((-2.41, .58, .13), (-2.83, .89, .12), (-3.09, 1.03, .12), (-3.34, 1.18, .12), (-3.60, 1.24, .12), (-3.80, 1.24, .12), (-3.70, .85, .10))          # punten van een slagtand in de ruimte van het dier: x, |y|, straal (m), uit de ruststand van het model
HOOGTE = .20          # m: zoveel hoger of lager dan zijn voeten mag iets liggen om het te pakken
ZICHT = 26.          # m
NOOD = dict(honger=1 / 300., dorst=1 / 600., rust=1 / 340., nieuws=1 / 70., energie=1 / 700.)          # hoe snel een behoefte van 0 naar 1 loopt, per seconde
ETEN = dict(kauwen=(9., 15.), vol=.50, denken=(.6, 1.6))          # s kauwen per takje: 9 tot 15 s verwerken per slurfvol bij Aziatische olifanten (Clegg en O'Connor 2016) [O]
