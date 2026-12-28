"""Maatvoering van de mammoet. Hier staan alleen getallen, geen Blender-code.

Eenheid: beeldpunten van references/mammoet/01-basis.jpg (kaal zijaanzicht).
  px  = horizontaal in het beeld (klein = snuit, groot = staart)
  py  = verticaal in het beeld (457 = grond, 6 = schofttop)
  lat = afstand tot het middenvlak, afgelezen in het vooraanzicht
450 beeldpunten komen overeen met 3,20 m schouderhoogte.
Wereld: X = (px-600)*S, Y = lat*S, Z = (457-py)*S. Neus naar -X, Z omhoog.
"""
S = 3.20 / 451.5
GROND = 457.0
X0 = 600.0


def wereld(px, py, lat=0.0):
    return ((px - X0) * S, lat * S, (GROND - py) * S)


# Gewrichten in neutrale stand (px, py, lat). Schatting uit blad 04 en
# olifantenanatomie, geen gemeten mammoetskelet.
GEWRICHTEN = {
    "atlas": (402, 72, 0), "hals_c7": (468, 88, 0), "schoft_t4": (518, 22, 0),
    "lende": (700, 84, 0), "heiligbeen": (775, 104, 0), "staartwortel": (842, 152, 0),
    "kaak": (374, 118, 38), "oog": (331, 97, 48), "slagtand_kas": (318, 150, 40),
    "schouderblad_top": (512, 42, 42), "schouder": (456, 182, 78),
    "elleboog": (488, 284, 68), "pols": (482, 388, 65), "voorvoet": (480, 440, 68),
    "heup": (778, 168, 52), "knie": (748, 310, 54), "enkel": (780, 402, 50),
    "achtervoet": (770, 440, 52),
}
MIDDEN = {"atlas", "hals_c7", "schoft_t4", "lende", "heiligbeen", "staartwortel"}
BOTTEN = [
    ("atlas", "hals_c7"), ("hals_c7", "schoft_t4"), ("schoft_t4", "lende"),
    ("lende", "heiligbeen"), ("heiligbeen", "staartwortel"), ("kaak", "slagtand_kas"),
    ("schouderblad_top", "schouder"), ("schouder", "elleboog"), ("elleboog", "pols"),
    ("pols", "voorvoet"), ("heup", "knie"), ("knie", "enkel"), ("enkel", "achtervoet"),
]

# Romp en hals: px -> bovenlijn, onderlijn, halve breedte, hoogte van breedste punt
ROMP = [
    (376, 34, 178, 40, 108), (400, 27, 205, 62, 118), (425, 25.5, 248, 78, 132),
    (450, 24, 263, 92, 150), (470, 17, 270, 101, 160), (490, 9.5, 276, 107, 168),
    (515, 5.5, 280, 112, 175), (540, 7, 283, 117, 180), (560, 12.5, 287, 121, 182),
    (590, 25.5, 297, 126, 185), (620, 43, 308, 129, 188), (650, 56, 318, 128, 190),
    (690, 65, 324, 120, 190), (740, 75, 306, 106, 185), (780, 90, 282, 94, 182),
    (810, 109, 262, 78, 182), (832, 133, 244, 56, 186), (846, 163, 224, 32, 192),
    (852, 190, 204, 8, 197),
]
# Voorpoot: py -> voorrand, achterrand (px), buitenkant, binnenkant (lat)
VOORPOOT = [
    (28, 508, 528, 32, 16), (45, 494, 545, 50, 20), (75, 476, 560, 76, 28), (110, 458, 570, 100, 33),
    (150, 446, 574, 117, 36), (190, 444, 570, 124, 38), (240, 448, 560, 117, 35),
    (280, 454, 548, 106, 32), (320, 463, 538, 98, 33), (350, 470, 535, 96, 34),
    (380, 472, 537, 97, 33), (400, 476, 536, 95, 35), (418, 473, 540, 98, 34),
    (434, 466, 546, 102, 34), (446, 461.5, 549, 105, 33), (456, 463, 548, 104.5, 33.5), (464, 467, 544, 101, 37),
]
# Achterpoot in neutrale stand
ACHTERPOOT = [
    (100, 764, 794, 48, 20), (116, 752, 808, 72, 16), (138, 738, 826, 94, 12), (165, 721, 846, 108, 10),
    (200, 706, 848, 117, 8), (240, 696, 841, 119, 8), (280, 698, 825, 111, 12),
    (310, 709, 813, 100, 15), (340, 731, 806, 87, 16), (370, 744, 811, 83, 16),
    (395, 746, 814, 83, 16), (412, 744, 810, 84, 17), (430, 737, 811, 86, 17),
    (446, 733, 813, 87, 16.5), (456, 735, 812, 86, 17.5), (464, 739, 808, 83, 21),
]
# Voetverplaatsing per stand (links, rechts) voor voor- en achterpoot in beeldpunten
STAND = {
    "neutraal": {"voor": (-24, -24), "achter": (0, 0)},
    # links (y<0) staat naar de camera van blad 01
    "referentie": {"voor": (0, -106), "achter": (-62, 62)},
}
# Slurf: px, py, halve diepte, halve breedte. De verbreding rond py 340 volgt Yuka, Kolyma en Kirgiljach
# (Plotnikov e.a. 2015), hier matig aangezet: circa 1,35 keer in plaats van tot 2 keer.
SLURF = [
    (312, 92, 26, 38), (294, 125, 26, 36), (281, 162, 28.5, 35), (270.5, 200, 30, 35),
    (262, 250, 28.5, 30), (257.5, 300, 26, 27), (254, 325, 23.5, 28), (253, 348, 21, 27.5), (254, 372, 18.5, 22.5),
    (259, 396, 16.5, 18), (269, 416, 15, 16), (283, 424, 13.5, 14.5), (293, 414, 12, 13), (295, 401, 10.5, 11.5),
]
# Slagtand: px, py, lat, straal. Kassen dicht bijeen en bijna evenwijdig, daarna naar buiten en
# met een spiraal terug: de punten wijzen naar elkaar toe.
SLAGTAND = [
    (332, 131, 38, 12.6), (315, 160, 40, 13.6), (300, 190, 45, 14.2), (279, 233, 60, 14.4), (243, 276, 86, 14.4),
    (202, 302, 114, 14.1), (157, 314, 140, 13.5), (108, 301, 161, 12.4), (76, 266, 167, 10.9),
    (65, 230, 157, 9.0), (69, 200, 138, 6.9), (82, 178, 116, 4.6), (99, 163, 95, 1.8),
]
# Staart: px, py, halve diepte, halve breedte. Kort: 21 staartwervels tegen 28-33 bij olifanten.
STAART = [(822, 134, 14, 20), (842, 154, 14, 19), (854, 176, 11.5, 15), (862, 199, 8.6, 10.5), (866, 221, 6.4, 7.4), (867, 240, 4.8, 5.4)]
OOG = (331, 98, 49.4, 4.6)     # straal 3,3 cm. v004 had 4,5 cm, afgekeken van de AI-beelden
# Nagels: hoek vanaf voren (graden, plus = buitenkant), halve breedte, hoogte. Vijf voor en vier achter is
# het gewoonste patroon bij levende olifanten; voor de mammoet is geen telling gevonden.
NAGELS = {
    "voor": (505.2, 69, 43.6, 36, [(-76, 6.5, 9.5), (-41, 9.5, 14), (-7, 11, 16), (28, 10.5, 15.5), (63, 8, 12)]),
    "achter": (773, 51.8, 39.8, 35, [(-56, 7.5, 11), (-19, 10, 14.5), (18, 10, 14.5), (54, 7.5, 11)]),
}
