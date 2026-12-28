"""Vier vaste beelden van een huidvariant, als klei of met materiaal. Zelfde camera, licht en kleurbeheer voor elke variant; slaat niets op in het bestand.

blender -b VARIANT.blend --python-exit-code 1 -P tools/huidstudie/beeld.py -- UITMAP [--hoeken kop,oog,slurf,macro] [--klei] [--stand slurf|oog] [--breed 1200] [--samples 96] [--pixel 1] [--apparaat cpu|optix|cuda]
"""
import argparse, ctypes, json, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import Matrix, Vector

# kijkrichting vanaf het doel, doel in m, beeldbreedte in m, hoogte/breedte, brandpunt in mm, diafragma
H = {"kop": ((-1, -.95, .10), (-1.98, -.05, 2.02), 2.35, .80, 135, 11), "oog": ((-.55, -1, .10), (-1.86, -.37, 2.49), .46, .75, 150, 16), "slurf": ((-.85, -1, .06), (-2.20, -.16, 1.90), .74, .80, 150, 16), "macro": ((-.80, -1, .05), (-2.06, -.30, 2.20), .105, .75, 150, 32),
     "bocht": ((-.35, -1, .10), (-2.60, 0, 1.75), 2.5, .70, 135, 11), "slurfpunt": ((-.4, -1, .15), (-2.32, -.12, .42), .62, .85, 150, 16), "oor": ((-.3, -1, .08), (-1.47, -.42, 2.60), .72, .85, 150, 16)}
p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--hoeken", default="kop,oog,slurf,macro"); p.add_argument("--klei", action="store_true"); p.add_argument("--stand"); p.add_argument("--breed", type=int, default=1200); p.add_argument("--samples", type=int, default=96); p.add_argument("--pixel", type=float, default=1.); p.add_argument("--draden", type=int, default=0); p.add_argument("--apparaat", default="cpu", choices=("cpu", "optix", "cuda"))
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; o = bpy.data.objects["huid"]; R = sc.render; R.engine = "CYCLES"; C = sc.cycles
C.samples = a.samples; C.use_adaptive_sampling = True; C.adaptive_threshold = .02; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.max_bounces = 5; C.diffuse_bounces = 3; C.glossy_bounces = 2; C.transmission_bounces = 2; C.sample_clamp_indirect = 4; C.offscreen_dicing_scale = 8; R.use_persistent_data = False; C.use_auto_tile = True; C.tile_size = 256; R.resolution_percentage = 100
C.device = "CPU"; apparaat = "CPU"
if a.apparaat != "cpu":  # alleen de videokaart, zonder stil terug te vallen op de processor
    cp = bpy.context.preferences.addons["cycles"].preferences; soort = a.apparaat.upper()
    try: cp.compute_device_type = soort; cp.refresh_devices()
    except TypeError: sys.exit(f"FOUT: {soort} is niet beschikbaar in deze Blender of op deze pc")
    for d in cp.devices: d.use = d.type == soort
    kaarten = [d.name for d in cp.devices if d.use]
    if not kaarten: sys.exit(f"FOUT: geen videokaart gevonden voor {soort}")
    C.device = "GPU"; C.denoising_use_gpu = True; apparaat = soort + " " + ", ".join(kaarten)
if a.draden: R.threads_mode = "FIXED"; R.threads = a.draden
o.modifiers["fijn"].adaptive_pixel_size = a.pixel
if a.stand:
    for q in [q for q in bpy.data.objects if q.type == "MESH" and q.data.shape_keys]: q.data.shape_keys.key_blocks[a.stand].value = 1
for m in bpy.data.materials:
    if m.node_tree and "KLEI" in m.node_tree.nodes: m.node_tree.nodes["KLEI"].outputs[0].default_value = float(a.klei)
# licht: lage zon van linksvoor plus open hemel; de camera ziet een rustige, onscherpe achtergrond
w = bpy.data.worlds.new("buiten"); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; sky = N("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"; sky.sun_disc = False; sky.sun_elevation = np.radians(32); sky.sun_rotation = np.radians(200); b1 = N("ShaderNodeBackground"); b1.inputs[1].default_value = .055; b2 = N("ShaderNodeBackground"); tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ"); rp = N("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (.10, .095, .070, 1); rp.color_ramp.elements[0].position = .25; rp.color_ramp.elements[1].color = (.30, .33, .35, 1); rp.color_ramp.elements[1].position = .75; lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMixShader"); out = N("ShaderNodeOutputWorld")
for x, y in ((sky.outputs[0], b1.inputs[0]), (tc.outputs["Window"], sep.inputs[0]), (sep.outputs[1], rp.inputs[0]), (rp.outputs[0], b2.inputs[0]), (lp.outputs["Is Camera Ray"], mx.inputs[0]), (b1.outputs[0], mx.inputs[1]), (b2.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs[0])): t.links.new(x, y)
sc.world = w; zon = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); zon.data.energy = 4.0; zon.data.color = (1, .91, .80); zon.data.angle = np.radians(1.2); zon.rotation_euler = Vector((-.90, -.30, .78)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(zon)
v = bpy.data.meshes.new("grond"); v.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("grond", v); sc.collection.objects.link(g); gm = bpy.data.materials.new("grond"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.17, .15, .11, 1); v.materials.append(gm); g.visible_camera = False
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .05; cam.data.clip_end = 100; dg = bpy.context.evaluated_depsgraph_get()


def piek():
    """Hoogste geheugengebruik van dit proces in MB (Windows)."""
    class T(ctypes.Structure): _fields_ = [("cb", ctypes.c_ulong), ("pf", ctypes.c_ulong)] + [(k, ctypes.c_size_t) for k in ("piek", "nu", "a", "b", "c", "d", "e", "f")]
    x = T(); x.cb = ctypes.sizeof(x); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]; k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(x), x.cb); return round(x.piek / 2 ** 20)


js = uit / "meting.json"; T = json.loads(js.read_text()) if js.exists() else {}
for naam in a.hoeken.split(","):
    r, doel, br, hv, f, dia = H[naam]; r = Vector(r).normalized(); doel = Vector(doel); af = br * f / 36; cam.data.lens = f; cam.location = doel + r * af; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler()
    ok, loc, *_ = sc.ray_cast(dg, cam.location, -r); scherp = (loc - cam.location).length if ok else af
    if naam == "macro": cam.location = loc + r * af; scherp = af
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = scherp; cam.data.dof.aperture_fstop = dia * (1 if br > .2 else 2); R.resolution_x = a.breed; R.resolution_y = int(a.breed * hv) // 2 * 2; s = naam + ("_" + a.stand if a.stand else "") + ("_klei" if a.klei else ""); R.filepath = str(uit / (s + ".png")); t0 = time.time(); bpy.ops.render.render(write_still=True)
    T[s] = dict(seconden=round(time.time() - t0, 1), piek_mb=piek(), breed=a.breed, samples=a.samples, pixel=a.pixel, draden=a.draden, apparaat=apparaat); print("BEELD", s, T[s], flush=True); js.write_text(json.dumps(T, indent=1))
