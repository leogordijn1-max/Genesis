"""Previewprofielen voor de vacht in het werkvenster. De render blijft altijd op 100%.

Eén keuzelijst op de scène (Scene Properties > Custom Properties > Vachtweergave) stuurt alle lagen via drivers. Dat werkt zonder scripts toe te staan.
Met tools/kijkvenster.py verschijnen dezelfde vier keuzes als knoppen in de zijbalk (N) onder 'Vacht'.
Bij weinig haren wordt elke haar in het werkvenster dikker getekend, zodat de vacht toch dekt.
"""
import bpy

SLEUTEL = "Vachtweergave"
PROFIELEN = (("Performance", .03, 13.), ("Balanced", .10, 8.), ("Quality", .25, 4.5), ("Final Render", .03, 13.))      # naam, deel van de haren in het werkvenster, dikte
# Final Render: F12 rekent met 100%. Het werkvenster zakt dan naar 3%, want alle 5,2 miljoen haren vragen daar naar schatting 35 GB videogeheugen.
LABEL = ("Performance (3%)", "Balanced (10%)", "Quality (25%)", "Final Render (100% bij F12)")


def lagen(): return [o for o in bpy.data.objects if o.type == "CURVES" and o.name.startswith("vacht_")]


def kies(naam, sc=None):
    sc = sc or bpy.context.scene; sc[SLEUTEL] = [p[0] for p in PROFIELEN].index(naam); sc.update_tag(); [o.update_tag() for o in lagen()]


def formule(i): return " else ".join(f"{q[i]} if p < {j + 1}" for j, q in enumerate(PROFIELEN[:-1])) + f" else {PROFIELEN[-1][i]}"


def lichte_huid(stof="mammoet_huid", masker="vacht_d_wol"):
    """Aparte, eenvoudige huid voor Eevee. De volle huidstof kost in het werkvenster het meeste rekenwerk en schijnt licht door een dunne preview heen.
    Waar vacht groeit is deze huid zo donker als de schaduw onder de haren. De Cycles-uitgang blijft dezelfde."""
    t = bpy.data.materials[stof].node_tree; u = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); u.target = "CYCLES"; N = t.nodes.new; L = t.links.new
    a = N("ShaderNodeAttribute"); a.attribute_name = masker; r = N("ShaderNodeMapRange"); r.inputs[2].default_value = .5; L(a.outputs["Fac"], r.inputs[0]); m = N("ShaderNodeMix"); m.data_type = "RGBA"; L(r.outputs[0], m.inputs[0]); m.inputs[6].default_value = (.085, .062, .050, 1); m.inputs[7].default_value = (.030, .018, .011, 1)
    b = N("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = .75; b.inputs["Specular IOR Level"].default_value = .2; L(m.outputs[2], b.inputs["Base Color"]); e = N("ShaderNodeOutputMaterial"); e.target = "EEVEE"; L(b.outputs[0], e.inputs[0])


def bouw(sc, standaard="Balanced", stof="mammoet_huid"):
    lichte_huid(stof)
    sc[SLEUTEL] = 1; sc.id_properties_ui(SLEUTEL).update(items=[(n.upper().replace(" ", "_"), LABEL[i], f"{d:.0%} van de haren in het werkvenster", "NONE", i) for i, (n, d, _) in enumerate(PROFIELEN)], default=1, description="Haren in het werkvenster; de render blijft 100%"); kies(standaard, sc)
    for o in lagen():
        m = o.modifiers[0]
        for naam, i in (("Wortels: Weergave", 1), ("Dikte: Werkvenster", 2)):
            s = next(q for q in m.node_group.interface.items_tree if q.item_type == "SOCKET" and q.in_out == "INPUT" and q.name == naam); pad = f'modifiers["{m.name}"].properties.inputs.{s.identifier}.value'; o.driver_remove(pad); d = o.driver_add(pad).driver; d.type = "SCRIPTED"; v = d.variables.new(); v.name = "p"; v.type = "SINGLE_PROP"; v.targets[0].id_type = "SCENE"; v.targets[0].id = sc; v.targets[0].data_path = f'["{SLEUTEL}"]'; d.expression = formule(i)
    sc.render.hair_type = "STRIP"
