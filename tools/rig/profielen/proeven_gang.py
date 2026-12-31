"""De twintig looptoestanden van fase 8B. Snelheid in m/s, draaien in rad/s (+ = links), start = (x, y, koers) in de testwereld van terrein.Wereld."""
S = dict(zeer=.40, ontspannen=.85, normaal=1.30, stevig=2.10, snel=3.40)
P = {
    "01_stilstand": dict(tekst="rustige stilstand", duur=8., start=(0, 0, 0), sleutels=[(0, {})]),
    "02_gewicht": dict(tekst="gewicht verplaatsen", duur=9., start=(0, 0, 0), sleutels=[(0, {}), (1.5, dict(zij=.06)), (2.3, dict(zij=0.)), (5., dict(zij=-.06)), (5.8, dict(zij=0.))]),
    "03_beginnen": dict(tekst="beginnen met lopen", duur=8., start=(6, 0, 0), sleutels=[(0, {}), (1., dict(v=S["normaal"]))]),
    "04_zeer_langzaam": dict(tekst="zeer langzaam 0,4 m/s", duur=12., start=(3, 0, 0), aanloop=4., sleutels=[(-9, dict(v=S["zeer"]))]),
    "05_ontspannen": dict(tekst="ontspannen 0,85 m/s", duur=10., start=(5, 0, 0), aanloop=4., sleutels=[(-9, dict(v=S["ontspannen"]))]),
    "06_normaal": dict(tekst="normale stap 1,3 m/s", duur=10., start=(8, 0, 0), aanloop=5., sleutels=[(-9, dict(v=S["normaal"]))]),
    "07_stevig": dict(tekst="stevig door 2,1 m/s", duur=8., start=(10, 0, 0), aanloop=7., sleutels=[(-9, dict(v=S["stevig"]))]),
    "08_snel": dict(tekst="snel 3,4 m/s, altijd een voet aan de grond", duur=7., start=(14, 0, 0), aanloop=10., sleutels=[(-12, dict(v=S["snel"]))]),
    "09_versnellen": dict(tekst="versnellen 0,4 naar 3,4 m/s", duur=12., start=(16, 0, 0), aanloop=3., sleutels=[(-9, dict(v=S["zeer"])), (1, dict(v=S["snel"]))]),
    "10_afremmen": dict(tekst="afremmen 2,1 naar stil", duur=9., start=(10, 0, 0), aanloop=6., sleutels=[(-9, dict(v=S["stevig"])), (1.5, dict(v=0.))]),
    "11_snel_stoppen": dict(tekst="snel stoppen uit 3,4 m/s", duur=8., start=(14, 0, 0), aanloop=9., sleutels=[(-12, dict(v=S["snel"])), (1.5, dict(v=0., nood=True))]),
    "12_afbuigen": dict(tekst="links en rechts afbuigen", duur=14., start=(10, 0, 0), aanloop=5., sleutels=[(-9, dict(v=S["normaal"])), (1, dict(draai=.14)), (4.5, dict(draai=-.14)), (11, dict(draai=0.))]),
    "13_bochten": dict(tekst="grote en kleine bocht", duur=16., start=(6, 6, 0), aanloop=4., sleutels=[(-9, dict(v=1.1)), (0, dict(v=1.1, draai=.10)), (6, dict(v=.7, draai=.3))]),
    "14_op_de_plaats": dict(tekst="omdraaien op weinig ruimte", duur=14., start=(0, 0, 0), sleutels=[(0, {}), (1, dict(draai=.3)), (12, dict(draai=0.))]),
    "15_achteruit": dict(tekst="achteruit 0,5 m/s", duur=11., start=(0, 0, 0), sleutels=[(0, {}), (1, dict(v=-.5)), (8.5, dict(v=0.))]),
    "16_opzij": dict(tekst="opzij stappen", duur=12., start=(0, 0, 0), sleutels=[(0, {}), (1, dict(zij=.22)), (5, dict(zij=0.)), (6.5, dict(zij=-.22)), (10, dict(zij=0.))]),
    "17_bergop": dict(tekst="bergop 5 graden, 10 en 15 staan apart", duur=11., start=(9.5, 27, 0), aanloop=3., sleutels=[(-9, dict(v=1.2))]),
    "17b_bergop_15": dict(tekst="bergop 15 graden", duur=13., start=(9.5, 36, 0), aanloop=3., sleutels=[(-9, dict(v=1.2))]),
    "18_bergaf": dict(tekst="bergaf 10 graden", duur=11., start=(-3.5, 27, 0), aanloop=2., sleutels=[(-9, dict(v=1.0))]),
    "19_oneffen": dict(tekst="ongelijke grond", duur=14., start=(9, -18, 0), aanloop=3., sleutels=[(-9, dict(v=1.0))]),
    "19b_stenen": dict(tekst="tussen en over stenen", duur=15., start=(11, -27, 0), aanloop=3., sleutels=[(-9, dict(v=.9))]),
    "20_boomstam": dict(tekst="over een boomstam stappen", duur=14., start=(8.5, -36, 0), aanloop=3., sleutels=[(-9, dict(v=.8))]),
    "21_heuvels": dict(tekst="over heuvels", duur=14., start=(-22, 0, 0), aanloop=3., sleutels=[(-9, dict(v=1.2))]),
}
P["22_sneeuw"] = dict(tekst="door sneeuw", duur=10., start=(12, -48, 0), aanloop=3., sleutels=[(-9, dict(v=1.1))])
P["17_bergop"]["tekst"] = "bergop 10 graden"
