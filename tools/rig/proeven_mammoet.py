"""Zestien vervormingsproeven als stuurwaarden. Elke proef is een rij sleutels: (seconde, {stuurbot.kanaal: waarde}). Kanalen: lx ly lz (m, lokaal), rx ry rz (graden, lokaal), of een eigenschap.

Lokale assen van stuurbotten die naar -x wijzen (voeten, romp, kop): y = vooruit, z = omhoog, x = naar rechts (+y in de wereld).
rx plus tilt de voorkant omhoog. slurf.krul min = naar binnen (naar de mond), plus = naar voren en omhoog. Geen definitieve animatie: rustige bewegingen om de vervorming te kunnen beoordelen.
"""
S = 1.6          # seconden heen, daarna even stil


def heen_en_weer(*standen, s=S, stil=.5):
    t, r = 0., [(0., {})]
    for w in standen: t += s; r.append((t, w)); t += stil; r.append((t, w))
    return r + [(t + s, {})]


def til_voor(k, h=1.):          # het lijf leunt eerst van de poot af, daarna pas gaat hij omhoog
    z = 1 if k == "L" else -1; v = f"st_voet_voor_{k}"
    return {"st_zwaartepunt.lx": .10 * z, "st_zwaartepunt.ly": -.07, "st_borst.lz": .015, f"{v}.lz": .34 * h, f"{v}.ly": .16 * h, f"{v}.rx": -14 * h, f"st_hand_voor_{k}.rx": -25 * h, f"{v}.ontlast": 1., "st_kop.rx": 2.}


def til_achter(k, h=1.):
    z = 1 if k == "L" else -1; v = f"st_voet_achter_{k}"
    return {"st_zwaartepunt.lx": .09 * z, "st_zwaartepunt.ly": .07, "st_bekken.ry": -2.5 * z, f"{v}.lz": .30 * h, f"{v}.ly": .10 * h, f"{v}.rx": -24 * h, f"st_hand_achter_{k}.rx": -8 * h, f"{v}.ontlast": 1.}


STAP = {"st_zwaartepunt.lz": -.022, "st_zwaartepunt.ly": .06, "st_voet_voor_L.ly": -.30, "st_voet_voor_R.ly": .36, "st_voet_achter_L.ly": .26, "st_voet_achter_R.ly": -.38, "st_voet_voor_L.rol": 6., "st_voet_achter_R.rol": 9., "st_nek.rz": 4., "st_kop.rz": 5., "st_kop.rx": -2., "st_slurf.krul_punt": 14.}
KRUL_MOND = {"st_slurf.krul": -235., "st_slurf.krul_punt": 60., "st_kaak.rx": -10., "st_kop.rx": 4.}
PROEVEN = {
    "01_neutraal": [(0., {}), (1., {"st_borst.lz": .006, "st_slurf.krul": 3.}), (2., {}), (3., {"st_borst.lz": .006, "st_slurf.krul": 3.}), (4., {})],
    "02_gewicht_zij": heen_en_weer({"st_zwaartepunt.lx": -.11, "st_zwaartepunt.ry": -1.5}, {"st_zwaartepunt.lx": .11, "st_zwaartepunt.ry": 1.5}),
    "03_gewicht_voor_achter": heen_en_weer({"st_zwaartepunt.ly": .13, "st_zwaartepunt.rx": -1.2, "st_zwaartepunt.lz": -.012}, {"st_zwaartepunt.ly": -.13, "st_zwaartepunt.rx": 1.2, "st_zwaartepunt.lz": -.012}),
    "04_voorpoot_op": [(0., {}), (1.2, {**{k: v for k, v in til_voor("L", 0).items() if "voet" not in k and "hand" not in k}}), (2.6, til_voor("L")), (3.4, til_voor("L")), (4.6, {**{k: v for k, v in til_voor("L", 0).items() if "voet" not in k and "hand" not in k}}), (5.6, {})],
    "05_achterpoot_op": [(0., {}), (1.2, {k: v for k, v in til_achter("L", 0).items() if "voet" not in k and "hand" not in k}), (2.6, til_achter("L")), (3.4, til_achter("L")), (4.6, {k: v for k, v in til_achter("L", 0).items() if "voet" not in k and "hand" not in k}), (5.6, {})],
    "06_stapstand": heen_en_weer(STAP),
    "07_hoofd_op_neer": heen_en_weer({"st_nek.rx": 9., "st_kop.rx": 12.}, {"st_nek.rx": -11., "st_kop.rx": -14.}),
    "08_hoofd_zij": heen_en_weer({"st_nek.rz": 17., "st_kop.rz": 14., "st_borst.rz": 2.}, {"st_nek.rz": -17., "st_kop.rz": -14., "st_borst.rz": -2.}),
    "09_slurf_ontspannen": heen_en_weer({"st_slurf.krul": -14., "st_slurf.krul_punt": 25., "st_slurf.zwaai": 12.}, {"st_slurf.krul": 10., "st_slurf.krul_punt": 45., "st_slurf.zwaai": -12.}),
    "10_slurf_mond": heen_en_weer(KRUL_MOND, s=2.2),
    "11_slurf_zij": heen_en_weer({"st_slurf.zwaai": 75., "st_slurf.krul": -20.}, {"st_slurf.zwaai": -75., "st_slurf.krul": -20.}, s=2.),
    "12_slurfpunt": heen_en_weer({"st_slurf.krul_punt": 110., "st_slurf.krul": 20., "st_vinger.rx": 26., "st_vinger_2.rx": 18., "st_duim.rx": -24.}, {"st_slurf.krul_punt": 110., "st_slurf.krul": 20., "st_vinger.rx": -26., "st_vinger_2.rx": -30., "st_duim.rx": 26.}),
    "13_knipperen": [(0., {}), (.4, {}), (.6, {"st_blik.knipper": 1.}), (.72, {"st_blik.knipper": 1.}), (1.05, {}), (1.6, {"st_blik.rz": 11., "st_blik.rx": 5.}), (2.2, {"st_blik.rz": 11., "st_blik.rx": 5.}), (2.4, {"st_blik.rz": 11., "st_blik.rx": 5., "st_blik.knipper": 1.}), (2.8, {"st_blik.rz": -11., "st_blik.rx": -6.}), (3.4, {})],
    "14_oren": heen_en_weer({"st_oor_L.rz": -32., "st_oor_R.rz": 32.}, {"st_oor_L.rz": 14., "st_oor_R.rz": -14.}, s=1.),
    "15_staart": heen_en_weer({"st_staart.zwaai": 60., "st_staart.krul": -45.}, {"st_staart.zwaai": -60., "st_staart.krul": -45.}, s=.9, stil=.1),
    "16_samen": heen_en_weer({**STAP, "st_nek.rz": 12., "st_kop.rz": 12., "st_kop.rx": 5., "st_nek.rx": 4., "st_slurf.krul": 45., "st_slurf.krul_punt": 40., "st_slurf.zwaai": 28., "st_oor_L.rz": -20., "st_oor_R.rz": 20., "st_blik.rz": 8., "st_staart.zwaai": 25., "st_staart.krul": -25., "st_vinger.rx": 14., "st_duim.rx": -10.}, s=2.2, stil=1.),
}
STREKEN = {"schouder_h": .55, "elleboog_h": .42, "pols_h": .36, "heup_h": .60, "knie_h": .42, "sprong_h": .34}          # straal rond het gewricht (m)
HOEKEN = {"zij": ((-.4, -9.5, 1.7), (-.6, 0, 1.45), 45), "zijR": ((-.4, 9.5, 1.7), (-.6, 0, 1.45), 45), "schuin": ((-7, -6.5, 2.2), (-.9, 0, 1.4), 45), "voor": ((-9.5, -.8, 1.8), (-1, 0, 1.5), 45), "achter": ((6, -5, 1.8), (.4, 0, 1.5), 45), "kop": ((-5.5, -3.2, 2.4), (-2, -.1, 1.7), 45), "oog": ((-2.75, -1.45, 2.65), (-1.9, -.37, 2.55), 100),
          "punt": ((-4.2, -1.6, .9), (-2.35, -.12, .5), 60), "voet": ((-3.4, -3.4, .8), (-1., -.48, .55), 50), "voeta": ((3.6, -3.0, .8), (1.15, -.36, .55), 50), "schouder": ((-3.6, -4.2, 2.2), (-.85, -.4, 1.75), 50), "mond": ((-4.2, -2.6, 1.5), (-1.9, -.1, 1.75), 60)}
