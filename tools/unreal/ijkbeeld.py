"""Vergelijkingsbeelden uit Blender (Cycles) met precies de camera's en het licht die Unreal ook krijgt. Slaat niets op.

blender -b DIER-bak-vol.blend --python-exit-code 1 -P tools/unreal/ijkbeeld.py -- UITMAP profiel.json --beelden zij,oog [--licht dag|laag|wolk] [--breed 960] [--samples 48] [--kaal]
Camera's en lichtstanden staan in het profiel (cameras, licht). Zon in lux/pi-eenheden en een egale hemel zijn in beide programma's hetzelfde te maken.
"""
import argparse, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dier")); sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("profiel"); p.add_argument("--beelden", default="zij"); p.add_argument("--licht", default="dag"); p.add_argument("--breed", type=int, default=960); p.add_argument("--samples", type=int, default=48); p.add_argument("--kaal", action="store_true")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); P = json.loads(Path(a.profiel).read_text(encoding="utf8")); uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; R = sc.render; R.engine = "CYCLES"
    for c in bpy.data.collections:
        if c.name not in sc.collection.children and c.objects: sc.collection.children.link(c)
    import huid_uit; huid_uit.oogrust(P)
    if a.kaal: [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "CURVES"]
    import apparaat; from beeld import eindinstelling; app = apparaat.kies(sc, None); eindinstelling(sc, a.samples, .02, 0., 1.25, True, app["apparaat"] != "CPU")
    l = P["licht"][a.licht]; w = bpy.data.worlds.new("ijk"); w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*l["hemel"], 1); b.inputs[1].default_value = 1; sc.world = w
    z = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); z.data.energy = l["zon"]; z.data.color = l["zonkleur"]; z.data.angle = np.radians(l["zonbreed"]); z.rotation_euler = Vector(l["zonrichting"]).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(z)
    m = bpy.data.meshes.new("grond"); m.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("grond", m); s = bpy.data.materials.new("grond"); s.use_nodes = True; q = next(n for n in s.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (*l["grond"], 1); q.inputs["Roughness"].default_value = .9; q.inputs["Specular IOR Level"].default_value = .1; m.materials.append(s); sc.collection.objects.link(g)
    V = sc.view_settings; V.view_transform = "AgX"; V.look = "None"; V.exposure = l["belichting"]; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; cam.data.clip_end = 300
    for n in a.beelden.split(","):
        r, doel, br, hv, f = P["cameras"][n]; r = Vector(r).normalized(); cam.data.lens = f; cam.location = Vector(doel) + r * br * f / 36; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler(); R.resolution_x = a.breed; R.resolution_y = int(a.breed * hv) // 2 * 2; t = time.time(); R.filepath = str(uit / f"b_{n}_{a.licht}.png"); bpy.ops.render.render(write_still=True); print("IJK", n, a.licht, round(time.time() - t, 1), "s", flush=True)


main()
