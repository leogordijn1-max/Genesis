"""Detail van het zware, goedgekeurde net naar de normaalkaart van een lichter net met dezelfde UV's. Geen stralen of kooi: beide netten delen elke plek op de kaart.

blender -b --factory-startup --python-exit-code 1 -P tools/rig/bak_normaal.py -- KAARTENMAP HUID.usdc LAGEN.npz LAAG MAAT TEGEL...

1. zwaar net + zijn normaalkaart -> normalen in objectruimte (tijdelijk, met komma's)
2. die kaart op het lichte net in dezelfde stand -> normaalkaart in raakruimte, T_<tegel>_anim_normaal.png (groen omlaag, zoals Unreal verwacht)
"""
import sys, time
from pathlib import Path
import bpy, numpy as np


def main():
    uit, usdc, lagen, laag, maat, *tegels = sys.argv[sys.argv.index("--") + 1:]; uit = Path(uit).resolve(); maat = int(maat); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; bpy.ops.wm.usd_import(filepath=str(Path(usdc).resolve())); H = next(o for o in bpy.data.objects if o.type == "MESH"); d = H.data; G = np.load(lagen); i, F = G[f"i{laag}"], G[f"f{laag}"]; V = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    Q = np.empty(len(d.loops), np.int32); d.loops.foreach_get("vertex_index", Q); Q = Q.reshape(-1, 4); u = np.empty(len(d.loops) * 2, np.float32); d.uv_layers[0].data.foreach_get("uv", u); u = u.reshape(-1, 4, 2); mi = np.empty(len(d.polygons), np.int32); d.polygons.foreach_get("material_index", mi); zwaar = G[f"c{laag}"]; hoek = i[F]
    # laag 4: elk vlak van laag 3 geeft vier vlakken op volgorde; het vlak met onze hoek erin heeft de goede uv
    k = zwaar[:, :, None] * 4 + np.arange(4); m = Q[k] == hoek[:, :, None, None]; assert m.any((2, 3)).all(), "volgorde van de vlakken wijkt af"; a = m.reshape(*m.shape[:2], -1).argmax(2); uv = u[k[np.arange(len(F))[:, None], np.arange(4)[None], a // 4], a % 4]; mat = mi[zwaar[:, 0] * 4]
    l = bpy.data.meshes.new("licht"); l.from_pydata(V[i].tolist(), [], F.tolist()); l.shade_smooth(); l.uv_layers.new(name="st").data.foreach_set("uv", uv.ravel()); L = bpy.data.objects.new("licht", l); sc.collection.objects.link(L); namen = [m_.name for m_ in d.materials]; print("NORMAAL", namen, len(F)); np.savez_compressed(uit / f"uv_laag{laag}.npz", uv=uv, mat=mat, namen=np.array(namen))
    for t in tegels:
        j = next(n for n, x in enumerate(namen) if t in x); beeld = bpy.data.images.new("obj", maat, maat, alpha=False, float_buffer=True); beeld.colorspace_settings.name = "Non-Color"; klaar = bpy.data.images.new("raak", maat, maat, alpha=False); klaar.colorspace_settings.name = "Non-Color"
        for o, bron, doel, ruimte in ((H, str(uit / f"T_{t}_normaal.png"), beeld, "OBJECT"), (L, beeld, klaar, "TANGENT")):
            o.data.materials.clear()
            for n, x in enumerate(namen):
                q = bpy.data.materials.new("b"); T = q.node_tree; b = next(y for y in T.nodes if y.type == "BSDF_PRINCIPLED"); im = T.nodes.new("ShaderNodeTexImage"); im.image = doel if n == j else bpy.data.images.new("leeg", 8, 8); o.data.materials.append(q)
                if n == j:
                    s = T.nodes.new("ShaderNodeTexImage"); s.image = bpy.data.images.load(bron if isinstance(bron, str) else str(uit / f"_{t}_obj.exr")); s.image.colorspace_settings.name = "Non-Color"; nm = T.nodes.new("ShaderNodeNormalMap"); nm.space = "OBJECT" if ruimte == "TANGENT" else "TANGENT"
                    if ruimte == "OBJECT": e, c = T.nodes.new("ShaderNodeSeparateColor"), T.nodes.new("ShaderNodeCombineColor"); f = T.nodes.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1; T.links.new(s.outputs[0], e.inputs[0]); T.links.new(e.outputs[0], c.inputs[0]); T.links.new(e.outputs[1], f.inputs[1]); T.links.new(f.outputs[0], c.inputs[1]); T.links.new(e.outputs[2], c.inputs[2]); T.links.new(c.outputs[0], nm.inputs["Color"])
                    else: T.links.new(s.outputs[0], nm.inputs["Color"])
                    T.links.new(nm.outputs[0], b.inputs["Normal"])
                T.nodes.active = im
            o.data.polygons.foreach_set("material_index", mi if o == H else mat); H.hide_render = o != H; L.hide_render = o != L; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.use_selected_to_active = False; bpy.ops.object.bake(type="NORMAL", normal_space=ruimte, **(dict(normal_g="NEG_Y") if ruimte == "TANGENT" else {}), margin=16, use_clear=True); print("NORMAAL", t, ruimte, round(time.time() - t0), "s", flush=True)
            if ruimte == "OBJECT": tus = uit / f"_{t}_obj.exr"; beeld.filepath_raw = str(tus); beeld.file_format = "OPEN_EXR"; beeld.save()          # Cycles leest het resultaat pas terug vanaf schijf
        klaar.filepath_raw = str(uit / f"T_{t}_anim_normaal.png"); klaar.file_format = "PNG"; klaar.save(); a = np.empty(maat * maat * 4, np.float32); klaar.pixels.foreach_get(a); a = a.reshape(maat, maat, 4)[::16, ::16, :3]; print("NORMAAL", t, "gemiddeld", a.mean((0, 1)).round(3), "blauw p1", np.percentile(a[..., 2], 1).round(3)); bpy.data.images.remove(beeld); (uit / f"_{t}_obj.exr").unlink()
    print("NORMAAL klaar", round(time.time() - t0), "s")


if __name__ == "__main__": main()
