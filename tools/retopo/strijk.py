"""Close-ups met neutraal grijs en scherp strijklicht, of als probleemkaart. Vaste camera's, dus voor en na zijn te vergelijken.

blender -b BESTAND.blend -P tools/retopo/strijk.py -- UITMAP [--hoeken a,b] [--kaart DIAGNOSE.npz] [--frame 10] [--breed 640]
Kaart: rood = echte fout, geel = contact, blauw = verborgen, paars = meetfout.
"""
import argparse, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import apparaat

# kijkrichting, doelpunt in meter, breedte in meter, kant van het strijklicht in graden (0 = rechts, 90 = boven)
H = {"punt": ((.55, -1, .6), (-2.21, 0, .40), .34, 150), "punt_zij": ((.1, -1, .1), (-2.24, 0, .42), .30, 60), "punt_achter": ((1, -.25, .75), (-2.24, 0, .40), .30, 130),
     "oog": ((-.35, -1, .1), (-1.88, -.35, 2.545), .22, 120), "oog_rechts": ((-.35, 1, .1), (-1.88, .35, 2.545), .22, 60),
     "oor_boven": ((-.45, -1, .15), (-1.42, -.46, 2.80), .26, 150), "oor_onder": ((-.45, -1, .0), (-1.40, -.47, 2.46), .22, 30), "oor_achter": ((.8, -1, .1), (-1.40, -.46, 2.62), .55, 60), "oor_rechts": ((-.45, 1, .05), (-1.42, .46, 2.62), .55, 60),
     "kas_zij": ((-.65, -1, 0), (-2.18, -.24, 1.92), .34, 100), "kas_voor": ((-1, -.3, 0), (-2.20, -.22, 1.95), .40, 100), "kas_onder": ((-.6, -.45, -.8), (-2.18, -.22, 1.90), .36, 100),
     "staart": ((1, -.55, .12), (1.80, -.05, 1.78), .75, 150), "staart_zij": ((.35, -1, 0), (1.80, -.05, 1.74), .60, 100), "staart_onder": ((.7, -.5, -.7), (1.78, -.04, 1.74), .60, 100),
     "slurf_heel": ((-.3, -1, .12), (-2.6, 0, 1.7), 3.0, 120), "kas_buig": ((-.5, -1, .3), (-2.25, -.2, 1.98), .55, 100), "bil": ((1, -.8, .1), (1.5, -.2, 1.5), 1.7, 120)}
p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--hoeken", default=",".join(k for k in H if k not in ("slurf_heel", "kas_buig", "bil"))); p.add_argument("--kaart"); p.add_argument("--v005", action="store_true"); p.add_argument("--frame", type=int); p.add_argument("--breed", type=int, default=640); p.add_argument("--samples", type=int, default=12)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; o = bpy.data.objects["mammoet_huid"]; mr = o.modifiers["Multires"]
if a.frame: sc.frame_set(a.frame)
mr.show_viewport = True; mr.levels = mr.render_levels = mr.total_levels; bpy.context.view_layer.update()
d = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new("kijkhuid", d); sc.collection.objects.link(q); o.hide_render = True; d.shade_smooth()
if a.v005: q.hide_render = True; q = bpy.data.objects["v005_huid"]; q.hide_render = False; d = q.data
mat = bpy.data.materials.new("neutraal"); mat.use_nodes = True; T = mat.node_tree; b = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.4, .4, .4, 1); b.inputs["Roughness"].default_value = .6
donker = mat.copy(); next(n for n in donker.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.16, .15, .14, 1)
if a.kaart:
    s = np.load(a.kaart)["soort"]; K = np.array([(.42, .42, .42), (.45, .1, .6), (.05, .2, .8), (.9, .6, .02), (.85, .02, .02)]); c = d.color_attributes.new("soort", "FLOAT_COLOR", "CORNER"); c.data.foreach_set("color", np.repeat(np.c_[K[s], np.ones(len(s))], 4, 0).astype(np.float32).ravel()); n = T.nodes.new("ShaderNodeAttribute"); n.attribute_name = "soort"; T.links.new(n.outputs["Color"], b.inputs["Base Color"])
d.materials.clear(); d.materials.append(mat)
for r in bpy.data.objects:
    if r.type == "MESH" and r not in (o, q):
        for i in range(len(r.data.materials)): r.data.materials[i] = donker
    if r.type == "LIGHT": r.hide_render = True
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .55, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7 if a.kaart else .4; sc.world = w
zon = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); zon.data.energy = 1.5 if a.kaart else 4.5; zon.data.angle = .01; sc.collection.objects.link(zon); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.type = "ORTHO"; cam.data.clip_start = .001; sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "CYCLES"; apparaat.kies(sc); sc.cycles.samples = a.samples; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = a.breed; sc.render.resolution_y = int(a.breed * .85); sc.render.resolution_percentage = 100
for n in a.hoeken.split(","):
    r, doel, br, lk = H[n]; r = Vector(r).normalized(); R = (-r).to_track_quat("-Z", "Y").to_matrix(); cam.location = Vector(doel) + r * (5 if br > .8 else .45); cam.rotation_euler = R.to_euler(); cam.data.ortho_scale = br
    h = np.radians(lk); l = R @ Vector((np.cos(h), np.sin(h), .32)); zon.rotation_euler = l.to_track_quat("Z", "Y").to_euler(); sc.render.filepath = str(uit / (n + ".png")); bpy.ops.render.render(write_still=True)
