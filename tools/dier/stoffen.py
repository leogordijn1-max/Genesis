"""Herbruikbare materialen als nodegroepen: GEN_Huid, GEN_Oogbol, GEN_Vocht (hoornvlies en traanfilm), GEN_Ivoor, GEN_Keratine.

Elke groep heeft instelbare ingangen; de standaardwaarden zijn die van de mammoet. Maten in mm. Het reliëf hangt aan rustcoördinaten, dus het schuift niet bij bewegen.
Benodigde attributen staan per functie beschreven. Ontbreekt een attribuut, dan leest Blender 0 en valt dat onderdeel weg.
"""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "huidstudie"))
from materiaal import Net


def groep(naam, ingangen, bouw, verplaatsing=True):
    """ingangen: (naam, standaard[, min, max]). bouw(N, I) geeft (shader, hoogte in mm of None)."""
    t = bpy.data.node_groups.new(naam, "ShaderNodeTree"); N = Net(t)
    for q in ingangen:
        kleur = isinstance(q[1], tuple); s = t.interface.new_socket(name=q[0], in_out="INPUT", socket_type="NodeSocketColor" if kleur else "NodeSocketFloat"); s.default_value = (*q[1], 1) if kleur else q[1]
        if not kleur: s.min_value, s.max_value = q[2:] if len(q) > 2 else (0, 2)
    t.interface.new_socket(name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    if verplaatsing: t.interface.new_socket(name="Verplaatsing", in_out="OUTPUT", socket_type="NodeSocketVector")
    gi, go = t.nodes.new("NodeGroupInput"), t.nodes.new("NodeGroupOutput"); sh, h = bouw(N, {q[0]: gi.outputs[q[0]] for q in ingangen}); t.links.new(sh, go.inputs[0])
    if verplaatsing: t.links.new(N.knoop("Displacement", Height=N.maal(h, .001), Midlevel=0., Scale=1.), go.inputs[1])
    for i, n in enumerate(t.nodes): n.location = (180 * (i % 24), -260 * (i // 24))
    return t


def stof(naam, g, **waarden):
    """Materiaal met één nodegroep. Waarden overschrijven de standaard van de groep; een spatie schrijf je als _."""
    m = bpy.data.materials.new(naam); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new("ShaderNodeGroup"); n.node_tree = g; n.width = 260; o = t.nodes.new("ShaderNodeOutputMaterial"); o.location = (420, 0); t.links.new(n.outputs[0], o.inputs[0])
    if len(n.outputs) > 1: t.links.new(n.outputs[1], o.inputs["Displacement"]); m.displacement_method = "BOTH"
    for k, v in waarden.items(): n.inputs[k.replace("_", " ")].default_value = (*v, 1) if isinstance(v, tuple) else v
    return m


def klei(N, K, ruw):
    k = N.knoop("Value", instel=dict(name="KLEI", label="KLEI")); return N.meng(k, K, (.36, .36, .36)), N.meng_getal(k, ruw, .62), N.r("SUBTRACT", 1., k)


def eruit(N, naam):
    n = N.knoop("SeparateXYZ", None, i0=N.attr(naam, "Vector")); return [n.outputs[i] for i in range(3)]


def huid(kaart, uv="HuidUV"):
    """Attributen: rust (vector, m) en zes maskervectoren m1..m6, zie MASKERS in bouw.py. kaart: UDIM met hoogte mm, plooidiepte, bolling, litteken."""
    I = [("Kleur donker", (.088, .069, .058)), ("Kleur licht", (.192, .152, .120)), ("Kleur plooi", (.036, .026, .021)), ("Kleur slijtage", (.300, .245, .190)), ("Kleur pigmentverlies", (.36, .215, .165)), ("Kleur stof", (.33, .265, .190)), ("Kleur zool", (.215, .172, .130)),
         ("Plooien", 1.), ("Papillen", 1.), ("Papilmaat mm", 1.45, .3, 6), ("Fijne lijnen", 1.), ("Poriën", 1.), ("Porieafstand mm", 11., 3, 40), ("Vlekken", 1.), ("Sproeten", 1.), ("Pigmentverlies", 1.), ("Slijtage", 1.), ("Stof", 1.), ("Littekens", 1.), ("Ruwheid", .55, 0, 1), ("Doorschijning", 1.)]

    def f(N, I):
        P = N.v("MULTIPLY", N.attr("rust", "Vector"), (1000,) * 3); b = N.knoop("TexImage", None, dict(image=kaart, interpolation="Cubic", extension="EXTEND"), Vector=N.knoop("UVMap", instel=dict(uv_map=uv))); q = N.knoop("SeparateColor", None, Color=b.outputs[0]); H, plooi, bol = (q.outputs[i] for i in range(3)); lit = N.maal(b.outputs[1], I["Littekens"]); H = N.maal(H, I["Plooien"])
        (slurf, oog, kas), (oor, voorh, punt), (lid, boven, traan), (kraag, zool, oksel), (gewr, voet, kop), (rug, buik, nek) = (eruit(N, "m%d" % i) for i in range(1, 7)); lijf = N.r("SUBTRACT", 1., kop); zz = N.knoop("SeparateXYZ", 2, i0=P); zool = N.r("MAXIMUM", zool, N.maal(N.stap(N.plus(zz, N.maal(N.ruis(P, 34, 3), 26.)), 34., 18.), .9)); geenzool = N.r("SUBTRACT", 1., zool)
        # microreliëf van variant C, op het lijf aangevuld met een grover net
        dik = N.r("MAXIMUM", N.r("MAXIMUM", voorh, N.maal(slurf, boven)), N.maal(lijf, .85)); dun = N.r("MAXIMUM", N.r("MAXIMUM", oog, N.maal(oksel, .8)), N.r("MAXIMUM", punt, oor)); X = N.buig(N.buig(P, 18, 3), 4, 1.2); mk = N.r("DIVIDE", 1.45, I["Papilmaat mm"]); XP = N.v("MULTIPLY", X, N.knoop("CombineXYZ", X=mk, Y=mk, Z=mk)); lap = N.stap(N.ruis(P, 38, 3), .36, .64); w = N.meng_getal(N.stap(N.plus(dik, N.maal(lap, .5)), .3, .9), N.wrat(XP, .8), N.wrat(XP, 1.45)); hw = N.maal(N.meng_getal(dik, .12, .21), N.r("SUBTRACT", 1., N.maal(dun, .55)), N.plus(.55, N.maal(lap, .6)), I["Papillen"])
        lijn = N.groef(N.buig(N.rek(N.buig(P, 26, 9), (7.5, 7.5, 3.1), (.35, .8, .3)), 1.4, .45), 7); lijnen = N.maal(lijn, N.stap(N.ruis(P, 52, 3), .38, .62, .05, .30), N.r("SUBTRACT", 1., N.maal(voorh, .6)), I["Fijne lijnen"])
        N2 = N.buig(N.buig(P, 60, 38), 14, 8); net1 = N.groef(N.rek(N2, (15, 24, 36), (.1, 0, .2)), 5); net2 = N.groef(N.rek(N.buig(P, 22, 9), (9, 11, 13), (.4, .2, .1)), 6); waar = N.stap(N.ruis(P, 210, 3), .34, .62, .25, 1.); netm = N.maal(lijf, waar, N.plus(.75, N.maal(gewr, .45), N.maal(voet, .5), N.maal(rug, -.25))); net = N.plus(N.maal(net1, .85), N.maal(net2, .42))
        porie = N.maal(N.stap(N.knoop("TexVoronoi", instel=dict(feature="F1"), Vector=P, Scale=N.r("DIVIDE", 1., I["Porieafstand mm"]), Randomness=1.), .035, .075, 1., 0.), I["Poriën"], geenzool)
        sch = N.groef(N.rek(N.buig(P, 120, 18), (240, 90, 60), (.5, 1.1, .2)), 34); schram = N.maal(N.r("SUBTRACT", 1., sch), N.stap(N.ruis(P, 60, 2), .60, .70), I["Littekens"])
        Z = N.buig(N.buig(P, 70, 34), 20, 7); zgr = N.groef(N.rek(Z, (34, 46, 60)), 7); zfijn = N.groef(N.rek(N.buig(P, 16, 6), (11, 13, 20)), 6); zh = N.plus(N.maal(zgr, 3.6), N.maal(zfijn, .55), N.maal(N.ruis(P, 60, 3), 3.), N.maal(N.ruis(P, 2.2, 3), .25))
        H = N.maal(N.plus(H, N.maal(net, netm, I["Fijne lijnen"]), N.maal(w, hw, N.r("SUBTRACT", 1., N.maal(lit, .8))), lijnen, N.maal(porie, -.22), N.maal(schram, -.25)), geenzool); H = N.plus(H, N.maal(zh, zool)); netp = N.maal(N.r("SUBTRACT", 1., N.r("MINIMUM", net1, N.plus(.35, N.maal(net2, .65)))), netm)
        # pigment: groot verloop, middelgrote vlekken, sproeten
        groot = N.stap(N.ruis(N.buig(P, 300, 160), 520, 3), .34, .66); mid = N.stap(N.ruis(N.buig(P, 70, 60), 120, 6, ruw=.6), .36, .66); klein = N.stap(N.ruis(N.buig(P, 14, 8), 21, 5, ruw=.62), .36, .66); vlek = N.meng_getal(kop, N.plus(N.maal(groot, .48), N.maal(mid, .22), N.maal(klein, .30)), N.plus(N.maal(groot, .20), N.maal(mid, .52), N.maal(klein, .28))); vlek = N.plus(.5, N.maal(N.r("SUBTRACT", vlek, .5), I["Vlekken"])); K = N.meng(vlek, I["Kleur donker"], I["Kleur licht"])
        K = N.meng(N.maal(voorh, .40), K, (.120, .088, .066)); K = N.meng(N.maal(oog, .5), K, (.098, .078, .068)); K = N.meng(N.maal(N.r("MAXIMUM", oksel, N.maal(buik, .6)), .42), K, (.100, .072, .058)); K = N.meng(N.maal(voet, .45), K, (.105, .085, .070))
        sp = N.knoop("TexVoronoi", None, dict(feature="F1"), Vector=N.buig(P, 9, 4), Scale=1 / 17, Randomness=1.); ds = N.knoop("SeparateColor", 0, Color=sp.outputs["Color"]); sproet = N.maal(N.r("SUBTRACT", 1., N.stap(sp.outputs["Distance"], N.maal(ds, .08), N.plus(.05, N.maal(ds, .24)))), N.stap(N.ruis(P, 260, 4), .42, .66), I["Sproeten"]); K = N.meng(N.maal(sproet, .42), K, (.060, .043, .034))
        roze = N.maal(N.plus(.10, N.maal(kop, .90)), N.stap(N.plus(N.maal(punt, .22), N.maal(kas, .08), N.maal(oor, .07), N.maal(kraag, .10), N.ruis(N.buig(P, 22, 20), 34, 6, ruw=.68)), .62, .80), .62, I["Pigmentverlies"]); K = N.meng(roze, K, I["Kleur pigmentverlies"])
        rugv = N.stap(bol, .1, .9); diepte = N.stap(bol, -.15, -1.7); K = N.meng(N.maal(rugv, N.stap(N.ruis(P, 55, 5), .35, .7, .15, .62), I["Slijtage"]), K, I["Kleur slijtage"]); eelt = N.maal(gewr, N.stap(N.ruis(N.buig(P, 40, 20), 85, 5), .48, .68), I["Slijtage"]); K = N.meng(N.maal(eelt, .42), K, (.27, .225, .185))
        K = N.meng(N.maal(N.r("SUBTRACT", 1., w), .28), K, (.06, .046, .038)); K = N.meng(N.r("MAXIMUM", N.maal(plooi, .70), N.maal(diepte, .66)), K, I["Kleur plooi"]); K = N.meng(N.maal(netp, .42), K, I["Kleur plooi"])
        # stof blijft liggen op wat omhoog wijst en trekt vanaf de voet omhoog
        nz = N.knoop("SeparateXYZ", 2, i0=N.knoop("NewGeometry", 1)); hz = N.knoop("SeparateXYZ", 2, i0=P); st = N.maal(N.plus(N.maal(N.stap(nz, .25, .95), .42), N.maal(N.stap(hz, 620, 20), .50)), N.stap(N.ruis(N.buig(P, 90, 60), 150, 6, ruw=.62), .30, .70, .15, 1.), N.r("SUBTRACT", 1., N.maal(kop, .55)), I["Stof"], geenzool); K = N.meng(st, K, I["Kleur stof"])
        K = N.meng(N.maal(schram, .28), K, (.25, .19, .155)); K = N.meng(N.maal(lit, .42), K, (.265, .185, .150)); K = N.meng(N.maal(porie, .7), K, (.03, .022, .018)); K = N.meng(N.stap(lid, .5, .95, 0, .85), K, (.030, .022, .019)); K = N.meng(N.maal(traan, N.stap(N.ruis(P, 12, 3), .3, .6, .35, .9)), K, (.034, .024, .019)); K = N.meng(N.maal(N.stap(kraag, .55, 1.), .55), K, (.055, .036, .028))
        zk = N.meng(N.stap(N.ruis(N.buig(P, 40, 30), 70, 5), .35, .65), I["Kleur zool"], (.13, .098, .072)); zk = N.meng(N.maal(N.r("SUBTRACT", 1., zgr), .85), zk, (.045, .032, .022)); K = N.meng(zool, K, zk)
        ruw = N.plus(I["Ruwheid"], N.maal(N.ruis(P, 11, 5, ruw=.65), .20), N.maal(plooi, .14), N.maal(rugv, -.05), N.maal(punt, -.08), N.maal(N.stap(lid, .5, 1), -.32), N.maal(traan, -.26), N.maal(st, .22), N.maal(eelt, -.09), N.maal(lit, -.14), N.maal(N.stap(kraag, .7, 1.), -.12), N.maal(zool, .10)); sss = N.maal(N.plus(.03, N.maal(roze, .16), N.maal(dun, .07), N.maal(lit, .08)), geenzool, I["Doorschijning"])
        K, ruw, nk = klei(N, K, ruw); return N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, IOR=1.45, Specular_IOR_Level=.42, Subsurface_Weight=N.maal(sss, nk), Subsurface_Scale=.0035, Subsurface_Radius=(1, .38, .22)), H
    return groep("GEN_Huid", I, f)


def oogbol():
    """Objectruimte van het oog: +Z is de kijkrichting, maten in m. De iris ligt als kom achter het hoornvlies."""
    I = [("Iris straal mm", 17.5, 2, 60), ("Pupil straal mm", 5.2, .5, 40), ("Iris donker", (.012, .0052, .0026)), ("Iris midden", (.034, .0135, .0054)), ("Iris licht", (.088, .038, .0135)), ("Vezels", 1.), ("Oogwit", (.175, .115, .082)), ("Rand pigment", (.030, .017, .012)), ("Aders", 1.), ("Zaad", 0., 0, 100)]

    def f(N, I):
        P = N.v("MULTIPLY", N.knoop("TexCoord", 3), (1000,) * 3); s = N.knoop("SeparateXYZ", None, i0=P); x, y = s.outputs[0], s.outputs[1]; r = N.r("SQRT", N.plus(N.maal(x, x), N.maal(y, y), 1e-4)); ux, uy = N.r("DIVIDE", x, r), N.r("DIVIDE", y, r); t = N.r("DIVIDE", N.r("SUBTRACT", r, I["Pupil straal mm"]), N.r("SUBTRACT", I["Iris straal mm"], I["Pupil straal mm"]))
        straal = lambda k, l: N.v("ADD", N.knoop("CombineXYZ", X=N.maal(ux, k), Y=N.maal(uy, k), Z=N.r("DIVIDE", r, l)), N.knoop("CombineXYZ", X=I["Zaad"], Y=I["Zaad"], Z=0.))
        v1 = N.ruis(N.buig(straal(9., 14.), 1.6, .5), 1., 5, ruw=.62); v2 = N.ruis(N.buig(straal(30., 9.), 2.5, 1.1), 1., 4, ruw=.6); vez = N.stap(N.plus(N.maal(v1, .55), N.maal(v2, .45)), .36, .64); vez = N.plus(.5, N.maal(N.r("SUBTRACT", vez, .5), I["Vezels"]))
        kraagje = N.r("EXPONENT", N.maal(N.r("POWER", N.r("DIVIDE", N.r("SUBTRACT", N.plus(t, N.maal(N.r("SUBTRACT", v1, .5), .28)), .30), .13), 2.), -1.)); licht = N.plus(N.maal(vez, .62), N.maal(kraagje, .30), N.maal(N.stap(t, .25, .95), -.22)); K = N.meng(N.stap(licht, .05, .48), I["Iris donker"], I["Iris midden"]); K = N.meng(N.stap(licht, .42, .92, 0, .85), K, I["Iris licht"]); K = N.meng(N.stap(N.ruis(N.buig(P, 3, 2), 3.4, 4), .56, .72, 0, .6), K, I["Iris donker"]); K = N.meng(N.stap(t, .72, 1.02, 0, .92), K, I["Rand pigment"]); K = N.meng(N.stap(t, .06, -.02), K, (.0012, .0010, .0010))
        ad = N.r("SUBTRACT", 1., N.groef(N.buig(N.rek(N.buig(P, 7, 5), (3.4, 3.4, 3.4)), .6, .5), 26)); wit = N.meng(N.maal(ad, N.stap(N.ruis(P, 6, 3), .40, .65), .55, I["Aders"]), I["Oogwit"], (.20, .045, .030)); wit = N.meng(N.stap(N.plus(t, N.maal(N.r("SUBTRACT", N.ruis(P, 4, 4), .5), .6)), 1.95, 1.10), wit, I["Rand pigment"]); K = N.meng(N.stap(t, .97, 1.10), K, wit)
        K, ruw, nk = klei(N, K, .42); bult = N.knoop("Bump", Strength=.55, Distance=.00035, Height=N.maal(vez, N.stap(t, 1.05, .9))); return N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, Specular_IOR_Level=.25, Normal=bult, Coat_Weight=N.stap(t, 1.05, 1.25), Coat_Roughness=.05, Coat_IOR=1.34), None
    return groep("GEN_Oogbol", I, f, False)


def vocht():
    """Hoornvlies en traanfilm: één brekend oppervlak. Schaduwstralen gaan er recht doorheen, anders blijft de iris zwart."""
    I = [("Brekingsindex", 1.376, 1, 2), ("Ruwheid", .006, 0, 1), ("Onregelmatig", 1.)]

    def f(N, I):
        P = N.v("MULTIPLY", N.knoop("TexCoord", 3), (1000,) * 3); n = N.knoop("Bump", Strength=N.maal(I["Onregelmatig"], .10), Distance=.0002, Height=N.ruis(P, 5, 2)); g = N.knoop("BsdfGlass", Color=(1, 1, 1, 1), Roughness=I["Ruwheid"], IOR=I["Brekingsindex"], Normal=n); return N.knoop("MixShader", i0=N.knoop("LightPath", "Is Shadow Ray"), i1=g, i2=N.knoop("BsdfTransparent")), None
    return groep("GEN_Vocht", I, f, False)


def vochtstof(naam, g, **w):
    """In de materiaalweergave (Eevee) een eenvoudige glans, want breking werkt daar anders."""
    m = stof(naam, g, **w); t = m.node_tree; next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").target = "CYCLES"; N = Net(t); o = N.knoop("OutputMaterial", None, dict(target="EEVEE"), Surface=N.knoop("MixShader", i0=N.knoop("Fresnel", IOR=1.376), i1=N.knoop("BsdfTransparent"), i2=N.knoop("BsdfGlossy", Roughness=.03))); o.location = (420, -400); m.surface_render_method = "BLENDED"; m.use_transparent_shadow = True; return m


def ivoor():
    """Attributen: tandco (vector, mm: rond, rond, lengte vanaf de basis), tandm (vector: vochtrand, slijtvlak, deel van de lengte 0..1)."""
    I = [("Kleur", (.475, .375, .245)), ("Kleur licht", (.590, .500, .360)), ("Kleur basis", (.205, .138, .078)), ("Kleur barst", (.090, .050, .026)), ("Basisverkleuring mm", 420., 0, 3000), ("Lengtestructuur", 1.), ("Barstjes", 1.), ("Krassen", 1.), ("Schilfers", 1.), ("Polijsting", 1.), ("Ruwheid", .40, 0, 1), ("Doorschijning", .12, 0, 1), ("Vezel", 1., 0, 1), ("Puntslijtage", 1., 0, 1), ("Verwering", 0., 0, 1)]      # Vezel lager = minder houtnerf

    def f(N, I):
        P = N.attr("tandco", "Vector"); L = N.knoop("SeparateXYZ", 2, i0=P); vochtr, slijt, deel = eruit(N, "tandm"); W = N.buig(P, 160, 26); lang = N.ruis(N.rek(W, (5.5, 5.5, 210)), 1., 5, ruw=.6); lang2 = N.ruis(N.rek(W, (1.5, 1.5, 85)), 1., 4, ruw=.6); band = N.ruis(N.rek(N.buig(P, 60, 12), (260, 260, 34)), 1., 3)      # groeibanden rondom
        vz = lambda x: N.plus(.5, N.maal(N.r("SUBTRACT", x, .5), I["Vezel"])); lang, lang2 = vz(lang), vz(lang2)
        glans = N.maal(N.r("MAXIMUM", N.stap(deel, .62, .93), slijt), I["Polijsting"]); K = N.meng(N.stap(N.plus(N.maal(N.ruis(W, 130, 5), .6), N.maal(lang, .4)), .36, .64), I["Kleur"], I["Kleur licht"]); K = N.meng(N.maal(N.stap(band, .42, .68), .20), K, (.40, .285, .165)); K = N.meng(N.maal(N.stap(lang2, .50, .68), N.stap(deel, .25, .02, .34, .75), I["Lengtestructuur"]), K, (.36, .25, .14)); K = N.meng(N.maal(glans, .45), K, (.70, .625, .490))
        rand = N.plus(L, N.maal(N.r("SUBTRACT", N.ruis(N.rek(W, (13, 13, 230)), 1., 6, ruw=.65), .5), 620., I["Vezel"]), N.maal(N.r("SUBTRACT", N.ruis(P, 75, 5), .5), 420., N.r("SUBTRACT", 1., I["Vezel"]))); K = N.meng(N.stap(rand, N.maal(I["Basisverkleuring mm"], 1.25), N.maal(I["Basisverkleuring mm"], .30), 0., .90), K, I["Kleur basis"])
        ba = N.groef(N.rek(N.buig(P, 46, 3), (17, 17, 1100), (.02, .01, 0)), 42); barst = N.maal(N.r("SUBTRACT", 1., ba), N.stap(N.ruis(N.rek(P, (45, 45, 210)), 1., 3), .52, .66), N.r("SUBTRACT", 1., N.maal(glans, .75)), I["Barstjes"])
        kr1 = N.groef(N.rek(N.buig(P, 70, 6), (34, 34, 70), (.9, .5, .3)), 95); kr2 = N.groef(N.rek(N.buig(P, 50, 5), (22, 22, 60), (-.7, .8, .1)), 80); kras = N.maal(N.plus(N.maal(N.r("SUBTRACT", 1., kr1), N.stap(N.ruis(P, 60, 2), .52, .64)), N.maal(N.r("SUBTRACT", 1., kr2), N.stap(N.ruis(P, 45, 2), .56, .66))), N.stap(deel, .12, .4, .25, 1.), I["Krassen"])
        vs = N.knoop("TexVoronoi", None, dict(feature="F1"), Vector=N.buig(P, 16, 11), Scale=1 / 95, Randomness=1.); vk = N.knoop("SeparateColor", 0, Color=vs.outputs["Color"]); sch = N.maal(N.stap(vs.outputs["Distance"], N.maal(vk, .20), N.maal(vk, .13)), N.stap(vk, .55, .62), I["Schilfers"]); punt = N.maal(N.stap(deel, .955, 1.), N.ruis(P, 17, 3), I["Schilfers"], I["Puntslijtage"])
        K = N.meng(N.maal(barst, .60), K, I["Kleur barst"]); K = N.meng(N.maal(kras, .38), K, (.30, .205, .120)); K = N.meng(N.maal(sch, .40), K, (.44, .325, .200)); K = N.meng(N.maal(N.stap(N.plus(vochtr, N.maal(N.r("SUBTRACT", N.ruis(N.rek(P, (9, 9, 26)), 1., 4), .5), .9)), .18, .80), .86), K, (.060, .034, .020))
        ve = I["Verwering"]; vlek = N.maal(N.stap(N.ruis(N.rek(W, (120, 120, 330)), 1., 5, ruw=.62), .43, .60), ve); nerf = N.maal(N.stap(N.ruis(N.rek(W, (3.2, 3.2, 170)), 1., 5, ruw=.65), .50, .64), N.stap(N.ruis(W, 210, 3), .36, .56), ve); stip = N.maal(N.stap(N.ruis(P, 9, 4, ruw=.7), .56, .68), N.stap(N.ruis(W, 90, 3), .46, .58), ve)      # vlekken, vuil in de lengtenerf, putjes
        K = N.meng(N.maal(vlek, .72), K, (.370, .235, .105)); K = N.meng(N.maal(nerf, .42), K, (.215, .125, .055)); K = N.meng(N.maal(stip, .65), K, (.190, .115, .058))
        ruwb = N.stap(deel, .24, .02, 1., 2.6); H = N.plus(N.maal(lang, .75, ruwb, I["Lengtestructuur"], N.r("SUBTRACT", 1., N.maal(glans, .8))), N.maal(lang2, .26, ruwb, I["Lengtestructuur"], N.r("SUBTRACT", 1., N.maal(glans, .85))), N.maal(N.ruis(P, 120, 3), 2.6), N.maal(band, .5), N.maal(barst, -.35), N.maal(kras, -.14), N.maal(sch, N.plus(-1.3, N.maal(N.ruis(P, 6, 3), .8))), N.maal(punt, -7.), N.maal(stip, -.30), N.maal(nerf, -.12)); H = N.maal(H, N.r("SUBTRACT", 1., N.maal(N.stap(deel, .90, .998), N.r("SUBTRACT", 1., I["Puntslijtage"]))))      # aan een dunne punt duwt reliëf de vorm uit elkaar
        ruw = N.plus(I["Ruwheid"], N.maal(N.ruis(P, 24, 5), .16), N.maal(glans, -.17), N.maal(sch, .18), N.maal(kras, .10), N.maal(barst, .15), N.maal(N.stap(deel, .3, 0.), .08), N.maal(vlek, .10), N.maal(stip, .15), N.maal(vochtr, -.12))
        K, ruw, nk = klei(N, K, ruw); return N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, IOR=1.54, Specular_IOR_Level=.5, Subsurface_Weight=N.maal(I["Doorschijning"], nk), Subsurface_Scale=.004, Subsurface_Radius=(1, .72, .42)), H
    return groep("GEN_Ivoor", I, f)


def keratine():
    """Attributen: nagelco (vector, mm: dwars, diep, afstand vanaf de nagelriem), nagelm (vector: vuilrand, 0 bij de riem tot 1 op de grond, toeval per nagel)."""
    I = [("Kleur", (.165, .125, .090)), ("Kleur licht", (.275, .218, .158)), ("Kleur donker", (.060, .043, .032)), ("Kleur vuil", (.075, .052, .034)), ("Kleur stof", (.33, .265, .190)), ("Groeiranden", 1.), ("Randafstand mm", 10., 1, 40), ("Lengtegroeven", 1.), ("Slijtage", 1.), ("Vuil", 1.), ("Stof", 1.), ("Ruwheid", .46, 0, 1)]

    def f(N, I):
        P0 = N.attr("nagelco", "Vector"); vuil, laag, tv = eruit(N, "nagelm"); P = N.v("ADD", P0, N.knoop("CombineXYZ", X=N.maal(tv, 913.), Y=N.maal(tv, 377.), Z=N.maal(tv, 641.))); h = N.knoop("SeparateXYZ", 2, i0=P0); hg = N.plus(h, N.maal(N.ruis(N.rek(P, (46, 46, 24)), 1., 4), 34.)); fase = N.r("DIVIDE", hg, N.maal(I["Randafstand mm"], N.plus(.8, N.maal(tv, .45)))); golf = N.r("POWER", N.plus(.5, N.maal(N.r("SINE", N.maal(fase, 6.283)), .5)), 2.); golf2 = N.plus(.5, N.maal(N.r("SINE", N.maal(fase, 17.9)), .5)); gm = N.maal(I["Groeiranden"], N.stap(N.ruis(P, 38, 2), .3, .7, .35, 1.))
        streep = N.ruis(N.rek(N.buig(P, 30, 4), (1.7, 5, 42)), 1., 4, ruw=.62); br = N.groef(N.rek(N.buig(P, 16, 4), (12, 20, 70)), 26); barst = N.maal(N.r("SUBTRACT", 1., br), N.stap(laag, .30, .95), N.stap(N.ruis(P, 26, 2), .42, .6), I["Slijtage"]); af = N.maal(N.stap(N.plus(laag, N.maal(N.r("SUBTRACT", N.ruis(P, 17, 4), .5), .55)), .74, 1.02), I["Slijtage"])
        K = N.meng(N.stap(N.plus(N.maal(N.ruis(N.buig(P, 26, 14), 34, 5), .7), N.maal(streep, .3)), .35, .65), I["Kleur"], I["Kleur licht"]); K = N.meng(N.maal(N.stap(tv, .2, 1.), .40), K, I["Kleur donker"]); K = N.meng(N.maal(N.stap(N.ruis(N.rek(P, (9, 14, 60)), 1., 4), .54, .72), .45), K, I["Kleur donker"]); K = N.meng(N.maal(golf, gm, .22), K, I["Kleur licht"]); K = N.meng(N.maal(af, .5), K, (.36, .30, .225))
        groefv = N.maal(N.plus(N.maal(N.r("SUBTRACT", 1., golf), gm, .32), N.maal(N.stap(streep, .48, .32), .40), barst), I["Vuil"]); K = N.meng(groefv, K, I["Kleur vuil"]); K = N.meng(N.maal(vuil, .88, I["Vuil"]), K, I["Kleur vuil"]); st = N.maal(N.stap(N.ruis(N.buig(P, 40, 25), 48, 6, ruw=.65), .38, .68), N.plus(.12, N.maal(laag, .30)), I["Stof"]); K = N.meng(st, K, I["Kleur stof"])
        H = N.plus(N.maal(golf, gm, .42), N.maal(golf2, gm, .10), N.maal(streep, .55, I["Lengtegroeven"]), N.maal(N.ruis(P, 24, 3), 1.5), N.maal(barst, -.7), N.maal(af, N.plus(-2.4, N.maal(N.ruis(P, 5, 4), 1.8)))); ruw = N.plus(I["Ruwheid"], N.maal(N.ruis(P, 9, 4), .18), N.maal(st, .30), N.maal(af, .16), N.maal(vuil, .22)); K, ruw, nk = klei(N, K, ruw)
        return N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, IOR=1.54, Specular_IOR_Level=.45, Subsurface_Weight=N.maal(.05, nk), Subsurface_Scale=.002), H
    return groep("GEN_Keratine", I, f)
