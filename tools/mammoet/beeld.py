"""Kleirenders van de mammoet uit vaste camerahoeken. Slaat de scène niet op.

blender -b BESTAND.blend --python-exit-code 1 -P tools/mammoet/beeld.py -- UITMAP [--hoeken a,b] [--breed 960] [--samples 24] [--silhouet]
"""
import argparse, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--hoeken", default=""); p.add_argument("--breed", type=int, default=960)
p.add_argument("--samples", type=int, default=24); p.add_argument("--silhouet", action="store_true")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True)
S = 3.2 / 451.5
ZIJ = ((470 - 600) * S, 0, 228 * S); ZB = 900 * S; VB = 510 * S; VM = (0, 0, 226 * S)        # midden van het zijaanzicht van blad 01
# naam: kijkrichting vanaf het doel, doel, beeldbreedte in m (orthografisch) of brandpunt in mm, hoogte/breedte
H = {
    "zij_links": ((0, -1, 0), ZIJ, ZB, .56), "zij_rechts": ((0, 1, 0), ZIJ, ZB, .56),
    "voor": ((-1, 0, 0), VM, VB, 1), "achter": ((1, 0, 0), VM, VB, 1),
    "boven": ((0, 0, 1), ((470 - 600) * S, 0, 1.6), 6.4, .5),
    "driekwart_voor": ((-1, -1, .22), (-.9, 0, 1.55), "55", .75), "driekwart_achter": ((1, -.85, .25), (-.3, 0, 1.5), "55", .75),
    "laag_voor": ((-1, -.55, -.10), (-.9, 0, 1.55), "55", .75),
    "kop": ((-.55, -1, .12), (-1.75, 0, 2.35), "120", .85), "kop_zij": ((0, -1, 0), (-1.75, 0, 2.3), 2.1, 1),
    "kop_voor": ((-1, 0, .05), (-1.9, 0, 2.2), 2.1, 1), "voet": ((-.8, -1, .25), (-.85, -.45, .35), "110", .75),
    "achterhand": ((.75, -1, .1), (1.1, -.2, 1.35), "90", .9), "slurftip": ((-.5, -1, .1), (-2.33, 0, .4), 1.0, 1),
    "oog": ((-.35, -1, .10), (-1.91, -.35, 2.55), .62, .8), "slagtandbasis": ((-.65, -1, .0), (-2.08, -.30, 1.92), .95, .9),
    "slagtandbasis_voor": ((-1, -.12, .02), (-2.1, 0, 1.95), 1.15, .8), "oor": ((-.35, -1, .05), (-1.46, -.42, 2.62), .85, .95),
    "slurf_zij": ((-.45, -1, .05), (-2.36, 0, 1.15), 2.5, 1.15), "slurf_voor": ((-1, -.25, .03), (-2.36, 0, 1.15), 2.5, 1.15),
    "tip": ((.55, -1, .45), (-2.17, 0, .38), .55, .9), "voet_voor": ((-1, -.55, .2), (-.95, -.47, .28), 1.25, .75), "voet_achter": ((.3, -1, .12), (1.2, -.36, .42), 1.5, .8),
    "voorpoot": ((-.3, -1, .05), (-.75, -.5, 1.0), 2.4, 1.0), "staart": ((1, -.5, .12), (1.7, 0, 1.75), 2.0, 1.0),
    "schouder": ((-.25, -1, .15), (-.6, -.5, 1.8), "80", .85),
}
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import apparaat
sc = bpy.context.scene; sc.render.engine = "CYCLES"; apparaat_info = apparaat.kies(sc); sc.cycles.samples = 1 if a.silhouet else a.samples
sc.cycles.use_denoising = not a.silhouet; sc.cycles.max_bounces = 3; sc.render.image_settings.file_format = "PNG"
sc.render.use_persistent_data = True; sc.view_settings.view_transform = "Standard" if a.silhouet else "AgX"
sc.world = w = bpy.data.worlds.new("studio")
if not w.node_tree: w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, 1, 1, 1) if a.silhouet else (.62, .66, .72, 1); bg.inputs[1].default_value = 1 if a.silhouet else .26
for o in list(sc.objects):
    if o.name.startswith("staaf_"): o.hide_render = True
def lamp(naam, richting, kracht, maat):
    l = bpy.data.lights.new(naam, "AREA"); l.size = maat; l.energy = kracht; o = bpy.data.objects.new(naam, l); sc.collection.objects.link(o); return o, Vector(richting).normalized()
if a.silhouet:
    zwart = bpy.data.materials.new("zwart")
    if not zwart.node_tree: zwart.use_nodes = True
    t = zwart.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (0, 0, 0, 1)
    t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); bpy.context.view_layer.material_override = zwart
else:
    bpy.ops.mesh.primitive_plane_add(size=60); v = bpy.context.object; v.name = "GROUND"
    m = bpy.data.materials.new("vloer"); m.node_tree or setattr(m, "use_nodes", True)
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.42, .42, .43, 1); v.data.materials.append(m)
    lampen = [lamp("sleutel", (0, 0, 1), 760, 2.5), lamp("vul", (0, 0, 1), 90, 6), lamp("rand", (0, 0, 1), 620, 2.5)]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 200
tijd = {}
for naam in (a.hoeken.split(",") if a.hoeken else [k for k in H if k not in ("slurftip", "schouder", "kop_voor")]):
    r, doel, maat, hv = H[naam]; r = Vector(r).normalized(); doel = Vector(doel)
    if isinstance(maat, str):
        cam.data.type = "PERSP"; cam.data.lens = float(maat); breed = {"55": 6.6, "120": 2.7, "110": 1.7, "90": 3.2, "80": 3.0}[maat]
        afst = breed * float(maat) / 36
    else: cam.data.type = "ORTHO"; cam.data.ortho_scale = maat; afst = 12
    cam.location = doel + r * afst; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler()
    if cam.location.z < .12: cam.location.z = .12
    sc.render.resolution_x, sc.render.resolution_y = a.breed, int(a.breed * hv) // 2 * 2
    if not a.silhouet:
        rechts = Vector((0, 1, 0)) if naam == "boven" else r.cross(Vector((0, 0, 1))).normalized() * -1
        for (o, _), (z, h, k) in zip(lampen, ((-.9, 1.2, .75), (1.1, .25, .8), (.7, .9, -.9))):
            d = (rechts * z + Vector((0, 0, 1)) * h + r * k).normalized(); o.location = Vector((-.4, 0, 1.5)) + d * 7
            o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        v.hide_render = naam == "boven"
    sc.render.filepath = str(uit / (naam + ".png")); t = time.time(); bpy.ops.render.render(write_still=True); tijd[naam] = round(time.time() - t, 1)
(uit / "tijden.json").write_text(json.dumps(dict(blender=bpy.app.version_string, apparaat=apparaat_info, breed=a.breed, samples=sc.cycles.samples, seconden=tijd), indent=2))
