"""Rekenkern voor lopen op vier poten: een stap in de tijd. Klok, voetplaatsing, romp, poten, gewicht, spieren en naveren.

Enige bron, net als slurf_kern.py en in dezelfde beperkte taal: Blender en de proeven voeren dit uit als Python (gang_sim.py), Unreal als Control Rig (rigvm.py).
Eenheden: meters, seconden, radialen; rechtshandig, z omhoog, neus naar -x bij koers 0. Alles hier staat in de wereld; de host trekt zelf de plek van het dier eraf.

Volgorde per beeld
1 klok      snelheid -> frequentie, steunduur en fase, uit metingen aan olifanten (zie profielen/mammoet_gang.py). De klok staat stil als het dier stilstaat en elke voet goed staat.
2 voeten    een voet mag los als zijn beurt er is en de andere poten hem kunnen missen. In de lucht zoekt hij de plek waar het dier straks boven staat; op de grond ligt hij vast in de wereld.
3 romp      hoogte, helling en zijwaartse verplaatsing volgen uit de voeten en de belasting; de wervels verdelen het verschil tussen bekken en borst.
4 poten     schouderblad, twee gewrichten exact, voet rolt over bal en teen, kussen drukt in onder belasting.
5 naveren   buik, oren en staart: een massa aan een veer, in de wereld, dus ze voelen snelheid, remmen en draaien.

Poten: 0 links achter, 1 links voor, 2 rechts achter, 3 rechts voor. `bodem_z(p)` en `bodem_n(p)` levert de host: hoogte en richting van de grond onder p.
"""
from math import sqrt, sin, cos, exp, acos
from slurf_kern import V, Q, dot, cross, lengte, eenheid, meng, inv, draai, norm, as_hoek, tussen_vec, klem, zacht, kies, macht


def bodem_z(p): return 0.
def bodem_n(p): return V(0., 0., 1.)


# ---- hulpjes van een regel; rigvm.py vult ze op de plek zelf in
def lin(a, b, t): return a + (b - a) * t
def naar(a, b, d): return a + klem(b - a, -d, d)
def om_z(h): return Q(0., 0., sin(h * .5), cos(h * .5))
def om_y(h): return Q(0., sin(h * .5), 0., cos(h * .5))
def om_x(h): return Q(sin(h * .5), 0., 0., cos(h * .5))
def half(q): return norm(Q(q.x, q.y, q.z, q.w + 1.))
def rond(x): return x - kies(x >= 1., 1., 0.) + kies(x < 0., 1., 0.)
def bult(s): return 16. * s * s * (1. - s) * (1. - s)
def glad(s): return s * s * s * (10. - 15. * s + 6. * s * s)
def oploop(u): return u * u * u * (1. - .5 * u)          # weg bij een snelheid die vloeiend van 0 naar 1 gaat
def baan(s, a, c): return (a * oploop(klem(s / a, 0., 1.)) + max(s - a, 0.) - c * oploop(klem((s - 1. + c) / c, 0., 1.))) / (1. - .5 * a - .5 * c)          # van 0 naar 1: optrekken in deel a, gelijke snelheid, afremmen in deel c
def zwaai(s, m, a, c, w): return lin(glad(macht(s, m)), baan(s, a, c), w)
def grof(n, k): return sin(n * 12.9898 + k * 4.1414 + sin(n * 7.233 + k))          # getal tussen -1 en 1 dat per stap verspringt
def hoekrest(h): return h - kies(h > 3.14159, 6.28319, 0.) + kies(h < -3.14159, 6.28319, 0.)

GINVOER = dict(gDt="f", gPlek="V", gKoers="f", gVoor="f", gZij="f", gDraai="f", gWensV="f", gWensZ="f", gWensD="f", gRem="f",          # plek op de grond, koers, snelheid vooruit en opzij, draaisnelheid; waar het naartoe gaat en hoe hard het mag remmen
    gVar="f", gKopX="f", gKopZ="f", gSpier="f", gVeer="f", gHoog="f", gAdem="f", gLeef="f", gOorL="f", gOorR="f", gStaart="f", gNZ="i")          # variatie per stap, eigen kopstand, spieren aan, naveren aan, extra stahoogte; adem (0 uit, 1 in) als gLeef 1 is; oren naar voren in radialen
GVAST = dict(gMaat="f[]", gHeup="V[]", gKnie="V[]", gEnkel="V[]", gBal="V[]", gTeen="V[]", gHiel="V[]", gTop="V[]", gLa="f[]", gLb="f[]", gThuis="V[]", gPool="V[]", gKus="V[]", gWer="V[]", gAand="f[]", gZP="V[]", gZT="V[]", gZO="i[]", gZF="f[]", gZD="f[]", gZM="f[]", gZG="f[]", gZK="i[]")
GGEHEUGEN = dict(gKlaar="f", gFase="f", gLoop="f", gSnel="f", gKant="f", gTijd="f", gAan="f",
    gLos="i[]", gS="f[]", gT="f[]", gTel="i[]", gVP="V[]", gVN="V[]", gVY="f[]", gAP="V[]", gAN="V[]", gAY="f[]", gDP="V[]", gDN="V[]", gDY="f[]", gHo="f[]", gRol="f[]", gRl="f[]", gLast="f[]", gDruk="f[]", gRek="f[]", gUit="f[]", gDF="V[]", gDV="V[]",
    gLijf="V", gLijfV="V", gHel="V", gHelV="V", gBek="V", gBor="V", gZak="f", gKop="V", gKopV="V", gVz="f",
    gRP="V[]", gRQ="Q[]", gPP="V[]", gPQ="Q[]", gSC="V[]", gZX="V[]", gZV="V[]", gZR="Q[]", gZB="V[]", gHk="f[]", gAct="f[]")
# maten in gMaat, op volgorde
MAAT = ("h", "Lf", "Ff", "Fe", "Bf", "Bl", "Bdiff", "Pf", "Pl", "span", "hoog_v", "hoog_a", "rol_af", "rol_top_v", "rol_top_a", "rol_neer", "zak0", "zak1", "sway", "voor", "smal", "wijk", "blad_k", "blad_max", "rug_rol", "rug_koers", "teen", "bekken_x", "borst_x", "mid_v", "mid_a", "los_a", "los_b", "zool",
        "vorm", "op_v", "neer_v", "op_a", "neer_a", "duur", "af_t", "af_p", "zr_a", "zr_b", "zr_c", "vrij_a", "vrij_v", "vrij_l", "Px", "voorlast", "wacht")          # vorm 0 = zwaai van fase 8B; 1 = afrollen en zwaaien als een doorgaande beweging; vrij_*: kleinste afstand tussen twee voeten, hart op hart (achter, voor, zelfde kant), 0 = uit


def gang(gDt, gPlek, gKoers, gVoor, gZij, gDraai, gWensV, gWensZ, gWensD, gRem, gVar, gKopX, gKopZ, gSpier, gVeer, gHoog, gAdem, gLeef, gOorL, gOorR, gStaart, gNZ,
         gMaat, gHeup, gKnie, gEnkel, gBal, gTeen, gHiel, gTop, gLa, gLb, gThuis, gPool, gKus, gWer, gAand, gZP, gZT, gZO, gZF, gZD, gZM, gZG, gZK,
         gKlaar, gFase, gLoop, gSnel, gKant, gTijd, gAan, gLos, gS, gT, gTel, gVP, gVN, gVY, gAP, gAN, gAY, gDP, gDN, gDY, gHo, gRol, gRl, gLast, gDruk, gRek, gUit, gDF, gDV, gLijf, gLijfV, gHel, gHelV, gBek, gBor, gZak, gKop, gKopV, gVz, gRP, gRQ, gPP, gPQ, gSC, gZX, gZV, gZR, gZB, gHk, gAct):
    kq = om_z(gKoers); vw = draai(kq, V(-gVoor, gZij, 0.)); gTijd = gTijd + gDt
    if gKlaar < .5:          # eerste beeld: elke voet onder zijn eigen heup
        for i in range(4):
            p = gPlek + draai(kq, gThuis[i]); p = V(p.x, p.y, bodem_z(V(p.x, p.y, gPlek.z))); n = bodem_n(p); gVP[i] = p; gVN[i] = n; gVY[i] = gKoers; gDP[i] = p; gDN[i] = n; gDY[i] = gKoers; gAP[i] = p; gAN[i] = n; gAY[i] = gKoers; gLos[i] = 0; gS[i] = 0.; gT[i] = .5; gRol[i] = 0.; gRl[i] = 0.; gLast[i] = .25; gDruk[i] = 1.; gTel[i] = 0; gHo[i] = 0.; gUit[i] = 0.; gDF[i] = p; gDV[i] = V(0., 0., 0.)
        gFase = .78; gLoop = 0.; gSnel = 0.; gKant = 1.; gLijf = V(0., 0., 0.); gLijfV = V(0., 0., 0.); gHel = V(0., 0., 0.); gHelV = V(0., 0., 0.); gBek = V(0., 0., 0.); gBor = V(0., 0., 0.); gZak = 0.; gKop = V(0., 0., 0.); gKopV = V(0., 0., 0.)
    # ---- 1 klok
    ho = gMaat[0]; wt = sqrt(9.81 * ho); u = sqrt(gVoor * gVoor + gZij * gZij) + abs(gDraai) * 2.2; gSnel = gSnel + (u - gSnel) * (1. - exp(-gDt / .25)); fout = 0.
    for i in range(4):
        p = gPlek + draai(kq, gThuis[i]) - gVP[i]; d = sqrt(p.x * p.x + p.y * p.y) + abs(hoekrest(gKoers - gVY[i])) * .4
        if gLos[i] < 1: fout = max(fout, d)
    beweegt = kies(max(u, abs(gWensV) + abs(gWensZ) + abs(gWensD)) > .04, 1., 0.); gLoop = kies(beweegt > .5 or fout > .07, 1., 0.); uh = klem(max(gSnel, min(abs(gWensV) * .6, 1.)) / wt, .15, 1.1)
    fr = gMaat[2] * macht(uh, gMaat[3]) / sqrt(ho / 9.81) * (1. + 1.5 * min(abs(gHel.x), .35)); lg = (macht(uh, .001) - 1.) * 434.294          # stappen per seconde per poot; lg = log10 zonder logaritmeblok
    be = klem(gMaat[4] - gMaat[5] * lg - gMaat[39] * zacht(uh, .15, .22) * (1. - zacht(uh, .45, .8)), .50, .84); fa = gMaat[7] + gMaat[8] * uh + gMaat[48] * (1. - zacht(max(gSnel, abs(gWensV) * .6) / wt, .13, .18)); gKant = gKant + (kies(gVoor < -.03, -1., 1.) - gKant) * (1. - exp(-gDt / .3)); tz = 1. / fr
    inlucht = 0; sv = 0.
    for i in range(4): inlucht = inlucht + gLos[i]
    if gMaat[50] > .001:          # wegstappen: eerst het gewicht naar de andere kant, dan pas een poot los
        if gLoop > .5 and gAan < .01 and inlucht < 1: p = draai(inv(kq), gVP[0] - gVP[2]); gFase = rond(be - gMaat[6] - .021 + kies(p.x * gKant + hoekrest(gKoers - gVY[0]) * .2 > 0., .5, 0.))          # de achterpoot die het verst achterblijft gaat eerst
        gAan = kies(gLoop > .5, min(gAan + gDt / gMaat[50] * kies(fout > .30, 4., 1.), 1.), max(gAan - gDt * 1.5, 0.)); gFase = rond(gFase + gDt * fr * gLoop * kies(gAan < 1. and inlucht < 1, 0., 1.))
    else: gAan = 1.; gFase = rond(gFase + gDt * fr * gLoop)
    # ---- 2 voeten
    for i in range(4):
        voor = i % 2; an = 1.; b = be + kies(voor > 0, gMaat[6], -gMaat[6]); tl = (1. - b) * tz; ts = b * tz
        ph = rond(rond(gFase + kies(i > 1, 0., .5)) - kies(voor > 0, rond(fa * gKant), 0.)); sv = sv + kies(i > 1, 0. - 1., 1.) * kies(gLos[i] > 0, 1. - gS[i], kies(ph < b, zacht(ph, b - .20, b - .02), 0.) * gLoop)          # vlak voor een poot loskomt leunt het dier al naar de andere kant
        if gLos[i] < 1:
            gT[i] = kies(gLoop > .5, min(gT[i] + gDt / ts, 1.), gT[i] + klem(.5 - gT[i], -gDt, gDt)); maat_ = i + 2; ander = gLos[maat_ % 4]; buur = gLos[(i + 1) % 4] + gLos[(i + 3) % 4]
            p = gPlek + draai(kq, gThuis[i]) - gVP[i]; d = sqrt(p.x * p.x + p.y * p.y) + abs(hoekrest(gKoers - gVY[i])) * .4
            if gLoop > .5 and gAan > .999 and ((ph > b and ph < b + (1. - b) * .6) or (d > lin(gMaat[9] * 1.22, min(gMaat[9] * 1.22, u * ts * .5 + .30), gMaat[34]) and buur < 1) or (gMaat[34] > .5 and d > u * ts * .5 + .38)) and (ander < 1 or be < .53) and (buur < 1 or (max(uh, gSnel / wt * 1.3 * gMaat[34]) > .16 and buur < 2) or (gMaat[34] > .5 and buur < 2 and d > u * ts * .5 + .38)) and (beweegt > .5 or d > .035) and (gT[i] > .35 or d > .30):
                gLos[i] = 1; gS[i] = 0.; gUit[i] = 0.; gAP[i] = gVP[i]; gAN[i] = gVN[i]; gAY[i] = gVY[i]; gRl[i] = gRol[i]; gTel[i] = gTel[i] + 1; gHo[i] = 0.
        if gLos[i] > 0:
            q = draai(kq, V(-1., 0., 0.)); d = dot(gVP[i + 1 - voor * 2] - gVP[i], q) * gKant * kies(voor > 0, 0. - 1., 1.); g = kies(gKant * kies(voor > 0, 0. - 1., 1.) > 0. and d > -.05 and d < .66 and gLos[i + 1 - voor * 2] < 1 and gS[i] > .25, .25, 1.)
            vers = kies(gS[i] <= 0., 1., 0.); gS[i] = min(gS[i] + gDt * g / tl, 1.); s = gS[i]; rest = (1. - s) * tl; tempo_ = 1. - kies(voor > 0, .18, -.24) * gKant; zo = kies(voor > 0, gMaat[35], gMaat[37]); zn = kies(voor > 0, gMaat[36], gMaat[38])          # de voorvoet gaat vlot weg en de achtervoet komt laat aan, anders trapt hij op zijn hiel
            if s < .72:          # zoeken naar de plek: waar staat het dier halverwege de volgende steun?
                tm = rest + ts * .5; ve = naar(gVoor, gWensV, gRem * tm); vg = (gVoor + ve) * .5; ze = naar(gZij, gWensZ, .4 * tm); zg = (gZij + ze) * .5; de = naar(gDraai, gWensD, .5 * tm); dg = (gDraai + de) * .5; kh = gKoers + dg * tm; weg = V(-vg * tm, zg * tm, 0.); m = lengte(weg); hs = ve * ts * .5
                weg = weg - V(-1., 0., 0.) * (hs - klem(hs, -gMaat[9] * (1. - min(abs(gHel.x), .35)), gMaat[9])); g = gVar * zacht(gSnel, .05, .5); t = gThuis[i]; t = V(t.x + kies(voor > 0, gMaat[29], gMaat[30]) * zacht(uh, .15, .5) * zacht(gVoor, .05, .8) - gHel.x * .5 + grof(gTel[i], i) * .035 * g, t.y * (1. - gMaat[20] * zacht(uh, .15, .8)) + grof(gTel[i], i + 5) * .022 * g, 0.)
                c = gPlek + draai(om_z(gKoers + dg * tm * .5), weg) + draai(om_z(kh), t); vo = draai(om_z(kh), V(-1., 0., 0.)); zi = draai(om_z(kh), V(0., 1., 0.)); beste = 99.; nb = gDN[i]; w0 = gPlek.z; maat_ = i + 2; no = gVP[maat_ % 4]; nl = gVP[i + 1 - voor * 2]; vr = kies(voor > 0, gMaat[46], gMaat[45]); kant = zi * kies(i > 1, 1., 0. - 1.)
                w = c - no; g3_ = dot(w, vo) * .6; d = sqrt(max(vr * vr - g3_ * g3_, 0.)) - dot(w, kant); c = c + kant * klem(d, 0., .45)          # niet op of door de andere poot van dit paar: de plek schuift naar de eigen kant
                w = c - nl; g3_ = dot(w, kant); d = sqrt(max(gMaat[47] * gMaat[47] - g3_ * g3_, 0.)) - dot(w, vo) * kies(voor > 0, 1., 0. - 1.); maat_ = i + 1 - voor * 2; c = c + vo * (klem(d, 0., .40) * kies(voor > 0, 1., 0. - 1.) * kies(gLos[maat_] < 1 and (1. - gT[maat_]) * ts > rest, 1., 0.))          # staat de voet aan dezelfde kant er straks nog, dan ervoor of erachter blijven
                for k in range(11):          # ligt daar iets scheefs, hobbeligs of hoogs, dan een stukje ernaast
                    sc = kies(k == 0, 0., kies(k == 1, .17, kies(k == 2, -.17, kies(k == 3, .34, kies(k == 4, -.34, kies(k == 7, .52, kies(k == 8, -.52, 0.))))))); q = c + vo * sc + zi * kies(k == 5, .16, kies(k == 6, -.16, kies(k == 9, .30, kies(k == 10, -.30, 0.)))); q = V(q.x, q.y, w0); z0 = bodem_z(q); z1 = bodem_z(q + vo * .36); z2 = bodem_z(q - vo * .30); z3 = bodem_z(q + zi * .24); z4 = bodem_z(q - zi * .24); z5 = bodem_z(q + vo * .25 + zi * .18); z6 = bodem_z(q + vo * .25 - zi * .18); z7 = bodem_z(q - vo * .21 + zi * .18); z8 = bodem_z(q - vo * .21 - zi * .18); z9 = bodem_z(q + vo * .13); z10 = bodem_z(q - vo * .12)
                    hx = (z1 - z2) / .66; hy = (z3 - z4) / .48; gem = (z0 + z1 + z2 + z3 + z4 + z5 + z6 + z7 + z8) / 9. - hx * .0155; ruw = max(max(max(z1 - gem - hx * .36, z2 - gem + hx * .30), max(z3 - gem - hy * .24, z4 - gem + hy * .24)), max(max(z0 - gem, max(z9 - gem - hx * .13, z10 - gem + hx * .12)), max(max(z5 - gem - hx * .25 - hy * .18, z6 - gem - hx * .25 + hy * .18), max(z7 - gem + hx * .21 - hy * .18, z8 - gem + hx * .21 + hy * .18)))); kost = ruw * 6. + abs(sc) * .30 + kies(k == 5 or k == 6, .06, 0.) + kies(k > 8, .14, 0.) + max(abs(hs) + abs(sc) - gMaat[9] * 1.06, 0.) * kies(abs(sc) > .01, 3., 0.) + abs(gem - (gAP[i].z + gHel.x * -dot(q - gAP[i], draai(kq, V(1., 0., 0.))))) * .9 + max(sqrt(hx * hx + hy * hy) - .42, 0.) * 3. + max(vr - lengte(V(q.x - no.x, q.y - no.y, 0.)), 0.) * 8.
                    if kost < beste - .02: beste = kost; gDP[i] = V(q.x, q.y, gem + ruw * .95); nb = eenheid(V(0., 0., 1.) - vo * hx - zi * hy)
                gDN[i] = eenheid(meng(gDN[i], nb, kies(gMaat[34] < .5 or vers > .5, 1., 1. - exp(-gDt / .05)))); gDY[i] = kies(gMaat[34] < .5 or vers > .5, kh, gDY[i] + hoekrest(kh - gDY[i]) * (1. - exp(-gDt / .07)))
                if gMaat[34] < .5 or vers > .5: gDF[i] = gDP[i]; gDV[i] = V(0., 0., 0.)
                w = gDF[i] - gAP[i]; top = 0.; uit_ = 0.; g3_ = klem(dot(w, vo), -9., 9.); g3_ = w.z / max(abs(g3_), .4) * kies(g3_ > 0., 1., -1.)
                for k in range(7):          # ligt er iets op de route, dan de voet daar overheen
                    sk = (k + 1.) / 8.; q = gAP[i] + w * zwaai(sk, tempo_, zo, zn, gMaat[34]); z0 = max(max(bodem_z(q), bodem_z(q + vo * .30) - g3_ * .30), bodem_z(q - vo * .25) + g3_ * .25); d = z0 - q.z
                    if d > .025 and sk > s: top = max(top, (d + .09) / max(bult(sk), .35))
                    q = q - no; d = dot(q, vo) * .8; d = sqrt(max(vr * vr - d * d, 0.)) - dot(q, kant)
                    if d > 0. and sk > s - .1: uit_ = max(uit_, d / max(bult(sk), .4))          # de baan buigt om de staande poot heen
                gUit[i] = gUit[i] + (min(uit_, .5) - gUit[i]) * (1. - exp(-gDt / .06))
                an = 1. + .15 * g * grof(gTel[i], i + 9); d = lengte(V(w.x, w.y, 0.)); d = max(kies(voor > 0, gMaat[10], gMaat[11]) * an * lin(.45, 1., zacht(d, .1, 1.4)), top); gHo[i] = gHo[i] + (d - gHo[i]) * (1. - exp(-gDt / kies(d > gHo[i], .03, .15)))
            if gMaat[34] > .5: d = lin(14., 40., s); f = 1. / (1. + 2. * d * gDt + d * d * gDt * gDt); gDV[i] = (gDV[i] + (gDP[i] - gDF[i]) * (d * d * gDt)) * f; gDF[i] = gDF[i] + gDV[i] * gDt          # verandert de wens tijdens de zwaai, dan schuift het doel vloeiend op
            else: gDF[i] = gDP[i]
            e = zwaai(s, tempo_, zo, zn, gMaat[34]); q = gAP[i] + (gDF[i] - gAP[i]) * e + draai(om_z(gDY[i]), V(0., kies(i > 1, 1., 0. - 1.) * gUit[i] * bult(s), 0.)); z0 = bodem_z(q); gVP[i] = V(q.x, q.y, max(q.z + gHo[i] * bult(s), z0 + .03 * bult(s) - .002)); gVN[i] = eenheid(meng(gAN[i], gDN[i], zacht(s, .1, .85))); gVY[i] = gAY[i] + hoekrest(gDY[i] - gAY[i]) * zacht(s, .05, .95)
            w = gDF[i] - gAP[i]; g = zacht(lengte(w), .15, 1.3); d = dot(w, draai(kq, V(-1., 0., 0.))); g = g * kies(d > 0., 1., .25); ro = gRl[i] + gMaat[34] * zacht(gVoor, .05, .3) * gMaat[12] * zacht(gSnel, .1, .8) * gMaat[41] / ((1. - gMaat[40]) * ts) * tl * s * (1. - s) * (1. - s) * (1. - s) * (1. - s); gRol[i] = lin(lin(ro, max(kies(voor > 0, gMaat[13], gMaat[14]) * g, .20 * zacht(gHo[i], .02, .12)), zacht(s, 0., gMaat[42])), -gMaat[15] * g * lin(1., zacht(abs(gVoor) * ts * .5, .45, .95) * zacht(gSnel, .1, .8), gMaat[34]), zacht(s, gMaat[43], gMaat[44]))
            if s >= 1.: gLos[i] = 0; gT[i] = 0.; gVP[i] = gDF[i]; gVN[i] = gDN[i]; gVY[i] = gDY[i]
    # ---- belasting: hoe ver in de steun, en de verdeling 58/42 voor en achter
    som = .0001
    for i in range(4):
        t = gT[i]; voor = i % 2; g = kies(gLos[i] > 0, 0., zacht(t, -.03, .16) * (1. - .92 * zacht(t, .84, 1.)) * (1. + .10 * cos((t - .28) * 12.566) * (1. - zacht(uh, .4, .8)))); gLast[i] = g * kies(voor > 0, .58, .42); som = som + gLast[i]
    for i in range(4):
        voor = i % 2; g = gLast[i] / som * (1. + klem(gVz / 9.81, -.4, .5)); gLast[i] = g; d = min(g / kies(voor > 0, .29, .21), 2.2); gDruk[i] = gDruk[i] + (d - gDruk[i]) * (1. - exp(-gDt / kies(d > gDruk[i], .035, .11)))          # 1 = gewoon stilstaan
    # ---- 3 romp
    hv = (gVP[1].z - gHo[1] * bult(gS[1]) * gLos[1] + gVP[3].z - gHo[3] * bult(gS[3]) * gLos[3]) * .5; ha = (gVP[0].z - gHo[0] * bult(gS[0]) * gLos[0] + gVP[2].z - gHo[2] * bult(gS[2]) * gLos[2]) * .5; hl = (gVP[0].z - gHo[0] * bult(gS[0]) * gLos[0] + gVP[1].z - gHo[1] * bult(gS[1]) * gLos[1]) * .5; hr = hv + ha - hl
    so = 0.; sx = 0.; ik = inv(kq)
    for i in range(4): q = draai(ik, gVP[i] - gPlek); so = so + gLast[i] * q.y; sx = sx + gLast[i] * (q.x - gThuis[i].x)
    lo = zacht(gSnel, .04, .5); hel = (hv - ha) / (gMaat[27] - gMaat[28]); scheef = (hr - hl) / .84; am = lin(.016, .005, zacht(uh, .15, .75)) * lo; as_ = .011 * zacht(uh, .55, .95); r4 = gFase * 12.5664
    adem = kies(gLeef > .5, gAdem * 2. - 1., sin(gTijd * 1.15)); rs = sin(gTijd * .31) * .6 + sin(gTijd * .173 + 1.) * .4; rx = sin(gTijd * .22 + 2.) * .5 + sin(gTijd * .127) * .5; stil = 1. - lo
    lijfdoel = V(-gMaat[19] * uh * lo - hel * .10 + .018 * rx * stil + sin(r4 - 5.027) * .014 * lo * kies(gVoor < 0., -1., 1.), so * gMaat[18] * lin(1., .45, zacht(uh, .2, .8)) + sv * gMaat[49] * (1. - zacht(uh, .25, .60)) + .032 * rs * stil, (hv + ha) * .5 + am * cos(r4 - 5.027) + as_ * cos(r4 - 7.54) - lin(gMaat[16], gMaat[17], zacht(uh, .05, .75)) * lo - gZak - abs(gHel.x) * .22 + gHoog)
    if gKlaar < .5: gLijf = lijfdoel; gHel = V(hel, scheef, 0.); gKlaar = 1.
    w2 = kies(gSnel > .5, 110., 60.); a = (lijfdoel - gLijf) * w2; f = 1. / (1. + 2. * .95 * sqrt(w2) * gDt + w2 * gDt * gDt); ov = gLijfV; gLijfV = (gLijfV + a * gDt) * f; gLijf = gLijf + gLijfV * gDt; gVz = gVz + ((gLijfV.z - ov.z) / gDt - gVz) * (1. - exp(-gDt / .05))
    a = (V(hel, scheef, 0.) - gHel) * 40.; f = 1. / (1. + 2. * 1. * 6.32 * gDt + 40. * gDt * gDt); gHelV = (gHelV + a * gDt) * f; gHel = gHel + gHelV * gDt; ph_ = atan_(gHel.x)
    a0 = draai(ik, gVP[0] - gPlek); a2 = draai(ik, gVP[2] - gPlek); v1 = draai(ik, gVP[1] - gPlek); v3 = draai(ik, gVP[3] - gPlek); g = 1. - exp(-gDt / .07)
    bk = V((gDruk[2] - gDruk[0]) * gMaat[24] * lo * .5, 0., klem((a0.x - a2.x) * gMaat[25], -.10, .10)); bo = V((gDruk[3] - gDruk[1]) * gMaat[24] * lo * .4, 0., klem((v1.x - v3.x) * gMaat[25] * .7, -.08, .08)); gBek = gBek + (bk - gBek) * g; gBor = gBor + (bo - gBor) * g
    q0 = kq * om_y(ph_ * .92) * om_x(gHel.y * .55); bx = klem(gDraai * .20, -.07, .07); qb = q0 * om_z(gBek.z - bx) * om_x(gBek.x) * om_y(sin(r4 - 4.2) * .009 * lo); qv = q0 * om_z(gBor.z + bx) * om_x(gBor.x) * om_y(sin(r4 - 4.2) * -.007 * lo + adem * .0025); dq = qv * inv(qb)
    if dq.w < 0.: dq = Q(-dq.x, -dq.y, -dq.z, -dq.w)
    p = V(0., 0., 0.)
    for j in range(6): t = gAand[j]; gRQ[j] = norm(Q(dq.x * t, dq.y * t, dq.z * t, 1. - t + dq.w * t)) * qb; gRP[j] = p; p = p + draai(gRQ[j], gWer[j + 1] - gWer[j])
    c = (gRP[0] + p) * .5; m = V(gPlek.x, gPlek.y, 0.) + draai(kq, V(gLijf.x, gLijf.y, 0.)) + V(0., 0., gLijf.z); t = (gWer[0] + gWer[6]) * .5; c = m + draai(kq, V(t.x, t.y, 0.)) + V(0., 0., t.z) - c
    for j in range(6): gRP[j] = gRP[j] + c
    # nek en kop: de kop blijft rustig ten opzichte van de wereld, loopt iets achter en wijst een bocht vooruit aan
    kn = V(sin(r4 - 3.3) * .020 * lin(1., 1.5, zacht(uh, .3, .9)) * lo + adem * .004 - gHel.x * .35 + gKopX, -gHel.y * .3 - gBor.x * .6, klem(gDraai * .75 + gWensD * .35, -.38, .38) - gBor.z * .8 + gKopZ + .05 * stil * rs); a = (kn - gKop) * 45.; f = 1. / (1. + 2. * .62 * 6.7 * gDt + 45. * gDt * gDt); gKopV = (gKopV + a * gDt) * f; gKop = gKop + gKopV * gDt; p = gRP[5] + draai(gRQ[5], gWer[6] - gWer[5])
    for j in range(3): t = gAand[j + 6]; gRQ[j + 6] = qv * om_z(gKop.z * t) * om_y(gKop.x * t) * om_x(gKop.y * t); gRP[j + 6] = p; p = p + draai(gRQ[j + 6], gWer[j + 7] - gWer[j + 6])
    # ---- 4 poten
    nood = 0.; hb = gRP[0]; hq = gRQ[0]; bb = gRP[5]; bq = gRQ[5]
    for i in range(4):
        voor = i % 2; o = i * 6; vq = om_z(gVY[i]); n = gVN[i]; kw = tussen_vec(V(0., 0., 1.), n) * vq; ref = gThuis[i]; vp = gVP[i]; op = max(gDruk[i] - 1., 0.); op = min(op, 1.) * .0072; vp = vp + n * (gMaat[33] - op + max(1. - gDruk[i], 0.) * .013 * (1. - zacht(gRol[i], .03, .25)))          # de zool van de huid hangt iets onder de vloer; het kussen veert in en bolt op, en de voet beweegt net zoveel mee
        if voor > 0:          # schouderblad: draait mee met de poot en schuift onder belasting iets omhoog langs de ribben
            top = bb + draai(bq, gTop[i] - gWer[5]); w = draai(inv(bq), vp - top); g = klem(-(w.x - (ref.x - gTop[i].x)) * gMaat[22], -gMaat[23], gMaat[23]); g = g + gLos[i] * bult(gS[i]) * .05; sq = bq * om_y(g); top = top + draai(bq, V(0., 0., klem((gDruk[i] - 1.) * .016, -.022, .022))); heup = top + draai(sq, gHeup[i] - gTop[i]); gPP[o] = top; gPQ[o] = sq
        else: heup = hb + draai(hq, gHeup[i] - gWer[0]); gPP[o] = heup; gPQ[o] = hq; sq = hq
        if gLos[i] < 1:          # afrollen volgt uit de stand: hoe verder het lijf voorbij de voet is, hoe meer de hiel los komt
            w = draai(inv(vq), heup - vp); d = -(w.x - (gHeup[i].x - ref.x)); g = zacht(gSnel, .1, .8); r = gMaat[12] * lin(zacht(d, gMaat[31], gMaat[32]), macht(klem((gT[i] - gMaat[40]) / (1. - gMaat[40]), 0., 1.), gMaat[41]) * zacht(d, .05, .32), gMaat[34] * kies(gVoor > -.03, 1., 0.)) * g - gMaat[15] * zacht(-d, .45, .95) * g; gRol[i] = gRol[i] + (r - gRol[i]) * (1. - exp(-gDt / .045))
        r = gRol[i]; lm = gLa[i] + gLb[i]; extra = 0.
        for h in range(4):          # rol de voet verder af zolang de poot niet reikt
            rr = r + extra; rb = klem(rr, 0., gMaat[26]); rt = max(rr - gMaat[26], 0.); rh = max(-rr, 0.); bal = gBal[i] - ref; te = gTeen[i] - ref; hi = gHiel[i] - ref; tq = om_y(-rt) * om_y(rh); b0 = te + draai(om_y(-rt), bal - te); b0 = kies(rh > 0., hi + draai(om_y(rh), bal - hi), b0); mq = tq * om_y(-rb); en = vp + draai(kw, b0 + draai(mq, gEnkel[i] - gBal[i])); w = en - heup; m = lengte(w)
            if m > lm * .991 and h < 3: q = draai(inv(vq), heup - vp); extra = extra + (m - lm * .991) * 2.6 * kies(gMaat[34] > .5, zacht(gHeup[i].x - ref.x - q.x, 0., .20), kies(gHeup[i].x - ref.x - q.x > 0., 1., 0.))
        gRek[i] = m / lm; nood = max(nood, (m - lm * .993) * kies(gLos[i] > 0, lin(.2, 1., zacht(gS[i], .45, .85)), 1.)); g = lm * .950; l = kies(m > g, g + lm * .042 * (1. - exp(-(m - g) / (lm * .042))), m); d = m / l;          # vlak voor gestrekt remt de knie af; het verschil, hooguit 2%, gaat als rek over beide botten
        r = eenheid(w); la = gLa[i] * d; lb = gLb[i] * d; l = m; ca = klem((la * la + l * l - lb * lb) / (2. * la * l), -1., 1.); lq = om_z(gKoers + hoekrest(gVY[i] - gKoers) * .5); pl = draai(sq, draai(ik, draai(lq, gPool[i]))); pl = eenheid(pl - r * dot(pl, r))
        kn = heup + r * (la * ca) + pl * (la * sqrt(max(1. - ca * ca, 0.))); g1 = tussen_vec(eenheid(draai(lq, gKnie[i] - gHeup[i])), eenheid(kn - heup)) * lq; g2 = tussen_vec(eenheid(draai(lq, gEnkel[i] - gKnie[i])), eenheid(en - kn)) * lq; g3 = kw * mq; g4 = kw * tq
        gPP[o + 1] = heup; gPQ[o + 1] = g1; gPP[o + 2] = kn; gPQ[o + 2] = g2; gPP[o + 3] = en; gPQ[o + 3] = g3; gPP[o + 4] = en + draai(g3, gBal[i] - gEnkel[i]) + n * op; gPQ[o + 4] = g4; gPP[o + 5] = en + draai(g3, gKus[i] - gEnkel[i]); gPQ[o + 5] = g3
        d = gDruk[i]; g = kies(d < 1., (1. - d) * .10, -min(d - 1., 1.) * .055); gSC[i] = V(1. - g * .42, 1. + g, 1. - g * .42)          # indrukken en opbollen: het volume blijft ongeveer gelijk
        # hoeken voor de correctievormen en metingen: buiging per gewricht ten opzichte van rust, plus = onderkant naar voren
        w = draai(inv(g1), kn - en); q = gKnie[i] - gEnkel[i]; gHk[i * 4] = tan_(w.x, w.z) - tan_(q.x, q.z); w = draai(inv(g2), draai(g3, V(0., 0., 1.))); gHk[i * 4 + 1] = tan_(w.x, w.z); w = draai(inv(sq), heup - kn); q = gHeup[i] - gKnie[i]; gHk[i * 4 + 2] = tan_(w.x, w.z) - tan_(q.x, q.z); w = draai(g4, V(0., 0., 1.)); w = draai(inv(g3), w); gHk[i * 4 + 3] = tan_(w.x, w.z)
        # spieren, als benadering: strekkers dragen, buigers tillen de poot op
        t = gT[i]; st = kies(gLos[i] > 0, 0., 1.); s = gS[i]; zw = 1. - st; dr = klem(d * .62, 0., 1.); w1 = st * dr * (1. - .5 * zacht(t, .5, .95)); w2_ = st * dr * zacht(t, .35, .8); w3 = zw * (1. - zacht(s, .35, .75)); w4 = zw * zacht(s, .55, .95) + st * dr * (1. - zacht(t, .1, .45)) * .6; g = 1. - exp(-gDt / .07)
        gAct[i * 4] = gAct[i * 4] + (w1 * gSpier - gAct[i * 4]) * g; gAct[i * 4 + 1] = gAct[i * 4 + 1] + (w2_ * gSpier - gAct[i * 4 + 1]) * g; gAct[i * 4 + 2] = gAct[i * 4 + 2] + (w3 * gSpier - gAct[i * 4 + 2]) * g; gAct[i * 4 + 3] = gAct[i * 4 + 3] + (w4 * gSpier - gAct[i * 4 + 3]) * g
    gZak = klem(gZak + klem(nood, 0., .08) * (1. - exp(-gDt / .06)) - gDt * .035, 0., .18)
    # ---- 5 naveren: elk deel is een massa aan een veer; de keten geeft door wat de ouder doet
    for j in range(gNZ):
        k = gZO[j]; pp = kies(k < 100, gRP[min(k, 8)], gZX[min(max(k - 100, 0), j)]); pq = kies(k < 100, gRQ[min(k, 8)], gZR[min(max(k - 100, 0), j)])
        if k < 100: basis = pp + draai(pq, gZP[j] - gWer[min(k, 8)])
        else: basis = gZX[k - 100]
        if gZK[j] > 2: pq = pq * om_x(gStaart)
        elif gZK[j] > 0: pq = pq * om_z(kies(gZK[j] > 1, gOorR, 0. - gOorL))          # oren draaien uit zichzelf naar voren of achteren
        le = lengte(gZT[j] - gZP[j]); r0 = draai(pq, gZT[j] - gZP[j]); rust = basis + eenheid(meng(r0, V(0., 0., -le), gZG[j])) * le; x = gZX[j]; v = gZV[j]; k2 = gZF[j] * gZF[j]          # gZG: hoe sterk de zwaartekracht het deel recht omlaag trekt, los van zijn ouder
        if lengte(x - rust) > .8 or gVeer < .5: x = rust; v = V(0., 0., 0.); gZB[j] = rust
        a = (rust - x) * k2; f = 1. / (1. + 2. * gZD[j] * gZF[j] * gDt + k2 * gDt * gDt); v = (v + a * gDt + (rust - gZB[j]) * (2. * gZD[j] * gZF[j])) * f; gZB[j] = rust; x = x + v * gDt; w = x - rust;          # demping ten opzichte van het lijf, traagheid ten opzichte van de wereld
        m = lengte(w); x = rust + w * kies(m > gZM[j] * le, gZM[j] * le / max(m, 1e-6), 1.); d = lengte(x - basis)
        if j > 0: x = basis + (x - basis) * (le / max(d, 1e-6))          # oren en staart houden hun lengte, de buik mag rekken
        gZX[j] = x; gZV[j] = v; gZR[j] = tussen_vec(eenheid(r0), eenheid(x - basis)) * pq
    return gKlaar, gFase, gLoop, gSnel, gKant, gTijd, gAan, gLijf, gLijfV, gHel, gHelV, gBek, gBor, gZak, gKop, gKopV, gVz


def atan_(x): return x * (1. - x * x * .30)          # voor hellingen tot 30 graden, fout onder 0,3 graad
def tan_(x, z): return kies(x > 0., 1., -1.) * acos(klem(z / max(sqrt(x * x + z * z), 1e-6), -1., 1.))
