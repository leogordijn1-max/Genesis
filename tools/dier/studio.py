"""Maakt een studiobestand: vaste camera, softboxen en eindrenderinstellingen. Openen, F12 drukken, klaar.

blender -b DIER.blend --python-exit-code 1 -P tools/dier/studio.py -- models/local/studio-v014.blend [hoek] [samples]
"""
import sys
from pathlib import Path
import bpy
from mathutils import Vector
W = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(W), str(W / "dier"), str(W / "vacht")]
import apparaat, beeld, weergave

arg = sys.argv[sys.argv.index("--") + 1:]; uit = Path(arg[0]).resolve(); hoek = arg[1] if len(arg) > 1 else "cinema"; sc = bpy.context.scene; R = sc.render
if uit.exists() and "werk" not in uit.stem: raise SystemExit(f"{uit.name} bestaat al")
voor = set(bpy.data.objects); R.engine = "CYCLES"; print("APPARAAT", apparaat.kies(sc, None)); beeld.eindinstelling(sc, int(arg[2]) if len(arg) > 2 else 384, .01, .55, 3.); beeld.licht(sc, "studio")
r, doel, br, hv, f, dia = beeld.H[hoek]; r = Vector(r).normalized(); doel = Vector(doel); af = br * f / 36; c = bpy.data.cameras.new("Studiocamera"); cam = bpy.data.objects.new("Studiocamera", c); sc.collection.objects.link(cam); sc.camera = cam; c.lens = f; c.clip_start = .03; c.clip_end = 200; cam.location = doel + r * af; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update(); ok, loc, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.location, -r); c.dof.use_dof = True; c.dof.focus_distance = (loc - cam.location).length if ok else af; c.dof.aperture_fstop = dia; R.resolution_x = 1920; R.resolution_y = int(1920 * hv) // 2 * 2
coll = bpy.data.collections.new("STUDIO"); sc.collection.children.link(coll)
for o in set(bpy.data.objects) - voor: [k.objects.unlink(o) for k in list(o.users_collection)]; coll.objects.link(o)
R.filepath = "//../../renders/studio/mammoet_"; R.image_settings.file_format = "PNG"; R.use_lock_interface = True; weergave.kies("Final Render", sc)
bpy.ops.wm.save_as_mainfile(filepath=str(uit), compress=True); print("KLAAR", uit.name)
