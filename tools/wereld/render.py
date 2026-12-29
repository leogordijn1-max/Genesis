"""Rendert een bewaard wereldbestand zoals F12 dat doet, met meting en noodrem.

blender -b WERELD.blend --python-exit-code 1 -P tools/wereld/render.py -- UIT.png [--breed 1920] [--samples 256] [--regio x0,x1,y0,y1] [--zonder VERZAMELING,...]
Slaat het .blend-bestand niet op.
"""
import argparse, json, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent)); import scene, apparaat

p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--breed", type=int, default=0); p.add_argument("--samples", type=int, default=0); p.add_argument("--regio", default=""); p.add_argument("--zonder", default=""); p.add_argument("--exr", action="store_true", help="ook lineair, met diepte en mist, voor lokale nabewerking"); a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); sc = bpy.context.scene; R = sc.render; app = apparaat.kies(sc)
if a.breed: R.resolution_y = int(R.resolution_y * a.breed / R.resolution_x) // 2 * 2; R.resolution_x = a.breed
if a.samples: sc.cycles.samples = a.samples
for c in filter(None, a.zonder.split(",")): bpy.data.collections[c].hide_render = True
if a.regio: R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = map(float, a.regio.split(","))
if a.exr:
    vl = sc.view_layers[0]; vl.use_pass_z = vl.use_pass_mist = True; sc.world.mist_settings.start = 5; sc.world.mist_settings.depth = 15000
uit = Path(a.uit).resolve(); uit.parent.mkdir(parents=True, exist_ok=True); R.filepath = str(uit); M = scene.meet(lambda: bpy.ops.render.render(write_still=not a.exr)); 
if a.exr:
    r_ = bpy.data.images["Render Result"]; r_.save_render(str(uit), scene=sc); I = R.image_settings; I.media_type = "MULTI_LAYER_IMAGE"; I.file_format = "OPEN_EXR_MULTILAYER"; I.color_depth = "16"; I.exr_codec = "DWAA"; r_.save_render(str(uit.with_suffix(".exr")), scene=sc)
js = uit.parent / "meting.json"; J = json.loads(js.read_text()) if js.exists() else {}; J[uit.stem] = {**M, "breed": R.resolution_x, "samples": sc.cycles.samples, "bestand": Path(bpy.data.filepath).stem, "apparaat": app["apparaat"]}; js.write_text(json.dumps(J, indent=1)); print("BEELD", uit.name, M, flush=True)
