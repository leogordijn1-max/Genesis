"""Proef: bakt een hoogtekaart en een normal map van v005 op de nieuwe UV's, om de route naar displacement te controleren.

blender -b HUID.blend --python-exit-code 1 -P tools/retopo/baktest.py -- UITMAP [pixels]
"""
import sys, time
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import apparaat


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; map_ = Path(a[0]).resolve(); map_.mkdir(parents=True, exist_ok=True); px = int(a[1]) if len(a) > 1 else 2048
    o, bron = bpy.data.objects["mammoet_huid"], bpy.data.objects["v005_huid"]; bron.hide_render = False; bron.hide_select = False; bron.hide_set(False); mr = o.modifiers["Multires"]
    mr.levels = mr.render_levels = 1; sc = bpy.context.scene; sc.render.engine = "CYCLES"; apparaat.kies(sc); sc.cycles.samples = 1
    for q in bpy.data.objects: q.select_set(False)
    im = bpy.data.images.new("bak", px, px, alpha=False, float_buffer=False); im.colorspace_settings.name = "Non-Color"
    for m in o.data.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
    bron.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; t = time.time()
    bpy.ops.object.bake(type="NORMAL", use_selected_to_active=True, cage_extrusion=.02, max_ray_distance=.05, margin=8, use_clear=True)
    im.filepath_raw = str(map_ / "normaal_proef.png"); im.file_format = "PNG"; im.save(); p = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(-1, 4)[:, :3]; k = p.sum(1) > .01; n = p[k] * 2 - 1
    print("BAK normal %d px in %.0f s, gevuld %.0f%%, naar buiten %.1f%%" % (px, time.time() - t, 100 * k.mean(), 100 * (n[:, 2] > 0).mean()))


main()
