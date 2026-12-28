"""De drie huidmaterialen. Alle hoogten staan in millimeter en alle patronen hangen aan de rusthouding (attribuut 'rust'), dus ze schuiven niet mee over de huid."""
import bpy


class Net:
    """Kleine hulp om knopen kort op te schrijven. Een getal, een kleur of een uitgang mag overal als invoer."""
    def __init__(s, t): s.t = t
    def knoop(s, soort, uit=0, instel=None, **inv):
        n = s.t.nodes.new("ShaderNode" + soort)
        for k, v in (instel or {}).items(): setattr(n, k, v)
        for k, v in inv.items():
            i = n.inputs[int(k[1:])] if k[0] == "i" and k[1:].isdigit() else n.inputs[k.replace("_", " ")]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            else: i.default_value = v
        return n.outputs[uit] if uit is not None else n
    def r(s, op, *a, klem=False): return s.knoop("Math", instel=dict(operation=op, use_clamp=klem), **{"i%d" % i: v for i, v in enumerate(a)})
    def plus(s, *a):
        x = a[0]
        for y in a[1:]: x = s.r("ADD", x, y)
        return x
    def maal(s, *a):
        x = a[0]
        for y in a[1:]: x = s.r("MULTIPLY", x, y)
        return x
    def v(s, op, a, b): return s.knoop("VectorMath", instel=dict(operation=op), i0=a, i1=b)
    def attr(s, naam, uit="Fac"): return s.knoop("Attribute", uit, dict(attribute_name=naam))
    def stap(s, x, a, b, c=0., d=1.): return s.knoop("MapRange", instel=dict(interpolation_type="SMOOTHSTEP"), Value=x, From_Min=a, From_Max=b, To_Min=c, To_Max=d)
    def meng(s, f, a, b): n = s.knoop("Mix", None, dict(data_type="RGBA", clamp_factor=True), i0=f); [s.t.links.new(v, n.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", (*v, 1)) for i, v in ((6, a), (7, b))]; return n.outputs[2]
    def ruis(s, P, mm, detail=3., kleur=False, ruw=.5): return s.knoop("TexNoise", 1 if kleur else 0, Vector=P, Scale=1 / mm, Detail=detail, Roughness=ruw)
    def buig(s, P, mm, sterk, detail=2.): return s.v("ADD", P, s.v("MULTIPLY", s.v("SUBTRACT", s.ruis(P, mm, detail, True), (.5, .5, .5)), (sterk,) * 3))      # domain warping
    def rek(s, P, maat, hoek=(0, 0, 0)): return s.knoop("Mapping", instel=dict(vector_type="TEXTURE"), Vector=P, Rotation=hoek, Scale=maat)
    def groef(s, P, k=6., rond=0.): return s.r("SUBTRACT", 1., s.r("EXPONENT", s.maal(s.knoop("TexVoronoi", instel=dict(feature="DISTANCE_TO_EDGE"), Vector=P, Scale=1., Randomness=1.), -k)))      # 0 in de plooi, 1 op het kussen
    def wrat(s, P, mm):
        """Huidwratjes: bolle knobbeltjes met een zacht dal ertussen, elk met een eigen hoogte."""
        n = s.knoop("TexVoronoi", None, dict(feature="F1"), Vector=P, Scale=1 / mm, Randomness=.8); d = n.outputs["Distance"]; h = s.knoop("SeparateColor", 0, Color=n.outputs["Color"]); return s.maal(s.r("SUBTRACT", 1., s.r("MULTIPLY", s.r("POWER", d, 2.), 1.9), klem=True), s.plus(.65, s.maal(h, .5)))


def bouw(variant, kaart=None):
    m = bpy.data.materials.new("huid_" + variant); m.use_nodes = True; m.displacement_method = "BOTH"; t = m.node_tree; t.nodes.clear(); N = Net(t); P = N.v("MULTIPLY", N.attr("rust", "Vector"), (1000,) * 3); sss = 0.
    if kaart:
        b = N.knoop("TexImage", None, dict(image=kaart, interpolation="Cubic", extension="EXTEND"), Vector=N.knoop("UVMap", instel=dict(uv_map="KopUV"))); q = N.knoop("SeparateColor", None, Color=b.outputs[0]); op = N.attr("opkaart"); H, plooi, bol = (N.maal(q.outputs[i], op) for i in range(3)); G = {k: N.attr(k) for k in ("slurf", "oog", "kas", "oor", "voorhoofd", "punt", "lidrand", "hals", "boven", "traan")}; N2 = N.buig(N.buig(P, 60, 38), 14, 8); overgang = N.maal(G["hals"], N.plus(N.maal(N.groef(N.rek(N2, (17, 42, 42)), 4.5), 1.3), N.maal(N.groef(N.rek(N2, (24, 24, 7), (.4, .2, .1)), 5), .6)))      # hals en romp: buiten de huidkaart
    if variant == "A":
        W = N.buig(N.buig(N.buig(P, 95, 60), 26, 17), 8, 4.5); sterk = N.stap(N.ruis(P, 130, 2), .32, .66, .08, 1.); g1 = N.groef(N.rek(W, (56, 56, 13)), 3.2); g2 = N.groef(N.rek(W, (27, 27, 6.5), (.45, .3, .2)), 3.4); g3 = N.groef(N.buig(N.rek(P, (5.5, 5.5, 3.4), (.3, .9, .4)), 1.5, .5), 6)
        H = N.plus(N.maal(g1, sterk, 1.6), N.maal(g2, N.stap(N.ruis(P, 60, 2), .35, .7, .2, 1.), .9), N.maal(g3, .09), N.maal(N.wrat(N.buig(P, 3, 1.), 1.1), .13), N.maal(N.ruis(P, 26, 4), 1.2))
        plooi = N.r("SUBTRACT", 1., N.maal(N.r("POWER", g1, .5), N.plus(.55, N.maal(g2, .45)))); vlek = N.stap(N.ruis(N.buig(P, 60, 50), 95, 5, ruw=.62), .38, .66)
        K = N.meng(vlek, (.138, .108, .088), (.190, .152, .122)); K = N.meng(N.maal(plooi, N.plus(.25, N.maal(sterk, .5))), K, (.050, .038, .031)); ruw = N.plus(.50, N.maal(N.ruis(P, 9, 5, ruw=.65), .28), N.maal(plooi, .12))
    if variant == "B":
        dik = N.r("MAXIMUM", G["voorhoofd"], N.maal(G["slurf"], G["boven"])); dun = N.r("MAXIMUM", G["oog"], N.r("MAXIMUM", G["punt"], G["oor"])); X = N.buig(P, 4, 1.2); fijn, grof = N.wrat(X, .85), N.wrat(X, 1.5); w = N.meng_getal(N.stap(dik, .2, .8), fijn, grof); hw = N.meng_getal(dik, .11, .2); hw = N.maal(hw, N.r("SUBTRACT", 1., N.maal(dun, .55)))
        H = N.plus(H, overgang, N.maal(w, hw)); K = N.meng(N.stap(N.ruis(P, 110, 4), .35, .65), (.145, .114, .092), (.185, .148, .120)); K = N.meng(N.maal(plooi, .75), K, (.055, .042, .034)); K = N.meng(N.stap(G["lidrand"], .55, .95, 0, .8), K, (.035, .026, .022)); ruw = N.plus(.58, N.maal(N.ruis(P, 14, 4), .14))
    if variant == "C":
        dik = N.r("MAXIMUM", G["voorhoofd"], N.maal(G["slurf"], G["boven"])); dun = N.r("MAXIMUM", G["oog"], N.r("MAXIMUM", G["punt"], G["oor"])); X = N.buig(N.buig(P, 18, 3), 4, 1.2); fijn, grof = N.wrat(X, .8), N.wrat(X, 1.45); lap = N.stap(N.ruis(P, 38, 3), .36, .64); w = N.meng_getal(N.stap(N.plus(dik, N.maal(lap, .5)), .3, .9), fijn, grof); hw = N.maal(N.meng_getal(dik, .12, .21), N.r("SUBTRACT", 1., N.maal(dun, .55)), N.plus(.55, N.maal(lap, .6)))
        lijn = N.groef(N.buig(N.rek(N.buig(P, 26, 9), (7.5, 7.5, 3.1), (.35, .8, .3)), 1.4, .45), 7); lijnen = N.maal(lijn, N.stap(N.ruis(P, 52, 3), .38, .62, .05, .30), N.r("SUBTRACT", 1., N.maal(G["voorhoofd"], .6)))
        haar = N.knoop("TexVoronoi", instel=dict(feature="F1"), Vector=P, Scale=1 / 11, Randomness=1.); porie = N.stap(haar, .035, .075, 1., 0.)      # verspreide haarzakjes, 11 mm uit elkaar
        litt = N.groef(N.rek(N.buig(P, 120, 18), (240, 90, 60), (.5, 1.1, .2)), 34); litteken = N.maal(N.r("SUBTRACT", 1., litt), N.stap(N.ruis(P, 60, 2), .60, .70))      # enkele oude schrammen
        H = N.plus(H, overgang, N.maal(w, hw), lijnen, N.maal(porie, -.22), N.maal(litteken, -.25)); diepte = N.stap(bol, -.15, -1.7); rug = N.stap(bol, .1, .9)
        vlek = N.stap(N.ruis(N.buig(P, 70, 60), 120, 6, ruw=.6), .36, .66); K = N.meng(vlek, (.118, .093, .077), (.198, .157, .125)); K = N.meng(N.maal(G["voorhoofd"], .45), K, (.120, .088, .066)); K = N.meng(N.maal(G["oog"], .5), K, (.098, .078, .068))
        roze = N.maal(N.r("SUBTRACT", 1., N.maal(G["hals"], .85)), N.stap(N.plus(N.maal(G["punt"], .30), N.maal(G["kas"], .10), N.maal(G["oor"], .12), N.ruis(N.buig(P, 22, 20), 34, 6, ruw=.68)), .62, .78), .7); K = N.meng(roze, K, (.36, .215, .165))      # pigmentverlies, zoals bij de Aziatische olifant
        K = N.meng(N.maal(rug, N.stap(N.ruis(P, 55, 5), .35, .7, .15, .62)), K, (.300, .245, .190)); K = N.meng(N.maal(N.r("SUBTRACT", 1., w), .28), K, (.06, .046, .038)); K = N.meng(N.r("MAXIMUM", N.maal(plooi, .70), N.maal(diepte, .66)), K, (.040, .029, .023)); K = N.meng(N.maal(litteken, .28), K, (.25, .19, .155)); K = N.meng(N.maal(porie, .7), K, (.03, .022, .018)); K = N.meng(N.stap(G["lidrand"], .5, .95, 0, .85), K, (.030, .022, .019)); K = N.meng(N.maal(G["traan"], N.stap(N.ruis(P, 12, 3), .3, .6, .35, .9)), K, (.034, .024, .019))
        ruw = N.plus(.55, N.maal(N.ruis(P, 11, 5, ruw=.65), .20), N.maal(plooi, .14), N.maal(rug, -.05), N.maal(G["punt"], -.08), N.maal(N.stap(G["lidrand"], .5, 1), -.32), N.maal(G["traan"], -.26)); sss = N.plus(.03, N.maal(roze, .16), N.maal(dun, .07))
    klei = N.knoop("Value", instel=dict(name="KLEI", label="KLEI")); K = N.meng(klei, K, (.36, .36, .36)); ruw = N.meng_getal(klei, ruw, .62)
    inv = dict(Base_Color=K, Roughness=ruw, IOR=1.45, Specular_IOR_Level=.42)
    if not isinstance(sss, float): inv.update(Subsurface_Weight=N.maal(sss, N.r("SUBTRACT", 1., klei)), Subsurface_Scale=.0035, Subsurface_Radius=(1, .38, .22))
    o = N.knoop("OutputMaterial", None, Surface=N.knoop("BsdfPrincipled", **inv)); t.links.new(N.knoop("Displacement", Height=N.maal(H, .001), Midlevel=0., Scale=1.), o.inputs["Displacement"]); return m


def simpel(naam, kleur, ruw, extra=None):
    """Klei-schakelaar en Principled voor slijmvlies, oog en ivoor. extra(N) geeft kleur en ruwheid."""
    m = bpy.data.materials.new(naam); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = Net(t); K, R, meer = extra(N) if extra else (kleur, ruw, {}); k = N.knoop("Value", instel=dict(name="KLEI", label="KLEI")); K = N.meng(k, K, (.36, .36, .36)); N.knoop("OutputMaterial", None, Surface=N.knoop("BsdfPrincipled", Base_Color=K, Roughness=N.meng_getal(k, R, .62), **meer)); return m


def oog(richting):
    """Bruin oog: pupil, vezels in de iris, donkere rand en een natte laag. richting = kijkrichting in het assenstelsel van het oog."""
    def f(N):
        P = N.knoop("TexCoord", 3); h = N.r("ARCCOSINE", N.knoop("VectorMath", 1, dict(operation="DOT_PRODUCT"), i0=N.knoop("VectorMath", instel=dict(operation="NORMALIZE"), i0=P), i1=richting)); h = N.maal(h, 57.3); vez = N.ruis(N.rek(P, (.0011,) * 3), 1., 4)
        K = N.meng(N.plus(N.maal(vez, .8), N.stap(h, 10, 27, .25, -.25)), (.022, .008, .004), (.125, .047, .016)); K = N.meng(N.stap(h, 26, 31), K, (.012, .007, .005)); K = N.meng(N.stap(h, 33, 42), K, (.075, .036, .027)); K = N.meng(N.stap(h, 9.5, 11, 1., 0.), K, (.002, .002, .002)); return K, .25, dict(Coat_Weight=1., Coat_Roughness=.015, Coat_IOR=1.376)
    return simpel("oog_bruin", None, None, f)


def ivoor():
    def f(N):
        P = N.v("MULTIPLY", N.knoop("TexCoord", 3), (1000,) * 3); K = N.meng(N.stap(N.ruis(N.buig(P, 90, 60), 70, 6), .35, .7), (.47, .375, .255), (.39, .295, .185)); K = N.meng(N.stap(N.ruis(N.rek(P, (3, 3, 80)), 1., 3), .56, .74, 0, .30), K, (.16, .10, .055)); return K, N.plus(.30, N.maal(N.ruis(P, 20, 4), .22)), dict(Subsurface_Weight=.1, Subsurface_Scale=.004)
    return simpel("ivoor", None, None, f)


def _meng_getal(s, f, a, b): return s.knoop("Mix", instel=dict(data_type="FLOAT"), i0=f, i2=a, i3=b)
Net.meng_getal = _meng_getal
