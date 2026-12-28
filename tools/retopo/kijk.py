"""Snelle controlebeelden met Workbench: klei, basisnet over de vorm, of de verlieskaart.

blender -b BESTAND.blend -P tools/retopo/kijk.py -- UITMAP --hoeken kop,oog [--soort klei|draad|verlies|v005] [--laag 2] [--frame 1] [--breed 800]
"""
import argparse, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector

# naam: kijkrichting, doelpunt, beeldbreedte in meter, hoogte/breedte
H = {"zij": ((0, -1, .05), (-.35, 0, 1.6), 5.4, .72), "drie": ((-1, -1, .2), (-.6, 0, 1.6), 5.2, .8), "achter": ((1, -.85, .2), (-.2, 0, 1.55), 4.8, .8), "buik": ((0, -.35, -1), (.1, 0, 1), 4.4, .6),
     "kop": ((-.4, -1, .1), (-1.8, 0, 2.3), 1.9, .9), "oog": ((-.35, -1, .1), (-1.91, -.35, 2.55), .4, .9), "oor": ((-.45, -1, .05), (-1.42, -.42, 2.62), .8, .9), "oorachter": ((.8, -1, .1), (-1.42, -.42, 2.62), .8, .9),
     "kas": ((-.65, -1, 0), (-2.08, -.3, 1.95), .75, .9), "mond": ((-.3, -.6, -1), (-1.9, 0, 1.95), 1.2, .9), "kin": ((-.15, -1, -.25), (-1.9, 0, 1.95), 1.0, .9), "tip": ((.55, -1, .6), (-2.17, 0, .38), .5, .9),
     "voorpoot": ((-.35, -1, .05), (-.8, -.45, .9), 1.9, 1), "elleboog": ((.8, -1, -.1), (-.75, -.45, 1.0), 1.5, 1), "achterpoot": ((.25, -1, .05), (1.15, -.4, .9), 2.0, 1), "knie": ((1, -.7, .1), (1.15, -.4, 1.0), 1.6, 1),
     "voet": ((-1, -.6, .2), (-.95, -.47, .25), 1.1, .8), "slurf": ((-.3, -1, .12), (-2.6, 0, 1.7), 3.8, .8), "slurfonder": ((-.5, -.7, -.5), (-2.4, 0, 1.7), 2.2, .8), "staart": ((1, -.5, .12), (1.7, 0, 1.75), 2.0, 1)}
p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--hoeken", default="zij"); p.add_argument("--soort", default="klei"); p.add_argument("--laag", type=int, default=9); p.add_argument("--frame", type=int); p.add_argument("--breed", type=int, default=800); p.add_argument("--draad", type=float)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; o = bpy.data.objects["mammoet_huid"]; mr = o.modifiers["Multires"]; v = bpy.data.objects.get("v005_huid")
if a.frame: sc.frame_set(a.frame)
mr.render_levels = min(a.laag, mr.total_levels); sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.color_type = "OBJECT"; sc.world = bpy.data.worlds.new("kijk"); sc.world.color = (.25, .27, .3)
for q in bpy.data.objects: q.color = (.72, .66, .6, 1)
lijn = None
if a.soort == "draad":
    mr.render_levels = 0; lijn = o.copy(); sc.collection.objects.link(lijn); lijn.color = (.03, .05, .09, 1); w = lijn.modifiers.new("draad", "WIREFRAME"); w.use_even_offset = False
if a.soort in ("v005", "verlies"): o.hide_render = True; v.hide_render = False
if a.soort == "verlies":
    n = len(v.data.vertices); d = np.empty(n, np.float32); v.data.attributes["verlies_mm"].data.foreach_get("value", d); t = np.clip(d / 5, 0, 1); K = np.array([(.10, .20, .45), (.15, .55, .55), (.85, .80, .25), (.80, .10, .08)])   # 0, 1,7, 3,3 en 5 mm of meer
    k = np.stack([np.interp(t, np.linspace(0, 1, 4), K[:, i]) for i in range(3)] + [np.ones(n)], -1); c = v.data.color_attributes.new("verlieskleur", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", k.astype(np.float32).ravel()); v.data.color_attributes.active_color = c; v.data.color_attributes.render_color_index = v.data.color_attributes.find("verlieskleur"); sh.color_type = "VERTEX"; sh.show_cavity = False
cam = bpy.data.objects.new("kijkcamera", bpy.data.cameras.new("kijkcamera")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
for n in a.hoeken.split(","):
    r, doel, b, hv = H[n]; r = Vector(r).normalized(); cam.location = Vector(doel) + r * 10; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = b
    if lijn: lijn.modifiers["draad"].thickness = a.draad or b / 420
    sc.render.resolution_x = a.breed; sc.render.resolution_y = int(a.breed * hv); sc.render.filepath = str(uit / ("%s.png" % n)); bpy.ops.render.render(write_still=True)
