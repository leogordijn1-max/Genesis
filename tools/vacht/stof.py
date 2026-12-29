"""Algemeen deel 3: haarstof op basis van Principled Hair BSDF, gestuurd door pigment (melanine) in plaats van een vaste kleur."""
import bpy


def haarstof(naam, model="CHIANG", ruw=.34, radiaal=.42, glans=0., wortel=1.25, punt=.62, verweer=.45, stofkleur=(.30, .245, .19), stof=.35, zwart=(.506, .765, 1.270), rood=(.343, .690, 1.560)):
    """zwart/rood = lichtopname per eenheid eumelanine en feomelanine. Blenders vaste waarden zijn (.506, .841, 1.653) en (.343, .733, 1.924);
    de blauwterm is hier lager, omdat het kleurpalet #241A16 tot #AD9274 minder verzadigd is dan zuiver melanine geeft.
    wortel/punt = pigment aan basis en uiteinde ten opzichte van de haar zelf; verweer = extra verbleking van het laatste stuk."""
    m = bpy.data.materials.get(naam) or bpy.data.materials.new(naam); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    def r(op, a, b):
        n = N("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, bpy.types.NodeSocket): L(x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    def attr(n): q = N("ShaderNodeAttribute"); q.attribute_name = n; return q.outputs["Fac"]
    def bereik(x, a, b, c, d): q = N("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; L(x, q.inputs[0]); [setattr(q.inputs[i + 1], "default_value", v) for i, v in enumerate((a, b, c, d))]; return q.outputs[0]
    k = N("ShaderNodeHairInfo").outputs["Intercept"]; toe = attr("vacht_toeval"); h = N("ShaderNodeBsdfHairPrincipled"); h.model = model; h.parametrization = "ABSORPTION"
    pig = r("MULTIPLY", attr("vacht_pigment"), r("MULTIPLY", bereik(k, 0., .75, wortel, punt), r("SUBTRACT", 1., r("MULTIPLY", bereik(k, .72, 1., 0., verweer), toe)))); q = r("MULTIPLY", r("LOGARITHM", r("MAXIMUM", r("SUBTRACT", 1., pig), .001), 2.718282), -1.); mx = N("ShaderNodeMix"); mx.data_type = "VECTOR"; L(attr("vacht_rood"), mx.inputs[0]); mx.inputs[4].default_value = zwart; mx.inputs[5].default_value = rood; op = N("ShaderNodeVectorMath"); op.operation = "SCALE"; L(mx.outputs[1], op.inputs[0]); L(q, op.inputs[3]); L(op.outputs[0], h.inputs["Absorption Coefficient"])
    h.inputs["Roughness"].default_value = ruw; h.inputs["Random Roughness"].default_value = .25; L(toe, h.inputs["Random"])
    if model == "CHIANG": h.inputs["Radial Roughness"].default_value = radiaal; h.inputs["Coat"].default_value = glans
    else: h.inputs["Aspect Ratio"].default_value = .8
    d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (*stofkleur, 1); x = N("ShaderNodeMixShader"); L(r("MULTIPLY", attr("vacht_stof"), r("MULTIPLY", stof, bereik(k, .1, 1., .25, 1.))), x.inputs[0]); L(h.outputs[0], x.inputs[1]); L(d.outputs[0], x.inputs[2]); o = N("ShaderNodeOutputMaterial"); o.target = "CYCLES"; L(x.outputs[0], o.inputs[0])
    # Eevee kan de haarverstrooiing niet volgen en maakt de vacht bijna zwart. Daar geldt een gewone stof met de kleur die Cycles laat zien.
    e = N("ShaderNodeValToRGB"); L(pig, e.inputs[0]); c = e.color_ramp; c.elements[0].position = 0.; c.elements[0].color = (.30, .20, .115, 1); c.elements[1].position = .95; c.elements[1].color = (.022, .013, .009, 1)
    for p_, k_ in ((.25, (.165, .098, .052, 1)), (.5, (.085, .047, .025, 1)), (.75, (.042, .023, .013, 1))): c.elements.new(p_).color = k_
    w = N("ShaderNodeBsdfPrincipled"); w.inputs["Roughness"].default_value = .55; w.inputs["Specular IOR Level"].default_value = .25; L(e.outputs[0], w.inputs["Base Color"]); ow = N("ShaderNodeOutputMaterial"); ow.target = "EEVEE"; L(w.outputs[0], ow.inputs[0]); m.diffuse_color = (.10, .055, .032, 1); return m
