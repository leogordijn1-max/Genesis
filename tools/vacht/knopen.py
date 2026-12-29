"""Algemeen deel 2: de Geometry Nodes-generator. Elke bewerking is een eigen benoemde nodegroep; GEN_Vacht_Laag rijgt ze aaneen.

Alle krommen in een laag hebben evenveel punten (ingang Punten). Daardoor is het punt k van haar h gewoon index h*Punten+k
en kan een bundel de vorm van zijn middelste haar opzoeken zonder zware monsterknopen.
"""
import bpy

VEC, FL, INT, BOOL = "FLOAT_VECTOR", "FLOAT", "INT", "BOOLEAN"
SOK = {FL: "NodeSocketFloat", INT: "NodeSocketInt", VEC: "NodeSocketVector", "GEO": "NodeSocketGeometry", "OBJ": "NodeSocketObject", "MAT": "NodeSocketMaterial", "STR": "NodeSocketString", BOOL: "NodeSocketBool"}


class B:
    """Kleine bouwhulp: ingangen (naam, soort, standaard, min, max, uitleg) en uitgangen (naam, soort)."""
    def __init__(s, naam, ins, uits=(("Haar", "GEO"),)):
        oud = bpy.data.node_groups.get(naam)
        if oud: bpy.data.node_groups.remove(oud)
        s.t = bpy.data.node_groups.new(naam, "GeometryNodeTree"); s.t.is_modifier = naam == "GEN_Vacht_Laag"
        for n, k in uits: s.t.interface.new_socket(n, in_out="OUTPUT", socket_type=SOK[k])
        for i in ins:
            q = s.t.interface.new_socket(i[0], in_out="INPUT", socket_type=SOK[i[1]])
            if len(i) > 2 and i[2] is not None: q.default_value = i[2]
            if len(i) > 4: q.min_value, q.max_value = i[3], i[4]
            if len(i) > 5: q.description = i[5]
        s.i = s.t.nodes.new("NodeGroupInput"); s.o = s.t.nodes.new("NodeGroupOutput")

    def __getitem__(s, n): return s.i.outputs[n]

    def n(s, soort, *a, uit=0, **k):
        """Node maken. a = waarden voor de zichtbare ingangen op volgorde (None = overslaan)."""
        q = s.t.nodes.new(soort)
        for p, v in k.items(): setattr(q, p, v)
        for d, v in zip([x for x in q.inputs if x.enabled], a):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, d)
            else: d.default_value = v
        return [x for x in q.outputs if x.enabled][uit] if uit is not None else q

    def g(s, naam, uit=0, **k):
        q = s.t.nodes.new("GeometryNodeGroup"); q.node_tree = bpy.data.node_groups[naam]; q.label = naam
        for p, v in k.items():
            d = q.inputs[p.replace("_", " ")]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, d)
            else: d.default_value = v
        return q.outputs[uit] if uit is not None else q

    def m(s, op, *a): return s.n("ShaderNodeMath", *a, operation=op)
    def v(s, op, *a): return s.n("ShaderNodeVectorMath", *a, operation=op)
    def maal(s, a, *b):
        for x in b: a = s.m("MULTIPLY", a, x)
        return a
    def plus(s, a, *b):
        for x in b: a = s.m("ADD", a, x)
        return a
    def schaal(s, a, f): return s.n("ShaderNodeVectorMath", a, f, operation="SCALE")
    def meng(s, f, a, b): return s.plus(a, s.maal(f, s.m("SUBTRACT", b, a)))
    def vmeng(s, f, a, b): return s.v("ADD", a, s.schaal(s.v("SUBTRACT", b, a), f))
    def attr(s, naam, soort=FL): return s.n("GeometryNodeInputNamedAttribute", naam, data_type=soort)
    def zet(s, geo, naam, w, soort=FL, domein="CURVE"): return s.n("GeometryNodeStoreNamedAttribute", geo, None, naam, w, data_type=soort, domain=domein)
    def rnd(s, zaad, id=None, a=0., b=1., soort=FL): return s.n("FunctionNodeRandomValue", a, b, id, zaad, data_type=soort)
    def op(s, w, idx, soort=FL, domein="POINT"): return s.n("GeometryNodeFieldAtIndex", w, idx, data_type=soort, domain=domein)
    def pos(s): return s.n("GeometryNodeInputPosition")
    def zetpos(s, geo, p): return s.n("GeometryNodeSetPosition", geo, None, p)
    def t_(s): return s.n("GeometryNodeSplineParameter")
    def ruis(s, w, schaal, detail=1.): return s.v("SUBTRACT", s.n("ShaderNodeTexNoise", w, schaal, detail, .5, uit=1), (.5, .5, .5))
    def curve(s): return s.n("GeometryNodeCurveOfPoint", uit=0)
    def k(s): return s.n("GeometryNodeCurveOfPoint", uit=1)
    def klaar(s, *uit):
        for i, u in enumerate(uit): s.t.links.new(u, s.o.inputs[i])
        rij = {}
        for q in s.t.nodes:       # eenvoudige kolomindeling zodat de groep leesbaar opent
            d = 0
            for l in s.t.links:
                if l.to_node == q: d = max(d, rij.get(l.from_node.name, (0,))[0] + 1)
            rij[q.name] = (d,); q.location = (d * 190, -sum(1 for r in rij.values() if r[0] == d) * 170)
        return s.t


def maak(ballast=(), uv="HuidUV"):
    """ballast = huidattributen die de haren niet nodig hebben; ze vooraf weghalen scheelt veel werkgeheugen."""
    GEO = ("Haar", "GEO"); PT = ("Punten", INT, 12, 3, 64)
    # --- hulpje: positie op kromme h bij gebroken puntnummer k
    b = B("GEN_Vacht_Monster", [("Kromme", INT, 0), ("Plaats", FL, 0.), PT], [("Positie", VEC)])
    f = b.m("MINIMUM", b.m("MAXIMUM", b["Plaats"], 0.), b.m("SUBTRACT", b["Punten"], 1.001)); a = b.m("FLOOR", f); i0 = b.plus(b.maal(b["Kromme"], b["Punten"]), a)
    b.klaar(b.vmeng(b.m("SUBTRACT", f, a), b.op(b.pos(), i0, VEC), b.op(b.pos(), b.plus(i0, 1.), VEC)))

    # --- wortels: dichtheid, masker, aandachtsgebied, bundelmiddelpunten
    b = B("GEN_Vacht_Wortels", [("Huid", "GEO"), ("Dichtheid", FL, 10000., 0, 1e7, "Haren per vierkante meter bij masker 1"), ("Masker", "STR", "", ), ("Weergave", FL, .03, 0, 1, "Deel van de haren in het werkvenster"), ("Render", FL, 1., 0, 10, "Vermenigvuldigt de renderdichtheid"),
                                ("Aandacht", VEC, (0, 0, 0)), ("Straal", FL, 0., 0, 100, "Straal van het aandachtsgebied in meters; 0 = uit"), ("Binnen", FL, 1., 0, 50), ("Buiten", FL, 1., 0, 1), ("Bundel 1", FL, .06, .002, 1, "Afstand tussen grote lokken (m)"), ("Bundel 2", FL, .02, .001, 1), ("Bundel 3", FL, .006, .001, 1), ("Rafel", FL, .5, 0, 3, "Onregelmatigheid van de bundelgrens"), ("Zaad", INT, 1)], [("Wortels", "GEO")])
    huid = b.zetpos(b["Huid"], b.attr("rest_position", VEC)); huid = b.zet(huid, "v_uv", b.attr(uv, VEC), VEC, "CORNER")
    for n in ballast: huid = b.n("GeometryNodeRemoveAttribute", huid, None, n)
    afst = b.v("DISTANCE", b.pos(), b["Aandacht"]); afst = [x for x in afst.node.outputs if x.enabled][0]; val = b.n("ShaderNodeMapRange", afst, b.maal(b["Straal"], .75), b.maal(b["Straal"], 1.25), b["Binnen"], b["Buiten"], interpolation_type="SMOOTHSTEP"); foc = b.n("GeometryNodeSwitch", b.m("GREATER_THAN", b["Straal"], 0.), 1., val, input_type=FL)
    kijk = b.n("GeometryNodeSwitch", b.n("GeometryNodeIsViewport"), b["Render"], b["Weergave"], input_type=FL); masker = b.attr(b["Masker"])
    P = b.n("GeometryNodeDistributePointsOnFaces", huid, None, b.maal(b["Dichtheid"], masker, kijk, foc), b["Zaad"], uit=None); H = b.zet(P.outputs[0], "v_n", P.outputs[1], VEC, "POINT")
    kop = b.n("GeometryNodeSampleUVSurface", huid, b.pos(), b.attr(uv, VEC), b.attr("v_uv", VEC), uit=None, data_type=VEC); fout = b.v("DISTANCE", kop.outputs[0], b.pos()); fout = [x for x in fout.node.outputs if x.enabled][0]      # alleen wortels die via hun UV precies op hun eigen plek terugkomen
    H = b.n("GeometryNodeSeparateGeometry", H, b.n("FunctionNodeBooleanMath", b.n("ShaderNodeMath", fout, .002, operation="LESS_THAN"), kop.outputs[1], operation="AND"), domain="POINT")
    niveaus = []
    for i in (1, 2, 3):            # middelpunten per niveau, los van de haardichtheid
        d = b.m("DIVIDE", 1., b.maal(b[f"Bundel {i}"], b[f"Bundel {i}"])); buiten = b.m("GREATER_THAN", b.maal(masker, foc), .004)
        c = b.n("GeometryNodeDistributePointsOnFaces", huid, buiten, d, b.plus(b["Zaad"], 100. * i)); c = b.zet(c, "v_g", b.n("GeometryNodeSampleNearest", H, None, domain="POINT"), INT, "POINT"); niveaus.append(c)
    def dichtst(i, geo):     # koppelt geo aan niveau i; de rafel verschuift het zoekpunt
        z = b.v("ADD", b.pos(), b.schaal(b.ruis(b.pos(), b.m("DIVIDE", .9, b[f"Bundel {i}"]), 2.), b.maal(b[f"Bundel {i}"], b["Rafel"], 2.)))
        return b.n("GeometryNodeSampleNearest", niveaus[i - 1], z, domain="POINT")
    for i in (2, 3): niveaus[i - 1] = b.zet(niveaus[i - 1], "v_ouder", dichtst(i - 1, None), INT, "POINT")
    s = lambda i, w, idx: b.n("GeometryNodeSampleIndex", niveaus[i - 1], w, idx, data_type=INT, domain="POINT")
    H = b.zet(H, "v_b3", dichtst(3, None), INT, "POINT"); H = b.zet(H, "v_b2", s(3, b.attr("v_ouder", INT), b.attr("v_b3", INT)), INT, "POINT"); H = b.zet(H, "v_b1", s(2, b.attr("v_ouder", INT), b.attr("v_b2", INT)), INT, "POINT")
    for i in (1, 2, 3): H = b.zet(H, f"v_g{i}", s(i, b.attr("v_g", INT), b.attr(f"v_b{i}", INT)), INT, "POINT")
    b.klaar(b.n("GeometryNodeRemoveAttribute", H, "Wildcard", "vacht_d_*"))

    # --- gidsen naar haren
    b = B("GEN_Vacht_Interpolatie", [("Wortels", "GEO"), ("Gidsen", "GEO"), PT, ("Buren", INT, 4, 1, 12)])
    G = b.n("GeometryNodeResampleCurve", b["Gidsen"], None, "Count", b["Punten"]); C = b.n("GeometryNodeInterpolateCurves", G, b.attr("gids_n", VEC), b.attr("groep", INT), b["Wortels"], b.attr("v_n", VEC), b.attr("groep", INT), b["Buren"]); b.klaar(b.zet(C, "v_uv2", b.attr("v_uv", VEC), VEC))

    # --- lengte: korter maken langs de eigen vorm
    b = B("GEN_Vacht_Lengte", [GEO, PT, ("Per haar", FL, .3, 0, 1), ("Per kleine bundel", FL, .15, 0, 1), ("Per lok", FL, .3, 0, 1), ("Lengte", FL, 1., 0, 1, "Algemene inkorting"), ("Zaad", INT, 1)])
    f = b["Lengte"]
    for n, id in (("Per haar", None), ("Per kleine bundel", b.attr("v_b2", INT)), ("Per lok", b.attr("v_b1", INT))): f = b.maal(f, b.m("SUBTRACT", 1., b.maal(b[n], b.rnd(b.plus(b["Zaad"], len(n)), id))))
    C = b.zet(b["Haar"], "v_f", f); C = b.zetpos(C, b.g("GEN_Vacht_Monster", Kromme=b.curve(), Plaats=b.maal(b.k(), b.attr("v_f")), Punten=b["Punten"])); b.klaar(b.zet(C, "v_l", b.n("GeometryNodeSplineLength")))

    # --- een niveau van bundelen, met eigen golf en krul voor de hele bundel
    b = B("GEN_Vacht_Bundel", [GEO, PT, ("Bundel", "STR", "v_b1"), ("Middelhaar", "STR", "v_g1"), ("Sterkte", FL, .7, 0, 1), ("Verloop", FL, .8, .05, 6, "Lager = al bij de wortel samen"), ("Wisseling", FL, .5, 0, 1, "Hoeveel zwakker sommige bundels zijn"), ("Golf", FL, .01, 0, 1, "Uitwijking van de hele bundel (m bij 1 m haar)"), ("Golven", FL, 3., 0, 100), ("Krul", FL, 0., 0, 1, "Straal van de krul (m)"), ("Slagen", FL, 2., 0, 100, "Slagen per meter"), ("Zaad", INT, 1)])
    id = b.attr(b["Bundel"], INT); g = b.attr(b["Middelhaar"], INT); t = b.t_(); gl = b.op(b.attr("v_l"), g, domein="CURVE"); verh = b.m("DIVIDE", b.attr("v_l"), b.m("MAXIMUM", gl, .002))
    doel = b.g("GEN_Vacht_Monster", Kromme=g, Plaats=b.maal(b.k(), verh), Punten=b["Punten"]); los = b.m("SUBTRACT", 1., b.attr("v_los")); w = b.maal(b["Sterkte"], b.m("SUBTRACT", 1., b.m("MINIMUM", .6, b.maal(.08, b.attr("vacht_warrig")))), b.m("POWER", t, b["Verloop"]), b.m("SUBTRACT", 1., b.maal(b["Wisseling"], b.rnd(b.plus(b["Zaad"], 5), id))), los)
    C = b.zetpos(b["Haar"], b.vmeng(w, b.pos(), doel)); s = b.maal(t, b.attr("v_l"))
    ver = b.n("ShaderNodeCombineXYZ", b.maal(b.rnd(b.plus(b["Zaad"], 6), id), 900.), b.maal(b.rnd(b.plus(b["Zaad"], 7), id), 900.), b.maal(s, b["Golven"])); C = b.zetpos(C, b.v("ADD", b.pos(), b.schaal(b.ruis(ver, 1.), b.maal(b["Golf"], s, 2.))))
    T = b.n("GeometryNodeInputTangent"); a = b.v("NORMALIZE", b.v("CROSS_PRODUCT", T, (.31, .9, .3))); c = b.v("CROSS_PRODUCT", T, a); h = b.plus(b.maal(s, b["Slagen"], 6.2832, b.plus(.6, b.maal(.8, b.rnd(b.plus(b["Zaad"], 8), id)))), b.maal(6.2832, b.rnd(b.plus(b["Zaad"], 9), id))); r = b.maal(b["Krul"], b.m("MINIMUM", 1., b.maal(t, 2.5)), b.rnd(b.plus(b["Zaad"], 10), id))
    b.klaar(b.zetpos(C, b.v("ADD", b.pos(), b.schaal(b.v("ADD", b.schaal(a, b.m("COSINE", h)), b.schaal(c, b.m("SINE", h))), r))))

    # --- krul per haar
    b = B("GEN_Vacht_Krul", [GEO, ("Straal", FL, .002, 0, 1, "m"), ("Slagen", FL, 30., 0, 500, "Slagen per meter"), ("Wisseling", FL, .5, 0, 1), ("Zaad", INT, 1)])
    t = b.t_(); C = b.curve(); q = lambda i: b.rnd(b.plus(b["Zaad"], i), C); T = b.n("GeometryNodeInputTangent"); a = b.v("NORMALIZE", b.v("CROSS_PRODUCT", T, (.31, .9, .3))); c = b.v("CROSS_PRODUCT", T, a); h = b.plus(b.maal(t, b.attr("v_l"), b["Slagen"], 6.2832, b.meng(b["Wisseling"], 1., b.maal(2., q(1)))), b.maal(6.2832, q(2))); r = b.maal(b["Straal"], b.m("MINIMUM", 1., b.maal(t, 4.)), b.meng(b["Wisseling"], 1., b.maal(2., q(3))))
    b.klaar(b.zetpos(b["Haar"], b.v("ADD", b.pos(), b.schaal(b.v("ADD", b.schaal(a, b.m("COSINE", h)), b.schaal(c, b.m("SINE", h))), r))))

    # --- kroes: onregelmatige afwijking per haar
    b = B("GEN_Vacht_Kroes", [GEO, ("Sterkte", FL, .02, 0, 1, "m uitwijking per m haar"), ("Fijnheid", FL, 12., 0, 500, "Golven per meter"), ("Los haar", FL, 3., 0, 30, "Extra bij losse haren"), ("Zaad", INT, 1)])
    t = b.t_(); C = b.curve(); q = lambda i: b.maal(900., b.rnd(b.plus(b["Zaad"], i), C)); s = b.maal(t, b.attr("v_l")); u = b.ruis(b.n("ShaderNodeCombineXYZ", q(1), q(2), b.maal(s, b["Fijnheid"])), 1., 2.)
    b.klaar(b.zetpos(b["Haar"], b.v("ADD", b.pos(), b.schaal(u, b.maal(2., b["Sterkte"], s, b.plus(1., b.maal(.5, b.attr("vacht_warrig"))), b.plus(1., b.maal(b["Los haar"], b.attr("v_los"))))))))

    # --- losse haren aanwijzen (die negeren de bundels)
    b = B("GEN_Vacht_Loshaar", [GEO, ("Deel", FL, .05, 0, 1), ("Zaad", INT, 1)]); b.klaar(b.zet(b["Haar"], "v_los", b.maal(b.m("LESS_THAN", b.rnd(b.plus(b["Zaad"], 31)), b["Deel"]), b.rnd(b.plus(b["Zaad"], 32), None, .5, 1.))))

    # --- extra zwaarte na het bundelen
    b = B("GEN_Vacht_Zwaarte", [GEO, ("Invloed", FL, .05, -1, 1, "Daling van de punt per m haar")]); s = b.maal(b.t_(), b.attr("v_l")); b.klaar(b.zetpos(b["Haar"], b.v("ADD", b.pos(), b.n("ShaderNodeCombineXYZ", 0., 0., b.maal(-1., b["Invloed"], s, b.t_())))))

    # --- ondergrens: haren die de grond raken waaieren er plat over uit
    b = B("GEN_Vacht_Grond", [GEO, ("Hoogte", FL, -1000., -1000, 1000, "Laagste z in de rusthouding (m)"), ("Zaad", INT, 1)]); q = b.n("ShaderNodeSeparateXYZ", b.pos(), uit=None); b.klaar(b.zetpos(b["Haar"], b.n("ShaderNodeCombineXYZ", q.outputs[0], q.outputs[1], b.m("MAXIMUM", q.outputs[2], b.plus(b["Hoogte"], b.maal(.012, b.rnd(b["Zaad"], b.curve())))))))

    # --- dikte en taps toelopen
    b = B("GEN_Vacht_Dikte", [GEO, ("Diameter", FL, .2, 0, 10, "mm aan de basis"), ("Punt", FL, .15, 0, 1, "Deel van de dikte aan de punt"), ("Taps vanaf", FL, .5, 0, .99), ("Wisseling", FL, .3, 0, 1), ("Werkvenster", FL, 1., 0, 50, "Vermenigvuldigt de dikte alleen in het werkvenster, zodat weinig haren toch dekken"), ("Zaad", INT, 1)])
    d = b.maal(b["Diameter"], .0005, b.n("GeometryNodeSwitch", b.n("GeometryNodeIsViewport"), 1., b["Werkvenster"], input_type=FL), b.m("SUBTRACT", 1., b.maal(b["Wisseling"], b.rnd(b.plus(b["Zaad"], 41), b.curve())))); b.klaar(b.n("GeometryNodeSetCurveRadius", b["Haar"], None, b.maal(d, b.n("ShaderNodeMapRange", b.t_(), b["Taps vanaf"], 1., 1., b["Punt"]))))

    # --- kleurgegevens voor de haarstof
    b = B("GEN_Vacht_Kleur", [GEO, ("Pigment", FL, .3, 0, 1, "Melanine van deze laag"), ("Rood", FL, .3, 0, 1, "Aandeel roodbruin pigment"), ("Per gebied", FL, 1., 0, 3), ("Per lok", FL, .3, 0, 2), ("Per bundel", FL, .3, 0, 2), ("Per haar", FL, .4, 0, 2), ("Lichte haren", FL, .06, 0, 1, "Deel bijna ongepigmenteerde haren"), ("Zaad", INT, 1)])
    q = lambda i, id=None: b.m("SUBTRACT", b.maal(2., b.rnd(b.plus(b["Zaad"], i), id)), 1.); e = b.plus(b.maal(b["Per lok"], q(51, b.attr("v_b1", INT))), b.maal(b["Per bundel"], q(52, b.attr("v_b2", INT))), b.maal(b["Per haar"], q(53)), b.maal(b["Per gebied"], b.attr("vacht_donker")))
    m = b.maal(b["Pigment"], b.m("POWER", 2., e)); m = b.n("GeometryNodeSwitch", b.m("LESS_THAN", b.rnd(b.plus(b["Zaad"], 54)), b["Lichte haren"]), m, b.maal(m, .22), input_type=FL); C = b.zet(b["Haar"], "vacht_pigment", b.m("MINIMUM", m, .9)); C = b.zet(C, "vacht_rood", b.m("MINIMUM", 1., b.m("MAXIMUM", 0., b.plus(b["Rood"], b.maal(.12, q(55, b.attr("v_b1", INT))), b.maal(.15, q(56)))))); b.klaar(b.zet(C, "vacht_toeval", b.rnd(b.plus(b["Zaad"], 57))))

    # --- alles bij elkaar: een laag
    ondoor = {"Haar", "Punten", "Zaad", "Bundel", "Middelhaar"}; blok = [("Loshaar", "Loshaar"), ("Lengte", "Lengte"), ("Bundel", "Klein"), ("Bundel", "Midden"), ("Bundel", "Groot"), ("Zwaarte", "Zwaarte"), ("Krul", "Krul"), ("Kroes", "Kroes"), ("Grond", "Grond"), ("Dikte", "Dikte"), ("Kleur", "Kleur")]
    ins = [("Haar", "GEO"), ("Huid", "OBJ"), ("Gidsen", "OBJ"), ("Stof", "MAT"), PT, ("Zaad", INT, 1), ("Vastmaken", BOOL, True)]
    def erf(g, label):
        r = []
        for q in bpy.data.node_groups[g].interface.items_tree:
            if q.item_type == "SOCKET" and q.in_out == "INPUT" and q.name not in ondoor | {"Huid"} and q.socket_type != SOK["GEO"]:
                k = {v: k for k, v in SOK.items()}[q.socket_type]; x = [f"{label}: {q.name}", k, tuple(q.default_value) if k == VEC else q.default_value]
                if k in (FL, INT): x += [q.min_value, q.max_value, q.description]
                r.append(tuple(x))
        return r
    ins += erf("GEN_Vacht_Wortels", "Wortels")
    for g, l in blok: ins += erf("GEN_Vacht_" + g, l)
    b = B("GEN_Vacht_Laag", ins); info = lambda n: b.n("GeometryNodeObjectInfo", b[n], uit=4, transform_space="RELATIVE")
    def door(g, label, **k):
        q = b.g("GEN_Vacht_" + g, uit=None, **k)
        for i in q.inputs:
            if f"{label}: {i.name}" in b.i.outputs: b.t.links.new(b[f"{label}: {i.name}"], i)
        return q.outputs[0]
    C = door("Wortels", "Wortels", Huid=info("Huid"), Zaad=b["Zaad"]); C = b.g("GEN_Vacht_Interpolatie", Wortels=C, Gidsen=info("Gidsen"), Punten=b["Punten"])
    for j, (g, l) in enumerate(blok):
        k = dict(Haar=C)
        if g != "Zwaarte": k["Zaad"] = b.plus(b["Zaad"], 1000. * (j + 1))
        if g in ("Lengte", "Bundel"): k["Punten"] = b["Punten"]
        if g == "Bundel": i = {"Klein": 3, "Midden": 2, "Groot": 1}[l]; k["Bundel"] = f"v_b{i}"; k["Middelhaar"] = f"v_g{i}"
        C = door(g, l, **k)
    C = b.zet(C, "surface_uv_coordinate", b.attr("v_uv", VEC), "FLOAT2"); D = b.n("GeometryNodeDeformCurvesOnSurface", C); C = b.n("GeometryNodeSwitch", b["Vastmaken"], C, D, input_type="GEOMETRY")
    for n in ("v_n", "v_uv", "v_uv2", "v_b1", "v_b2", "v_b3", "v_g1", "v_g2", "v_g3", "v_f", "v_los", "v_l", "vacht_warrig"): C = b.n("GeometryNodeRemoveAttribute", C, None, n)
    b.klaar(b.n("GeometryNodeSetMaterial", C, None, b["Stof"])); return b.t
