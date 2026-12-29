"""Mammoetsteppe tijdens de laatste ijstijd. Alleen getallen: de techniek zit in de algemene onderdelen."""
WEZEN = "mammoet"          # wie er staat: maten en vrije plekken in tools/genesis/profielen/creatures/mammoet.py
WIND = (.93, -.36)          # waait mee van rechts achter naar links voor, zodat hopen en gras één richting houden

TERREIN = dict(zaad=11, wind=WIND, heuvel=5.5, heuvelgolf=170., glooi=.55, voetheuvel=55., bult=.07, polvorm=.05, geul=.35, sneeuw=.10, duin=.085, plek=.25, sastrugi=.062, ribbel=.135, ribbelhoog=.0055, voetdiepte=.105,
    vrij=((-2.85, -.31, .55, .045),),
    rivier=dict(y=39., bocht=6., golf=62., fase=.6, breed=27., begin=5., diep=1.5, insnijding=.45, ophoping=.24, kaal=.115))

# keuze per voetafdruk: hoe diep de zool staat, volgt uit het dier (zool op z = 0) en de sneeuwdikte eronder
STAP = dict(pas=1.32, eerder=16, rand=.045)

BERGEN = (
    dict(afstand=6500., van=-25., tot=205., voet=-60., kaart=dict(net=(1500, 260), lengte=28000., diepte=4200., hoogte=640., golf=1500., zaad=3, druppels=520000)),
    dict(afstand=11500., van=-25., tot=205., voet=-80., kaart=dict(net=(2000, 330), lengte=48000., diepte=7500., hoogte=2500., golf=3300., zaad=8, druppels=600000)),
    dict(afstand=23000., van=-25., tot=205., voet=-150., kaart=dict(net=(1100, 160), lengte=90000., diepte=11000., hoogte=4200., golf=5200., zaad=21, druppels=280000)))

STEEN = dict(steen=((.105, .095, .085), (.185, .170, .150), (.070, .064, .060)), sneeuwhelling=.80, hol=2.2)
BERGSTEEN = dict(steen=((.12, .112, .108), (.19, .178, .168), (.085, .080, .078)), sneeuwhelling=.70, hol=.20)
SNEEUW = dict(vers=(.86, .885, .92), oud=(.78, .815, .86), geperst=(.66, .72, .79), door=.55, doorstraal=.018, kristal=.0035, glinster=.012)
IJS = dict(doorzicht=.25)

# hoofdstenen: x, y, straal, zaad
ROTSEN = ((-7.6, 4.6, .85, 4), (-8.9, 5.5, .50, 9), (6.2, 7.5, 1.15, 14), (7.7, 6.6, .55, 23), (-14.5, 13., 1.3, 31), (15., 17., 1.7, 5), (-3.0, 24., .9, 12), (-24., 21., 1.5, 17), (2.5, 12.5, .6, 40), (28., 27., 2.0, 41))
DICHT = dict(gras=9500, struik=300, kei=5200, strooisel=1500, ver=240)

NEVEL = dict(zicht=12500., schaalhoogte=1300., laag=1 / 190., laagdikte=4.5, laagvoet=-2.0, bundel=5.)

LICHT = {
    "gouden": dict(hoek=-6., hoogte=6.5, hemel=.20, zon=6.2, zonkleur=(1., .64, .36), zonmaat=.7, wolk=(.44, .74, .60), wolkkleur=(.50, .50, .55), wolkzon=(1.3, .78, .48), waas=(.72, 11.), belichting=.46, koel=(.25, .32, .43), warm=(1., .60, .32), warmte=.85, gloed=1.6, sterk=.34),
    "ochtend": dict(hoek=-72., hoogte=8.5, hemel=.17, zon=5.0, zonkleur=(1., .68, .41), zonmaat=.6, wolk=(.50, .80, .45), wolkkleur=(.18, .20, .25), wolkzon=(.7, .50, .34), waas=(.72, 11.), belichting=.10, koel=(.33, .38, .47), warm=(.9, .62, .42), warmte=.5, gloed=.7, sterk=.36),
    "diffuus": dict(hoek=2., hoogte=14., hemel=.16, zon=0., zonkleur=(1, 1, 1), wolk=(.0, .30, .92), wolkkleur=(.50, .55, .62), wolkzon=(.66, .67, .69), waas=(.85, 6.), belichting=.18, koel=(.50, .55, .62), warm=(.62, .63, .65), warmte=.4, gloed=.1, sterk=.95, look="AgX - Medium High Contrast")}

# camera, doel, brandpunt (mm), diafragma, scherpstelbereik in m (fijn net). verschuif = beeldvak opschuiven zonder te kantelen
CAMERA = {
    "A": dict(plek=(-11.6, -8.6, .80), doel=(-3.3, .6, 2.05), mm=35., f=8.),
    "B": dict(plek=(-3.9, -25., 2.5), doel=(-3.4, 0., 1.75), mm=60., f=8.),
    "C": dict(plek=(-12.9, -12.4, 1.6), doel=(-3.35, .35, 1.72), mm=50., f=5.6)}

# stenen die alleen bij een bepaald camerastandpunt horen
# extra pollen als voorgrond: x, y, straal, aantal
VOORGRAS = {"C": ((-10.6, -5.6, .8, 48), (-9.6, -4.6, .9, 52), (-7.0, -9.0, .8, 48), (-6.0, -8.4, 1.0, 46), (-4.9, -6.4, .9, 34)), "A": (), "B": ()}
VOORGROND = {"C": ((-9.0, -2.6, .62, 52), (-8.0, -2.9, .24, 61), (-5.2, -6.9, .40, 9), (-4.5, -7.3, .17, 88)), "A": ((-9.9, -4.2, .30, 52),), "B": ()}
