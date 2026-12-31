"""Kleine verschillen tussen dieren van dezelfde soort, uit een zaad. maak(0) is het referentiedier. Alles blijft binnen grenzen waarin gang, slurf en vacht getest zijn.

schaal   grootte van het hele dier (0,94-1,05); snelheden en paslengte schalen mee
gang     kleine afwijkingen in de gangmaten (gang_kern.MAAT), als vermenigvuldiging
leven    tempo van adem, knipperen en oren
geest    karakter: wandeltempo, nieuwsgierigheid, schrikachtigheid, eetlust
kleur    hoe licht en hoe rood de vacht is, als vermenigvuldiging
"""
import random


def maak(zaad):
    if not zaad: return dict(schaal=1., gang={}, leven={}, geest={}, kleur=(1., 1., 1.), slurf={})
    r = random.Random(zaad * 101 + 7); u = r.uniform; k = u(.82, 1.18); w = u(-.06, .06)
    return dict(schaal=round(u(.94, 1.05), 3), gang=dict(hoog_v=u(.88, 1.15), hoog_a=u(.88, 1.15), sway=u(.8, 1.2), voorlast=u(.8, 1.25), rug_rol=u(.8, 1.2), rug_koers=u(.8, 1.2)), leven=dict(adem=u(.90, 1.12), blik=u(.75, 1.3), oor=u(.7, 1.4)), geest=dict(tempo=u(.90, 1.08), nieuws=u(.7, 1.3), schrik=u(.7, 1.25), eetlust=u(.8, 1.2)), kleur=(k * (1 + w), k, k * (1 - w)), slurf=dict(tonus=u(-.05, .05)))
