"""Achttien interactieproeven voor de slurf van de mammoet (fase 8A.5). Functionele proeven, geen definitieve animatie. Opbouw: zie slurf_regie.py. Wereld: het dier kijkt naar -x, z omhoog, meters."""
OMLAAG = (0., 0., -1.)
import math
CAM = dict(s_helling=((-3.3, -5.4, .95), (-2.6, 0, .6), 48), s_wikkel=((-4.6, -4.6, 1.0), (-2.65, -.1, .75), 45), s_zij=((-2.6, -6.2, 1.25), (-2.2, 0, 1.15), 45), s_laag=((-4.9, -3.4, .75), (-2.45, -.05, .55), 45), s_schuin=((-6.0, -3.6, 1.75), (-2.4, -.05, .95), 45), s_punt=((-3.9, -2.2, .75), (-2.25, -.12, .5), 60), s_grijp=((-2.9, -1.9, .75), (-2.18, -.12, .5), 70), s_pak=((-4.1, -2.3, .55), (-2.75, -.1, .32), 50), s_mond=((-4.6, -4.2, 1.35), (-2.2, -.05, 1.25), 48), s_voor=((-7.4, -1.9, 1.25), (-2.3, -.02, .95), 50), s_reik=((-5.3, -3.5, 1.15), (-2.55, -.08, .72), 44), s_grond=((-4.6, -2.5, .38), (-2.7, -.08, .22), 50), s_contact=((-4.4, -1.9, .42), (-2.72, -.1, .13), 85),
           r_schuin=((-7.6, -6.4, 2.1), (-1.2, 0, 1.35), 45))          # plek, kijkpunt, brandpunt in mm
SCHUIN = (.15, 0., -.989)          # zo staan de lange vinger en de korte duim samen om een ding op de grond
ADEM = lambda n: [(i * 1.2, {"st_borst.lz": .006 * (i % 2)}) for i in range(n)]
OPEN, DICHT = dict(vinger=-10., duim=-20.), dict(vinger=55., duim=30.)
PROFIEL = "mammoet"          # voor proef.py: welk dierprofiel bij deze proeven hoort
TAKJE = dict(a=(-2.76, -.30, .016), b=(-2.70, .10, .016), r=.016, wat="takje", grijp=True)
KOP_LAAG = {"st_nek.rx": -9., "st_kop.rx": -8.}
# een takje van de grond pakken: boven het takje gaan hangen, zakken, sluiten, tillen
def reik(t0, doel, richting=(-.41, 0., -.91), rk=.8, via=(-2.95, -.12, .85), hoog=(-2.55, -.12, 1.12), rol=.25, **meer):
    """Van rust naar een doel zonder dubbelvouwen of zwiepen: opgerold optillen, naar voren uitrollen (via), dan zakken naar het doel. Klaar na 2,9 s."""
    return [(t0, dict(doel=hoog, doel_kracht=0., doel_richting=richting, richting_kracht=0., krul=0., rol=0., **meer)), (t0 + .2, dict(doel_kracht=0.)), (t0 + .6, dict(rol=rol)), (t0 + 1.4, dict(doel_kracht=1., rol=rol, doel=hoog)), (t0 + 2.2, dict(rol=0., doel=via, richting_kracht=0.)), (t0 + 2.9, dict(doel=doel, richting_kracht=rk))]


def over(t0, doel, hoog=(-2.55, -.12, 1.12), rol=.25):
    """Over een obstakel heen: opgerold optillen langs het lijf, pas erboven uitrollen."""
    return [(t0, dict(doel=hoog, doel_kracht=0., krul=0., rol=0., richting_kracht=0., doel_richting=(-.5, 0, -.86))), (t0 + .4, dict(doel_kracht=0.)), (t0 + .8, dict(rol=rol)), (t0 + 2.2, dict(doel_kracht=1., rol=rol, doel=hoog)), (t0 + 3.7, dict(rol=0., doel=doel))]


def terug_over(t0, hoog=(-2.55, -.12, 1.12), rol=.25):
    return [(t0, dict(rol=0., krul=0., doel_kracht=1.)), (t0 + 1.4, dict(rol=rol, doel=hoog, doel_kracht=1., richting_kracht=0.)), (t0 + 3., dict(rol=rol, doel_kracht=0.)), (t0 + 3.8, dict(rol=0.))]


def om_tak(x, z, r, tijden, tot=210):
    """De punt draait om een tak met zijn as langs y: 0 graden = ervoor, 90 = eronder, 180 = erachter."""
    G = range(0, tot + 1, 30); t0, t1 = tijden; return [(t0 + (t1 - t0) * g / tot, dict(doel=(x - r * math.cos(math.radians(g)), -.12, z - r * math.sin(math.radians(g))), **({"krul_punt": 0.} if g == 0 else {}))) for g in G]


def terug(t0, via=(-2.95, -.12, .85), hoog=(-2.70, -.12, .75), rust=(-2.62, -.13, .42), rol=.25):
    """Terug naar rust: naar voren optillen, oprollen, zakken naar waar de punt uit zichzelf al hangt en daar loslaten. Elders loslaten geeft een zwiep van 4,5 m/s. Duurt 4,6 s."""
    return [(t0, dict(rol=0., krul=0., doel_kracht=1.)), (t0 + .8, dict(rol=0., doel=via, richting_kracht=0.)), (t0 + 1.8, dict(rol=rol, doel=hoog, doel_kracht=1., krul=0., vinger=0., duim=0.)), (t0 + 2.9, dict(rol=rol, doel=rust, doel_kracht=1., krul=40.)), (t0 + 3.9, dict(rol=rol, doel_kracht=0., krul=40.)), (t0 + 4.6, dict(rol=0., krul=0.))]


def pak(t0, naam="takje", hoog=.34):
    return reik(t0, (naam, 0, 0, hoog), SCHUIN, tonus=.7, **OPEN) + [(t0 + 3.2, dict(doel=(naam, 0, 0, .05), **OPEN)), (t0 + 3.8, dict(doel=(naam, 0, 0, .03), **OPEN)), (t0 + 4.7, dict(doel=(naam, 0, 0, -.042), **DICHT))]


P = {
 "01_ontspannen": dict(tekst="Ontspannen stilstand", beeld="s_zij", duur=5., lijf=ADEM(5), sleutels=[(0, dict(tonus=.45)), (1.2, dict(krul=0., zwaai=0.)), (2.6, dict(krul=7., zwaai=5.)), (4.4, dict(krul=0., zwaai=0.))]),
 "02_kop_laag": dict(tekst="Hoofd zakt, slurf legt zich op de grond", beeld="s_laag", duur=10., lijf=[(0, {}), (1.6, {}), (3.8, {"st_nek.rx": -12., "st_kop.rx": -11.}), (6.4, {"st_nek.rx": -12., "st_kop.rx": -11.}), (8.2, {}), (10., {})], sleutels=[(0, dict(tonus=.6, wrijving=.6, krul=0., krul_punt=0., strek=0.)), (1.5, dict(krul=70., krul_punt=30., strek=.9, duim=0., vinger=0.)), (3., dict(duim=38., vinger=10.)), (3.6, dict(krul=70.)), (4.8, dict(krul=48.)), (5.4, dict(krul=48.)), (6.4, dict(krul=70., duim=38., vinger=10.)), (7.4, dict(duim=0., vinger=0.)), (8., dict(krul=70., krul_punt=30., strek=.9)), (9.6, dict(krul=0., krul_punt=0., strek=0.))]),
 "03_kop_op": dict(tekst="Hoofd omhoog, slurf komt later", beeld="s_zij", duur=5.5, lijf=[(0, {}), (.5, {}), (1.3, {"st_nek.rx": 9., "st_kop.rx": 13.}), (3.2, {"st_nek.rx": 9., "st_kop.rx": 13.}), (4.3, {}), (5.5, {})], sleutels=[(0, dict(tonus=.35, traag=.85))]),
 "04_s_vorm": dict(tekst="S-vorm: tegengestelde bochten", beeld="s_voor", duur=6., lijf=ADEM(6), sleutels=[(0, {}), (.4, dict(golf_x=0., krul=0.)), (2.2, dict(golf_x=105., krul=62.)), (3.4, dict(golf_x=105., krul=62.)), (5.4, dict(golf_x=0., krul=0.))]),
 "05_zij_torsie": dict(tekst="Zijwaarts met torsie", beeld="s_voor", duur=7., lijf=ADEM(6), sleutels=[(0, dict(zwaai=0., draai_=0., krul=0.)), (1.8, dict(zwaai=68., draai_=70., krul=38.)), (2.8, dict(zwaai=68., draai_=70., krul=38.)), (5.0, dict(zwaai=-68., draai_=-70., krul=38.)), (5.6, dict(zwaai=-68., draai_=-70., krul=38.)), (7., dict(zwaai=0., draai_=0., krul=0.))]),
 "06_oprollen": dict(tekst="Oprollen en ontspannen", beeld="s_zij", duur=7.5, lijf=ADEM(7), sleutels=[(0, dict(rol=0., krul=0., rol_kant=0.)), (3., dict(rol=.55, krul=30.)), (4.4, dict(rol=.55, krul=30.)), (7., dict(rol=0., krul=0.))]),
 "07_punt_los": dict(tekst="Alleen de slurfpunt beweegt", beeld="s_punt", duur=8., lijf=ADEM(7), sleutels=[(0, dict(punt_x=0., punt_y=0., punt_z=0.)), (1.2, dict(punt_x=65.)), (2.4, dict(punt_x=-42., punt_z=0.)), (3.6, dict(punt_x=0., punt_z=42.)), (4.8, dict(punt_z=-42., punt_y=0.)), (6., dict(punt_z=0., punt_y=60.)), (7., dict(punt_y=-60.)), (8., dict(punt_y=0.))]),
 "08_vinger_duim": dict(tekst="Vinger en duim apart", beeld="s_grijp", duur=8., lijf=ADEM(7), sleutels=[(0, dict(vinger=0., duim=0., vinger_zij=0., duim_zij=0.)), (.9, dict(vinger=-30., duim=0.)), (1.9, dict(vinger=48., duim=0.)), (2.9, dict(vinger=0., duim=-28.)), (3.9, dict(vinger=0., duim=40.)), (4.9, dict(**OPEN, vinger_zij=0., duim_zij=0.)), (5.7, dict(vinger_zij=16., duim_zij=-14.)), (6.7, dict(vinger_zij=0., duim_zij=0., **DICHT)), (8., dict(vinger=0., duim=0.))]),
 "09_zoeken": dict(tekst="Zoeken over de grond", beeld="s_laag", duur=13.9, lijf=[(0, {}), (1.7, {}), (3.3, KOP_LAAG), (8.5, KOP_LAAG), (9.7, {}), (11.5, {})], sleutels=reik(.1, (-2.6, -.1, .32), (-.35, 0, -.94), .6) + [(3.5, dict(doel=(-2.6, -.45, .035))), (4.2, dict(doel=(-2.8, -.15, .035))), (5.1, dict(doel=(-2.65, .35, .035))), (6.3, dict(doel=(-3.0, .20, .035))), (7.5, dict(doel=(-3.0, -.35, .035), doel_kracht=1., richting_kracht=.6)), (8.5, dict(doel=(-2.75, -.2, .28), doel_kracht=1., richting_kracht=.6))] + terug(8.5)),
 "10_takje_pakken": dict(tekst="Klein takje van de grond pakken", beeld="s_reik", duur=8.5, lijf=[(0, {}), (1.7, {}), (3.3, KOP_LAAG), (4.9, KOP_LAAG), (6.9, {}), (8.5, {})], dingen=dict(takje=TAKJE), sleutels=pak(.2) + [(5.1, dict(doel=(-2.73, -.10, .045), krul_punt=0., krul=0., doel_kracht=1., richting_kracht=.8, **DICHT)), (7.1, dict(doel=(-2.75, -.12, .75), richting_kracht=.3)), (8.5, dict(doel=(-2.75, -.12, .78), **DICHT))]),
 "11_loslaten": dict(tekst="Klein voorwerp loslaten", beeld="s_reik", duur=12.6, lijf=[(0, {}), (1.7, {}), (3.3, KOP_LAAG), (7.2, KOP_LAAG), (8.4, {}), (10.2, {})], dingen=dict(takje=dict(a=(-2.74, -.13, .03), b=(-2.74, -.07, .03), r=.03, wat="vrucht", grijp=True)), sleutels=pak(.2) + [(4.9, dict(doel=(-2.74, -.10, .05), **DICHT)), (5.9, dict(doel=(-2.70, .15, .30))), (6.6, dict(doel=(-2.70, .15, .14), **DICHT)), (7.2, dict(doel=(-2.70, .15, .14), richting_kracht=.8, doel_kracht=1., **OPEN))] + terug(7.2)),
 "12_wikkelen": dict(tekst="Om een dikke tak wikkelen en tillen", beeld="s_wikkel", duur=12., lijf=ADEM(11), dingen=dict(tak=dict(a=(-2.85, -.95, .60), b=(-2.85, .70, .60), r=.055, wat="tak", wikkel=True, omvat=90, marge=.022, knoop=16)), sleutels=over(.1, (-3.05, -.12, 1.05)) + om_tak(-2.85, .60, .18, (5.2, 8.9), 180) + [(9., dict(doel=(-2.685, -.12, .695), krul_punt=-90.)), (11.3, dict(doel=(-2.685, -.12, 1.145))), (12., dict(doel=(-2.685, -.12, 1.145), doel_kracht=1., krul_punt=-90.))]),
 "13_naar_mond": dict(tekst="Voorwerp naar de mond brengen", beeld="s_reik", duur=11., lijf=[(0, {}), (1.7, {}), (3.3, KOP_LAAG), (4.9, KOP_LAAG), (6.9, {"st_kop.rx": 5.}), (8.1, {"st_kop.rx": 8., "st_kaak.rx": -16.}), (10.3, {"st_kop.rx": 8., "st_kaak.rx": -16.}), (11., {"st_kop.rx": 5.})], dingen=dict(takje=TAKJE), sleutels=pak(.2) + [(5.1, dict(doel=(-2.73, -.10, .045), krul_punt=0., krul=0., doel_kracht=1., richting_kracht=.8, **DICHT)), (6.7, dict(doel=(-2.72, -.10, .80), richting_kracht=0., krul_punt=-60.)), (7.9, dict(doel=(-2.35, -.06, 1.12), krul=20., krul_punt=-170.)), (9.5, dict(doel=(-2.18, -.04, 1.55), krul=20., krul_punt=-230.)), (11., dict(doel=(-2.18, -.04, 1.55), **DICHT))]),
 "14_obstakel": dict(tekst="Over een omgevallen stam heen reiken", beeld="s_schuin", duur=11.5, lijf=ADEM(11), dingen=dict(stam=dict(a=(-3.05, -1.3, .30), b=(-3.05, 1.1, .30), r=.11, wat="stam", vast=True)), sleutels=over(.1, (-3.15, -.12, .85)) + [(4.4, dict(doel=(-3.37, -.12, .75))), (5.6, dict(doel=(-3.37, -.12, .38))), (6.4, dict(doel=(-3.37, -.12, .38))), (7.6, dict(doel=(-3.25, -.12, .85)))] + terug_over(7.6)),
 "15_punt_houden": dict(tekst="Punt blijft staan, hoofd beweegt", beeld="s_zij", duur=9.5, lijf=[(0, {}), (3.0, {}), (4.2, {"st_nek.rx": 7., "st_kop.rx": 8.}), (5.4, {"st_nek.rx": -8., "st_kop.rx": -8.}), (6.6, {"st_nek.rz": 11., "st_kop.rz": 9.}), (7.8, {"st_nek.rz": -11., "st_kop.rz": -9.}), (9., {}), (9.5, {})], sleutels=reik(0., (-2.70, -.12, .55), rk=0.) + [(10., dict(doel=(-2.70, -.12, .55)))]),
 "16_helling": dict(tekst="Slurf volgt een helling", beeld="s_helling", duur=12.0, lijf=[(0, {}), (1.7, {}), (3.3, KOP_LAAG), (6.6, KOP_LAAG), (7.8, {}), (9.6, {})], helling=((-2.60, 0, 0), (.42, 0, .9075)), sleutels=reik(.1, (-2.90, -.1, .44), (-.41, 0, -.91), .7) + [(3.7, dict(doel=(-3.01, -.1, .27), doel_richting=(-.41, 0, -.91))), (4.3, dict(doel_richting=(-.70, 0, -.55))), (5.3, dict(doel=(-3.28, -.1, .40))), (6.5, dict(doel=(-3.15, .22, .335), doel_kracht=1., richting_kracht=.7))] + terug(6.6)),
 "17_doelen": dict(tekst="Meerdere doelen achter elkaar", beeld="s_voor", duur=13.1, lijf=ADEM(8), sleutels=reik(.0, (-2.7, -.6, .8), rk=0.) + [(3.5, dict(doel=(-3.0, .45, 1.25))), (3.9, dict(doel=(-3.0, .45, 1.25))), (5.1, dict(doel=(-2.75, .5, .25))), (5.7, dict(doel=(-2.75, .5, .25))), (7.1, dict(doel=(-3.1, -.5, 1.5))), (7.7, dict(doel=(-3.1, -.5, 1.5), doel_kracht=1.))] + terug(7.7)),
 "18_samen": dict(tekst="Alles samen met het hele lichaam", beeld="r_schuin", duur=11.5, dingen=dict(takje=TAKJE), sleutels=pak(.8) + [(5.7, dict(doel=(-2.73, -.10, .045), richting_kracht=.8, krul=0., doel_kracht=1., **DICHT)), (7.7, dict(doel=(-2.9, -.35, 1.0), richting_kracht=.2)), (9.5, dict(doel=(-3.0, .35, 1.25), doel_kracht=1.)), (11.5, dict(doel=(-2.7, -.1, .7), **DICHT))],
        lijf=[(0, {}), (2.3, {}), (3.9, {**KOP_LAAG, "st_zwaartepunt.ly": .07, "st_zwaartepunt.lz": -.012, "st_oor_L.rz": -12., "st_oor_R.rz": 12.}), (5.0, {**KOP_LAAG, "st_zwaartepunt.ly": .07, "st_zwaartepunt.lz": -.012, "st_staart.zwaai": 20.}), (7.4, {"st_nek.rz": 9., "st_kop.rz": 8., "st_kop.rx": 5., "st_oor_L.rz": -24., "st_oor_R.rz": 24., "st_blik.knipper": 0., "st_staart.zwaai": -20.}), (9.4, {"st_nek.rz": -9., "st_kop.rz": -8., "st_kop.rx": 4., "st_blik.rz": -6., "st_zwaartepunt.lx": .05}), (11., {})]),
}
PROEVEN = {n: [*([(0., {})] if p["lijf"][0][0] > 0 else []), *p["lijf"], *([(p["duur"], p["lijf"][-1][1])] if p["lijf"][-1][0] < p["duur"] else [])] for n, p in P.items()}


def oud(n):
    """Een proef uit fase 8A met dezelfde stuurwaarden, om 8A en 8A.5 naast elkaar te zetten. Krul en zwaai betekenen hetzelfde; vinger en duim hebben nu een waarde over alle kootjes samen, plus = dicht."""
    import proeven_mammoet as M; S = []
    for t, w in M.PROEVEN[n]:
        g = lambda k: w.get(k, 0.)
        S.append((t, dict(krul=g("st_slurf.krul"), krul_punt=g("st_slurf.krul_punt"), zwaai=g("st_slurf.zwaai"), vinger=-g("st_vinger.rx") - g("st_vinger_2.rx"), duim=g("st_duim.rx"))))
    return dict(tekst=n, beeld="s_schuin", duur=M.PROEVEN[n][-1][0], sleutels=S)


OUD = {"8A_" + n: dict(oud(n), lichaam=n) for n in ("07_hoofd_op_neer", "09_slurf_ontspannen", "10_slurf_mond", "11_slurf_zij", "12_slurfpunt", "16_samen")}
