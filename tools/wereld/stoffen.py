"""Materialen voor winterlandschappen: sneeuw met bodem, ijs, rots, berg, plant. Alle maten in meters.

Elk materiaal eindigt in GEN_Lucht: luchtperspectief en lage nevel, uitgerekend per lichtstraal. Dat kost geen volumeruis en geen extra geheugen.
"""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "huidstudie"))
from materiaal import Net


def nieuw(naam):
    m = bpy.data.materials.new(naam); m.use_nodes = True; m.node_tree.nodes.clear(); return m, Net(m.node_tree)


def lucht(p):
    """Atmosferische diepte. p: zicht (m tot 63% waas), laag/laagdikte (nevel vlak boven de grond), koel, warm, zon (richting), warmte, sterk."""
    g = bpy.data.node_groups.new("GEN_Lucht", "ShaderNodeTree"); g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader"); N = Net(g); i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    lp = N.knoop("LightPath", None); d = N.knoop("CameraData", None).outputs["View Distance"]; geo = N.knoop("NewGeometry", None); P = geo.outputs["Position"]; z = N.knoop("SeparateXYZ", 2, i0=P); kijk = N.v("SCALE", geo.outputs["Incoming"], (0, 0, 0)); kijk.node.inputs[3].default_value = -1.
    def optisch(rho, H, z0):       # gemiddelde dichtheid langs de straal bij een laag die naar boven uitdooft
        a = N.r("EXPONENT", N.r("DIVIDE", N.r("SUBTRACT", z0, N.r("MAXIMUM", z, z0 - 3 * H)), H)); c = N.r("EXPONENT", N.r("DIVIDE", N.r("SUBTRACT", z0, p["ooghoogte"]), H)); dz = N.r("SUBTRACT", z, p["ooghoogte"]); teken = N.r("SIGN", N.r("ADD", dz, 1e-4)); dz = N.maal(teken, N.r("MAXIMUM", N.r("ABSOLUTE", dz), .05)); return N.maal(rho, d, N.r("MAXIMUM", N.r("DIVIDE", N.maal(N.r("SUBTRACT", c, a), H), dz), 0.))
    vlaag = N.stap(N.knoop("TexNoise", 0, Vector=N.v("MULTIPLY", P, (.004, .011, .02)), Scale=1., Detail=2.), .38, .68, .10, 2.3)
    tau = N.plus(optisch(1 / p["zicht"], p["schaalhoogte"], 0.), N.maal(optisch(p["laag"], p["laagdikte"], p["laagvoet"]), vlaag)); f = N.r("SUBTRACT", 1., N.r("EXPONENT", N.maal(tau, -1.))); zon = N.r("MAXIMUM", N.knoop("VectorMath", 1, dict(operation="DOT_PRODUCT"), i0=kijk, i1=p["zon"]), 0.); k = N.meng(N.maal(N.r("POWER", zon, p["bundel"]), p["warmte"]), p["koel"], p["warm"])
    e = N.knoop("Emission", Color=k, Strength=N.maal(p["sterk"], N.plus(1., N.maal(N.r("POWER", zon, p["bundel"]), p["gloed"])))); mx = N.knoop("MixShader", None); g.links.new(N.maal(f, lp.outputs["Is Camera Ray"]), mx.inputs[0]); g.links.new(i.outputs[0], mx.inputs[1]); g.links.new(e, mx.inputs[2]); g.links.new(mx.outputs[0], o.inputs[0]); return g


def af(m, N, shader, lg, hoogte=None):
    """Sluit een materiaal af met lucht en, als die er is, echte verplaatsing."""
    o = N.knoop("OutputMaterial", None)
    if lg: g = N.knoop("Group", None, dict(node_tree=lg)); m.node_tree.links.new(shader, g.inputs[0]); shader = g.outputs[0]
    m.node_tree.links.new(shader, o.inputs[0])
    if hoogte is not None: m.node_tree.links.new(hoogte, o.inputs["Displacement"])
    for i, n in enumerate(m.node_tree.nodes): n.location = (190 * (i % 18), -280 * (i // 18))
    return m


def bump(N, h, afstand, sterk=1., normaal=None):
    k = dict(Height=h, Distance=afstand, Strength=sterk)
    if normaal is not None: k["Normal"] = normaal
    return N.knoop("Bump", **k)


def bodemkleur(N, P):
    """Bevroren leem met steengruis en platgeslagen strooisel."""
    a = N.meng(N.stap(N.ruis(P, .35, 5), .35, .65), (.060, .043, .029), (.120, .088, .058)); strooi = N.stap(N.ruis(N.rek(P, (.05, .012, .05), (0, 0, .6)), 1, 4, ruw=.7), .52, .66); a = N.meng(N.maal(strooi, .75), a, (.27, .195, .105)); return N.meng(N.stap(N.ruis(P, .022, 4, ruw=.7), .5, .75, 0, .55), a, (.17, .155, .14))


def sneeuw(p, lg):
    """Attributen sneeuw (dikte), verdicht, rand. Een dunne laag laat grond door; verdichte sneeuw is gladder, iets grijzer en blauwer."""
    m, N = nieuw("sneeuw_en_bodem"); P = N.knoop("NewGeometry", "Position"); dik, ver, rand = N.attr("sneeuw"), N.attr("verdicht"), N.attr("rand"); w = N.v("MULTIPLY", N.knoop("VectorRotate", instel=dict(rotation_type="Z_AXIS"), Vector=P, Angle=-p["windhoek"]), (1., 1., 1.))
    rafel = N.maal(N.r("SUBTRACT", N.ruis(P, .11, 6, ruw=.65), .5), .05); dek = N.stap(N.plus(dik, rafel), .004, .026)
    korst = N.stap(N.ruis(N.rek(w, (2.6, .8, 1.)), 1., 4), .42, .62); vuil = N.maal(N.stap(N.ruis(N.rek(w, (.9, .3, 1.)), 1., 5), .5, .8), N.stap(dik, .16, .02)); K = N.meng(korst, p["vers"], p["oud"]); K = N.meng(N.maal(ver, .55), K, p["geperst"]); K = N.meng(N.maal(vuil, .35), K, (.42, .36, .29)); K = N.meng(N.maal(ver, N.stap(N.ruis(P, .05, 5, ruw=.7), .50, .68), .55), K, (.24, .19, .14))
    grof = N.ruis(P, .035, 5, ruw=.6); korrel = N.ruis(P, .0045, 3, ruw=.65); n = bump(N, korrel, .0026, .7, bump(N, grof, N.plus(.016, N.maal(rand, .025)), .6)); ruw = N.r("SUBTRACT", N.plus(.74, N.maal(N.ruis(P, .2, 3), .2)), N.plus(N.maal(korst, .12), N.maal(ver, .22)))
    # kristallen: losse vlakjes met een eigen stand. Alleen wie toevallig goed staat, spiegelt de zon.
    c = N.knoop("TexVoronoi", None, dict(feature="F1"), Vector=P, Scale=1 / p["kristal"]); q = N.knoop("SeparateColor", 0, Color=c.outputs["Color"]); raak = N.maal(N.r("GREATER_THAN", q, 1 - p["glinster"]), N.r("LESS_THAN", c.outputs["Distance"], .32), N.stap(N.knoop("CameraData", "View Distance"), 25., 5.)); kn = N.v("NORMALIZE", N.v("ADD", n, N.v("MULTIPLY", N.v("SUBTRACT", c.outputs["Color"], (.5, .5, .5)), (1.3,) * 3)), (0, 0, 0))
    s = N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, Normal=n, IOR=1.31, Subsurface_Weight=p["door"], Subsurface_Radius=(.55, .80, 1.), Subsurface_Scale=p["doorstraal"], Specular_IOR_Level=.35); g = N.knoop("BsdfGlossy", Color=(.9, .95, 1, 1), Roughness=.12, Normal=kn); s = N.knoop("MixShader", i0=N.maal(raak, .55), i1=s, i2=g)
    bn = bump(N, N.ruis(P, .03, 7, ruw=.7), .02, .8); rijp = N.maal(N.stap(N.ruis(P, .012, 5, ruw=.7), .48, .66), .45); b = N.knoop("BsdfPrincipled", Base_Color=N.meng(rijp, bodemkleur(N, P), (.62, .66, .70)), Roughness=.88, Normal=bn); return af(m, N, N.knoop("MixShader", i0=dek, i1=b, i2=s), lg)


def ijs(p, lg):
    """Melkijs en helder donker ijs naast elkaar, met witte scheuren op drie schalen en een dun laagje stuifsneeuw."""
    m, N = nieuw("rivierijs"); P = N.knoop("NewGeometry", "Position"); W = N.buig(P, 6., 3.5); helder = N.stap(N.ruis(N.rek(W, (24., 9., 1.)), 1., 5), .36, .50)
    def barst(maat, dik, n): v = N.knoop("TexVoronoi", instel=dict(feature="DISTANCE_TO_EDGE"), Vector=N.rek(N.buig(P, maat * .6, maat * .5, 4), (maat * 1.8, maat * .8, maat)), Scale=1.); return N.maal(N.stap(v, dik / maat, 0.), n)
    b = N.r("MAXIMUM", barst(9., .10, 1.), N.r("MAXIMUM", barst(2.6, .025, .7), barst(.7, .006, .35))); stuif = N.stap(N.plus(N.ruis(N.rek(W, (16., 3.4, 1.), (0, 0, p["windhoek"])), 1., 5, ruw=.6), N.maal(N.stap(N.attr("oever"), .55, 1.), .35)), .50, .60)
    K = N.meng(helder, (.42, .54, .61), (.022, .060, .085)); K = N.meng(N.maal(N.stap(N.ruis(P, .16, 4, ruw=.7), .55, .72), .35), K, (.6, .68, .72)); K = N.meng(b, K, (.74, .82, .86)); K = N.meng(stuif, K, (.80, .84, .89)); ruw = N.plus(N.meng_getal(helder, .45, .22), N.maal(b, .3), N.maal(stuif, .6))
    n = bump(N, N.plus(N.ruis(P, 1.4, 4), N.maal(b, .25)), .03, .5); s = N.knoop("BsdfPrincipled", Base_Color=K, Roughness=ruw, IOR=1.31, Normal=n, Subsurface_Weight=N.maal(N.r("SUBTRACT", 1., helder), .6), Subsurface_Radius=(.3, .7, 1.), Subsurface_Scale=.12, Specular_IOR_Level=.22, Transmission_Weight=N.maal(helder, N.r("SUBTRACT", 1., stuif), p["doorzicht"])); return af(m, N, s, lg)


def rots(p, lg, berg=False):
    """Verweerde steen met lagen, korstmos en sneeuw op vlakke delen. berg=True: grotere maten, sneeuw naar hoogte, helling en beschutting."""
    m, N = nieuw("bergwand" if berg else "rots"); geo = N.knoop("NewGeometry", None); P = geo.outputs["Position"]; u = 90. if berg else 1.; Q = P if berg else N.knoop("TexCoord", "Object"); nz = N.knoop("SeparateXYZ", 2, i0=geo.outputs["Normal"] if berg else geo.outputs["True Normal"])
    laag = N.ruis(N.rek(N.buig(Q, .8 * u, .25 * u), (1.6 * u, 1.6 * u, .10 * u), (.25, .12, 0)), 1., 5, ruw=.6); K = N.meng(N.stap(laag, .35, .65), p["steen"][0], p["steen"][1]); K = N.meng(N.stap(N.ruis(Q, .22 * u, 6, ruw=.65), .52, .75, 0, .7), K, p["steen"][2])
    if not berg: mos = N.stap(N.ruis(N.buig(Q, .10, .05), .055, 5, ruw=.65), .60, .66); K = N.meng(N.maal(mos, .6), K, (.30, .29, .17)); K = N.meng(N.maal(N.stap(N.ruis(Q, .04, 5, ruw=.7), .63, .68), .55), K, (.045, .042, .038))
    h = N.plus(N.maal(laag, .5), N.ruis(Q, .06 * u, 7, ruw=.68)); n = bump(N, h, .035 * u if not berg else 30., .9); s = N.knoop("BsdfPrincipled", Base_Color=K, Roughness=.86, Normal=n, Specular_IOR_Level=.35); r = N.r("SUBTRACT", N.ruis(P, .30 * u if berg else .10, 6, ruw=.65), .5)
    if berg: f = N.plus(nz, N.maal(r, .75), N.maal(N.r("SUBTRACT", N.ruis(N.rek(N.buig(P, 160., 90.), (17., 17., 130.)), 1., 6, ruw=.68), .5), 1.15), N.maal(N.attr("hol"), p.get("hol", 2.5)), N.maal(N.r("SUBTRACT", N.attr("hoogte"), .35), .22)); f = N.stap(f, p["sneeuwhelling"] - .15, p["sneeuwhelling"] + .13)
    else: f = N.stap(N.plus(nz, N.maal(r, .7), N.maal(N.r("SUBTRACT", N.ruis(P, .45, 3), .5), .8)), .80, .94)
    w = N.knoop("BsdfPrincipled", Base_Color=(.80, .84, .90, 1), Roughness=.8, Subsurface_Weight=0. if berg else .4, Subsurface_Scale=.01, Normal=bump(N, N.ruis(P, .5 * u if berg else .02, 4), 6. if berg else .008, .4)); return af(m, N, N.knoop("MixShader", i0=f, i1=s, i2=w), lg)


def plant(naam, onder, boven, lg, rijp=.35, doorlaat=.35):
    """Dor gras of twijg. Attribuut 'langs' loopt van voet (0) naar punt (1), 'toeval' verschilt per spriet. Rijp groeit op bovenkanten en punten."""
    m, N = nieuw(naam); l, t = N.attr("langs"), N.attr("toeval"); los = N.knoop("ObjectInfo", "Random"); K = N.meng(l, onder, boven); f = N.plus(.62, N.maal(t, .55), N.maal(los, .25)); K = N.v("SCALE", K, (0, 0, 0)); K.node.inputs[3].default_value = 1.; m.node_tree.links.new(f, K.node.inputs[3]); geo = N.knoop("NewGeometry", None); P = geo.outputs["Position"]
    r = N.maal(N.stap(N.plus(N.ruis(P, .02, 4, ruw=.7), N.maal(l, .22)), .56, .74), rijp); K = N.meng(r, K, (.74, .79, .84)); s = N.knoop("BsdfPrincipled", Base_Color=K, Roughness=.62, Specular_IOR_Level=.3)
    if doorlaat: s = N.knoop("MixShader", i0=doorlaat, i1=s, i2=N.knoop("BsdfTranslucent", Color=K))
    return af(m, N, s, lg)


def bergwand(p, lg, naam="bergwand2"):
    """Bij gebergte.py: het sneeuwdek komt uit de maskers van de kaart. De ruis verschuift alleen de rand, zodat er geen korrel ontstaat."""
    m, N = nieuw(naam); geo = N.knoop("NewGeometry", None); P = geo.outputs["Position"]; dek, puin, wand = N.attr("dek"), N.attr("puin"), N.attr("wand"); m_ = p.get("maat", 1.)
    streep = N.r("SUBTRACT", N.ruis(N.rek(N.buig(P, 220. * m_, 120. * m_), (34. * m_, 34. * m_, 260. * m_)), 1., 5, ruw=.6), .5); vlek = N.r("SUBTRACT", N.ruis(P, 95. * m_, 4, ruw=.5), .5); bank = N.ruis(N.rek(N.buig(P, 400. * m_, 120. * m_), (900. * m_, 900. * m_, 30. * m_), (.16, .10, 0)), 1., 4, ruw=.55)
    K = N.meng(N.stap(bank, .34, .66), p["steen"][0], p["steen"][1]); K = N.meng(N.stap(N.ruis(P, 300. * m_, 4), .45, .7, 0, .6), K, p["steen"][2]); K = N.meng(N.maal(puin, .75), K, p["puin"]); n = bump(N, N.plus(N.maal(bank, .12), N.ruis(N.rek(N.buig(P, 200. * m_, 60. * m_), (45. * m_, 45. * m_, 130. * m_)), 1., 6, ruw=.6)), 26. * m_, .8)
    f = N.stap(N.plus(dek, N.maal(wand, streep, 1.1), N.maal(vlek, .35), N.maal(N.r("SUBTRACT", bank, .5), wand, .15)), p["grens"] - .09, p["grens"] + .10); s = N.knoop("BsdfPrincipled", Base_Color=K, Roughness=.9, Normal=n, Specular_IOR_Level=.3); w = N.knoop("BsdfPrincipled", Base_Color=(.79, .83, .89, 1), Roughness=.85, Normal=bump(N, N.ruis(P, 60. * m_, 4), 5. * m_, .15)); return af(m, N, N.knoop("MixShader", i0=f, i1=s, i2=w), lg)
