"""Winterlicht: een berekende hemel met zon, plus dunne sluierbewolking. Geen HDRI."""
import bpy, numpy as np
from mathutils import Vector
from stoffen import Net
import kleur


def richting(hoek, hoogte):
    """hoek in graden, tegen de klok in vanaf +x; hoogte in graden boven de horizon."""
    a, h = np.radians(hoek), np.radians(hoogte); return (float(np.cos(h) * np.cos(a)), float(np.cos(h) * np.sin(a)), float(np.sin(h)))


def hemel(sc, p):
    w = bpy.data.worlds.new("winterhemel"); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = Net(t); sky = N.knoop("TexSky", None, dict(sky_type="MULTIPLE_SCATTERING", sun_disc=False, sun_elevation=float(np.radians(p["hoogte"])), sun_rotation=float(np.radians(90 - p["hoek"])), altitude=300., air_density=p.get("lucht", 1.), aerosol_density=p.get("stof", .6), ozone_density=p.get("ozon", 1.6))); K = sky.outputs[0]; D = N.v("NORMALIZE", N.knoop("TexCoord", "Generated"), (0, 0, 0)); x = N.knoop("SeparateXYZ", None, i0=D); z = N.r("MAXIMUM", x.outputs[2], .02)
    vlak = N.knoop("CombineXYZ", i0=N.r("DIVIDE", x.outputs[0], N.plus(z, .10)), i1=N.r("DIVIDE", x.outputs[1], N.plus(z, .10)), i2=0.); wolk = N.stap(N.ruis(N.buig(N.rek(vlak, (2.6, .55, 1.), (0, 0, p.get("wolkhoek", .5))), 1.4, .8, 4), 1., 8, ruw=.62), *p["wolk"][:2], 0., p["wolk"][2]); wolk = N.maal(wolk, N.stap(x.outputs[2], .0, .10)); zon = N.r("MAXIMUM", N.knoop("VectorMath", 1, dict(operation="DOT_PRODUCT"), i0=D, i1=richting(p["hoek"], p["hoogte"])), 0.)
    K = N.v("SCALE", K, (0, 0, 0)); K.node.inputs[3].default_value = p["hemel"]; wk = N.meng(N.r("POWER", zon, 6.), p["wolkkleur"], p["wolkzon"]); K = N.meng(wolk, K, wk); waas = N.maal(N.r("EXPONENT", N.maal(N.r("MAXIMUM", x.outputs[2], 0.), -p["waas"][1])), p["waas"][0]); zg = N.maal(N.r("POWER", zon, p["nevel"]["bundel"]), p["nevel"]["warmte"]); wa = N.v("SCALE", N.meng(zg, p["nevel"]["koel"], p["nevel"]["warm"]), (0, 0, 0)); t.links.new(N.maal(p["nevel"]["sterk"], N.plus(1., N.maal(N.r("POWER", zon, p["nevel"]["bundel"]), p["nevel"]["gloed"]))), wa.node.inputs[3]); K = N.meng(waas, K, wa)
    for q in p.get("wolken", ()):      # sluierlagen met een zonkant en een schaduwkant: dezelfde wolk, iets naar de zon toe afgelezen
        def dek(P): return N.stap(N.ruis(N.buig(N.rek(P, (q["maat"] * q["rek"], q["maat"], 1.), (0, 0, q["hoek"])), .8, .55, 4), 1., 8, ruw=q.get("ruw", .58)), q["van"], q["tot"], 0., 1.)
        a = np.radians(p["hoek"]); s_ = q["maat"] * .16; hier = dek(vlak); zonk = dek(N.v("ADD", vlak, (float(np.cos(a)) * s_, float(np.sin(a)) * s_, 0.))); licht_ = N.r("EXPONENT", N.maal(zonk, -q.get("schaduw", 1.6))); wk = N.meng(licht_, q["donker"], N.meng(N.r("POWER", zon, 4.), q["licht"], q["gloed"])); K = N.meng(N.maal(hier, q["dicht"], N.stap(x.outputs[2], q.get("laag", .015), q.get("laag", .015) + .09)), K, wk)
    if p.get("bank"):      # grote, zachte wolkenpartij buiten beeld: vult schaduwen en spiegelt in het oog
        q = p["bank"]; h = N.r("MAXIMUM", N.knoop("VectorMath", 1, dict(operation="DOT_PRODUCT"), i0=D, i1=richting(q["hoek"], q["hoogte"])), 0.); r_ = float(np.cos(np.radians(q["breed"]))); vlok = N.stap(N.ruis(N.buig(D, .5, .3), .35, 5, ruw=.6), .30, .62, .35, 1.); K = N.v("ADD", K, N.v("MULTIPLY", N.maal(N.stap(h, r_ - .10, min(r_ + .16, .999)), vlok, q["sterk"]), q["kleur"]))
    b = N.knoop("Background", Color=K, Strength=1.); o = N.knoop("OutputWorld", None); t.links.new(b, o.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 1024; sc.world = w
    if p["zon"]: l = bpy.data.lights.new("winterzon", "SUN"); l.energy = p["zon"]; l.color = p["zonkleur"]; l.angle = float(np.radians(p.get("zonmaat", .6))); z = bpy.data.objects.new("winterzon", l); z.rotation_euler = Vector(richting(p["hoek"], p["hoogte"])).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(z)
    kleur.instellen(sc, p)
