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
    (380, 472, 537, 97, 33), (400, 476, 536, 95, 35), (418, 472, 541, 98, 34),
    (434, 463, 550, 105, 31), (446, 458, 554, 109, 29), (456, 460, 553, 108, 30), (464, 464, 549, 104, 34),
]
# Achterpoot in neutrale stand
ACHTERPOOT = [
    (100, 764, 794, 48, 20), (116, 752, 808, 72, 16), (138, 738, 826, 94, 12), (165, 721, 846, 108, 10),
    (200, 706, 848, 117, 8), (240, 696, 841, 119, 8), (280, 698, 825, 111, 12),
    (310, 709, 813, 100, 15), (340, 731, 806, 87, 16), (370, 744, 811, 83, 16),
    (395, 746, 814, 83, 16), (412, 743, 811, 85, 16), (430, 733, 812, 92, 13),
    (446, 726, 815, 95, 10), (456, 728, 814, 94, 11), (464, 732, 810, 90, 15),
]
# Voetverplaatsing per stand (links, rechts) voor voor- en achterpoot in beeldpunten
STAND = {
    "neutraal": {"voor": (-24, -24), "achter": (0, 0)},
    # links (y<0) staat naar de camera van blad 01
    "referentie": {"voor": (0, -106), "achter": (-62, 62)},
}
# Slurf: px, py, halve diepte, halve breedte
SLURF = [
    (312, 92, 26, 38), (294, 125, 26, 36), (281, 162, 28.5, 35), (270.5, 200, 30, 35),
    (262, 250, 28.5, 30), (257.5, 300, 26.5, 26), (253, 350, 22, 21.5), (255, 386, 17.5, 18),
    (263, 411, 15.5, 16), (277, 427, 14, 14.5), (291, 421, 11.5, 12.5), (296, 406, 9, 10.5), (292, 394, 6.5, 8.5),
]
# Slagtand: px, py, lat, straal. Lengte circa 3,2 m over de kromming.
SLAGTAND = [
    (330, 135, 33, 13), (314, 162, 37, 14.2), (300, 190, 43, 14.8), (281, 232, 57, 14.8), (243, 277, 82, 14.8),
    (202, 302.5, 108, 14.4), (158, 314, 132, 13.8), (106, 298, 160, 12.6), (74, 259, 177, 10.8),
    (67, 225, 182, 8.6), (73, 195, 178, 6.6), (85, 176, 168, 4.3), (102, 161, 154, 1.0),
]
STAART = [(832, 142, 13.5), (850, 166, 13), (862, 200, 9.5), (869, 240, 7), (871, 275, 5.6), (870, 304, 4)]
OOG = (331, 97.5, 48.0, 6.4)
