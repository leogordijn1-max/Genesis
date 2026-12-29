"""Vaste camera's en drie lichtsets voor het hele dier. Slaat niets op in het bestand.

blender -b DIER.blend --python-exit-code 1 -P tools/dier/beeld.py -- UITMAP --hoeken zij,kop [--licht buiten|neutraal|studio] [--breed 960] [--samples 40] [--pixel 1.25] [--klei] [--stand oog=1] [--regio x0,x1,y0,y1] [--cpu]
    [--licht buiten|neutraal|studio|tegen|donker] [--haar .3] [--lagen wol,dek] [--aandacht x,y,z,straal,binnen,buiten] [--zonderontruis] [--knop "dek|Groot: Sterkte=.4;..."]
Regio rendert alleen een uitsnede (0 tot 1, y vanaf onder) op volle beeldmaat.
"""
import argparse, json, sys, threading, time, subprocess
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector

# kijkrichting vanaf het doel, doel (m), beeldbreedte (m), hoogte/breedte, brandpunt (mm), diafragma
H = {"zij": ((0, -1, .03), (-.92, 0, 1.56), 6.5, .5625, 135, 16), "driekwart": ((-1, -1.05, .10), (-.95, -.05, 1.56), 6.3, .62, 100, 16), "achter": ((1, -.8, .12), (-.2, 0, 1.6), 5.2, .74, 100, 16), "voor": ((-1, -.12, .02), (-1.2, 0, 1.62), 3.6, 1.05, 135, 16),
     "kop": ((-1, -.95, .10), (-1.98, -.05, 2.02), 2.35, .80, 135, 11), "portret": ((-1, -.78, .03), (-1.90, -.08, 2.32), 1.72, 1.10, 135, 11), "wang": ((-.55, -1, .10), (-1.80, -.37, 2.36), .85, .85, 150, 16), "voorhoofd": ((-1, -.45, .25), (-2.02, -.08, 2.58), .95, .85, 150, 16),
     "oog": ((-.55, -1, .10), (-1.86, -.37, 2.49), .46, .75, 150, 16), "oogmacro": ((-.45, -1, .06), (-1.892, -.40, 2.548), .115, .72, 150, 22), "oogrechts": ((-.42, 1, .06), (-1.913, .358, 2.536), .115, .72, 150, 22), "slurf": ((-.85, -1, .06), (-2.20, -.16, 1.90), .74, .80, 150, 16), "macro": ((-.80, -1, .05), (-2.06, -.30, 2.20), .105, .75, 150, 32), "bocht": ((-.35, -1, .10), (-2.60, 0, 1.75), 2.5, .70, 135, 11),
     "tandbasis": ((-.70, -1, .10), (-2.16, -.27, 1.90), .42, .80, 150, 18), "tandpunt": ((-.8, -1, .15), (-2.9, -.55, .95), 1.9, .75, 135, 16), "slurfpunt": ((-.4, -1, .15), (-2.32, -.12, .42), .62, .85, 150, 16), "oor": ((-.3, -1, .08), (-1.47, -.42, 2.60), .72, .85, 150, 16),
     "voet": ((-.75, -1, .16), (-.92, -.50, .24), .95, .70, 135, 16), "voetachter": ((-.5, -1, .16), (1.22, -.42, .24), .95, .70, 135, 16), "zool": ((-.5, -.6, -1), (-.86, -.46, .02), .75, .85, 135, 22), "flank": ((-.12, -1, .05), (.25, -.80, 1.75), .62, .75, 150, 18), "schouder": ((-.35, -1, .10), (-.80, -.70, 1.90), 1.35, .80, 135, 16),
     "elleboog": ((-.35, -1, .05), (-.75, -.55, 1.02), 1.15, .90, 135, 16), "knie": ((-.35, -1, .08), (1.10, -.50, 1.05), 1.25, .90, 135, 16), "heup": ((.35, -1, .10), (1.25, -.60, 1.95), 1.35, .80, 135, 16), "buik": ((-.2, -1, -.12), (.2, -.55, 1.10), 1.9, .60, 135, 16), "staart": ((1, -.6, .10), (1.75, 0, 1.75), 1.2, 1.0, 135, 16), "rug": ((.1, -1, .75), (.1, -.3, 2.75), 2.4, .55, 135, 16),
     "punt": ((-.35, -1, .10), (-3.58, .60, 2.05), .22, .7, 135, 32), "front": ((-1, -.10, .02), (-1.95, -.02, 2.22), 2.1, 1.05, 135, 16), "tegenlicht": ((-.45, -1, .02), (-.35, -.25, 2.45), 2.6, .60, 135, 16), "haarmacro": ((-.3, -1, .08), (-.45, -.85, 1.75), .34, .66, 150, 22), "buikpoten": ((-.45, -1, .03), (.15, -.45, .85), 2.9, .60, 135, 16),
     "slurfheel": ((-.75, -1, .06), (-2.42, -.05, 1.30), 2.2, 1.05, 135, 16), "pony": ((-1, -.55, .12), (-1.90, -.05, 2.75), 1.35, .85, 135, 16), "flankvol": ((-.18, -1, .04), (.20, -.7, 1.70), 2.9, .66, 135, 16), "staartachter": ((1, -.45, .05), (1.5, 0, 1.65), 2.3, .9, 135, 16),
     "cinema": ((-1, -.72, -.035), (-.95, -.05, 1.56), 6.6, .5625, 85, 8)}


TEL = {}


def geheugen():
    """Werkgeheugen van dit proces in MB (alleen Windows)."""
    import ctypes, ctypes.wintypes as w
    class M(ctypes.Structure): _fields_ = [("cb", w.DWORD), ("fout", w.DWORD)] + [(f"s{i}", ctypes.c_size_t) for i in range(9)]
    try: m = M(); m.cb = ctypes.sizeof(M); K = ctypes.windll.kernel32; K.GetCurrentProcess.restype = w.HANDLE; f = K.K32GetProcessMemoryInfo; f.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD]; f(K.GetCurrentProcess(), ctypes.byref(m), m.cb); return int(m.s0 / 1e6)
    except (AttributeError, OSError): return 0


def telling(sc, dg=None):
    TEL["haren"] = {}
    for i in bpy.context.evaluated_depsgraph_get().objects if dg is None else dg.objects:
        if i.type == "CURVES" and i.name.startswith("vacht_") and not i.hide_render: TEL["haren"][i.name[6:]] = len(i.data.curves)


def haar(factor, lagen, aandacht, knoppen):
    """Vachtlagen instellen voor deze render: dichtheidsfactor, zichtbare lagen, aandachtsgebied en losse knoppen."""
    for o in bpy.data.objects:
        if o.type != "CURVES" or not o.name.startswith("vacht_"): continue
        naam = o.name[6:]; g = o.modifiers[0]; soc = {i.name: i.identifier for i in g.node_group.interface.items_tree if i.item_type == "SOCKET" and i.in_out == "INPUT"}
        def zet(k, w): getattr(g.properties.inputs, soc[k]).value = w
        zet("Wortels: Render", factor); o.hide_render = factor == 0 or bool(lagen) and naam not in lagen
        if aandacht: x = [float(q) for q in aandacht.split(",")]; zet("Wortels: Aandacht", x[:3]); zet("Wortels: Straal", x[3]); zet("Wortels: Binnen", x[4]); zet("Wortels: Buiten", x[5])
        for q in filter(None, knoppen.split(";")):
            k, w = q.split("="); l, k = k.split("|")
            if l in (naam, "alle"): zet(k, float(w))


def licht(sc, soort):
    """buiten = lage zon en hemel (als fase 3A), neutraal = egaal wit daglicht, studio = drie grote softboxen op een doorlopende grijze achtergrond."""
    w = bpy.data.worlds.new(soort); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; out = N("ShaderNodeOutputWorld"); b1 = N("ShaderNodeBackground"); b2 = N("ShaderNodeBackground"); lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMixShader"); L(lp.outputs["Is Camera Ray"], mx.inputs[0]); L(b1.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); sc.world = w
    def grond(kleur, zicht, ruw=.6, bocht=False):
        if bocht:      # doorlopende achtergrond, haaks op de kijkrichting van 'cinema'
            r = np.linspace(0, np.pi / 2, 24); R = 3.2; pr = [(-14, 0)] + [(9 + R * np.sin(h), R - R * np.cos(h)) for h in r] + [(9 + R, 11)]; k = Vector((1, .72, 0)).normalized(); d = Vector((-k.y, k.x, 0)); v = [tuple(k * x + d * y + Vector((0, 0, z - .001))) for x, z in pr for y in (-22, 22)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)]
        else: v, f = [(-30, -30, -.001), (30, -30, -.001), (30, 30, -.001), (-30, 30, -.001)], [(0, 1, 2, 3)]
        m = bpy.data.meshes.new("grond"); m.from_pydata(v, [], f); m.shade_smooth(); g = bpy.data.objects.new("grond", m); sc.collection.objects.link(g); s = bpy.data.materials.new("grond"); s.use_nodes = True; q = next(n for n in s.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (*kleur, 1); q.inputs["Roughness"].default_value = ruw; m.materials.append(s); g.visible_camera = zicht; return g
    def vlak(plek, doel, maat, watt, kleur=(1, 1, 1)):
        l = bpy.data.lights.new("softbox", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = maat; l.energy = watt; l.color = kleur; o = bpy.data.objects.new("softbox", l); o.location = plek; o.rotation_euler = (Vector(doel) - Vector(plek)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); o.visible_camera = False
    V = sc.view_settings; V.view_transform = "AgX"
    if soort == "buiten":
        sky = N("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"; sky.sun_disc = False; sky.sun_elevation = np.radians(32); sky.sun_rotation = np.radians(200); b1.inputs[1].default_value = .055; L(sky.outputs[0], b1.inputs[0]); tc = N("ShaderNodeTexCoord"); se = N("ShaderNodeSeparateXYZ"); rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].color = (.10, .095, .070, 1); e[0].position = .25; e[1].color = (.30, .33, .35, 1); e[1].position = .75; L(tc.outputs["Window"], se.inputs[0]); L(se.outputs[1], rp.inputs[0]); L(rp.outputs[0], b2.inputs[0])
        z = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); z.data.energy = 4; z.data.color = (1, .91, .80); z.data.angle = np.radians(1.2); z.rotation_euler = Vector((-.90, -.30, .78)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(z); grond((.17, .15, .11), False); V.look = "AgX - Medium High Contrast"; V.exposure = .55
    elif soort in ("tegen", "donker"):
        b1.inputs[0].default_value = (.75, .85, 1, 1); b1.inputs[1].default_value = .80 if soort == "tegen" else .10; b2.inputs[0].default_value = (.06, .07, .08, 1) if soort == "tegen" else (.004, .004, .004, 1)
        z = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); z.data.energy = 3.6 if soort == "tegen" else 3; z.data.color = (1, .88, .74); z.data.angle = np.radians(1.2); z.rotation_euler = (Vector((.40, .80, .55)) if soort == "tegen" else Vector((-.75, -.55, .75))).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(z); grond((.12, .11, .10), False); V.look = "AgX - Medium High Contrast"; V.exposure = .55
    elif soort == "neutraal":
        b1.inputs[0].default_value = (1, 1, 1, 1); b1.inputs[1].default_value = .55; b2.inputs[0].default_value = (.36, .36, .36, 1); vlak((-5, -7, 8), (-.8, 0, 1.5), (5, 5), 900); grond((.30, .30, .30), False); V.look = "None"; V.exposure = .55
    else:
        b1.inputs[0].default_value = (.75, .85, 1, 1); b1.inputs[1].default_value = .022; b2.inputs[0].default_value = (.05, .05, .05, 1)
        vlak((-4.2, -6.4, 5.4), (-1.6, 0, 1.9), (2.6, 2.6), 1500, (1, .93, .84)); vlak((-5.5, 5.5, 3.4), (-1.6, 0, 1.6), (2.0, 4.2), 420, (.80, .90, 1)); vlak((4.8, 4.2, 5.6), (.2, 0, 2.2), (4.5, 2.2), 1500, (.86, .93, 1)); vlak((1.5, -8.5, 2.2), (0, 0, 1.4), (5, 3), 60, (1, .97, .94)); vlak((5.5, 5.5, 7.5), (8, 6, 1.5), (4, 4), 420)
        grond((.085, .082, .079), True, .5, True); V.look = "AgX - Medium High Contrast"; V.exposure = .1


bpy.app.handlers.render_post.append(lambda sc, dg=None: telling(sc, dg))


def eindinstelling(sc, samples, grens=.02, ruw=0., pixel=3., ontruis=True, gpu=True):
    """Cycles-instellingen, gedeeld door de proefrenders en het F12-studiobestand."""
    C, R = sc.cycles, sc.render
    C.samples = samples; C.use_adaptive_sampling = True; C.adaptive_threshold = grens; C.use_denoising = ontruis; C.denoiser = "OPENIMAGEDENOISE"; C.denoising_use_gpu = gpu; C.max_bounces = 8; C.diffuse_bounces = 3; C.glossy_bounces = 3; C.transmission_bounces = 6; C.transparent_max_bounces = 8; C.sample_clamp_indirect = 4; C.offscreen_dicing_scale = 8; C.use_auto_tile = True; C.tile_size = 1024; R.resolution_percentage = 100; R.use_persistent_data = False
    if ruw:           # ontruist en ruw beeld mengen: de ontruiser alleen strijkt losse haren glad
        bpy.context.view_layer.cycles.denoising_store_passes = True; g = bpy.data.node_groups.new("mengen", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); sc.compositing_node_group = g; R.use_compositing = True; rl = g.nodes.new("CompositorNodeRLayers"); mx = g.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = ruw; u = g.nodes.new("NodeGroupOutput"); g.links.new(rl.outputs["Image"], mx.inputs[6]); g.links.new(rl.outputs["Noisy Image"], mx.inputs[7]); g.links.new(mx.outputs[2], u.inputs[0])
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == "SUBSURF" and m.use_adaptive_subdivision: m.adaptive_pixel_size = pixel


def main():
    p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--hoeken", default="zij"); p.add_argument("--licht", default="buiten"); p.add_argument("--breed", type=int, default=960); p.add_argument("--samples", type=int, default=40); p.add_argument("--pixel", type=float, default=1.25); p.add_argument("--klei", action="store_true"); p.add_argument("--stand", default=""); p.add_argument("--regio", default=""); p.add_argument("--cpu", action="store_true"); p.add_argument("--achter", default=""); p.add_argument("--haar", type=float, default=1.); p.add_argument("--lagen", default=""); p.add_argument("--aandacht", default=""); p.add_argument("--knop", default=""); p.add_argument("--ruw", type=float, default=0., help="deel van het beeld zonder ontruising, 0 tot 1"); p.add_argument("--grens", type=float, default=.02); p.add_argument("--model", default=""); p.add_argument("--zonderontruis", action="store_true"); p.add_argument("--zet", default="", help="materiaal:ingang=waarde, meer gescheiden door ;")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:]); uit = Path(a.uit).resolve(); uit.mkdir(parents=True, exist_ok=True); sc = bpy.context.scene; R = sc.render; R.engine = "CYCLES"
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import apparaat; app = apparaat.kies(sc, "cpu" if a.cpu else None)
    eindinstelling(sc, a.samples, a.grens, a.ruw, a.pixel, not a.zonderontruis, app["apparaat"] != "CPU")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.shape_keys:
            for s in filter(None, a.stand.split(",")):
                k, w = s.split("="); kb = o.data.shape_keys.key_blocks.get(k)
                if kb: kb.value = float(w)
    for g in list(bpy.data.materials) + list(bpy.data.node_groups):
        t = g.node_tree if isinstance(g, bpy.types.Material) else g
        if t and "KLEI" in t.nodes: t.nodes["KLEI"].outputs[0].default_value = float(a.klei)
    for q in filter(None, a.zet.split(";")):
        k, w = q.split("="); mat, ing = k.split(":"); next(n for n in bpy.data.materials[mat].node_tree.nodes if n.type == "GROUP").inputs[ing].default_value = float(w)
    for q in (n for m in bpy.data.materials if a.model and m.node_tree for n in m.node_tree.nodes if n.type == "BSDF_HAIR_PRINCIPLED"): q.model = a.model
    haar(a.haar, a.lagen, a.aandacht, a.knop); licht(sc, a.licht); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03; cam.data.clip_end = 200; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); js = uit / "meting.json"; T = json.loads(js.read_text()) if js.exists() else {}
    for naam in a.hoeken.split(","):
        r, doel, br, hv, f, dia = H[naam]; r = Vector(r).normalized(); doel = Vector(doel); af = br * f / 36; cam.data.lens = f; cam.location = doel + r * af; cam.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler(); ok, loc, *_ = sc.ray_cast(dg, cam.location, -r); scherp = (loc - cam.location).length if ok else af
        if naam == "macro" and ok: cam.location = loc + r * af; scherp = af
        cam.data.dof.use_dof = True; cam.data.dof.focus_distance = scherp; cam.data.dof.aperture_fstop = dia * (1 if br > .2 else 2); R.resolution_x = a.breed; R.resolution_y = int(a.breed * hv) // 2 * 2; g = bpy.data.objects["grond"]; g.hide_render = naam == "zool"
        if a.regio: R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = map(float, a.regio.split(","))
        s = naam + ("" if a.licht == "buiten" else "_" + a.licht) + ("_klei" if a.klei else "") + ("_" + a.stand.replace("=", "").replace(",", "_").replace(".", "") if a.stand else "") + a.achter; R.filepath = str(uit / (s + ".png")); stop = threading.Event(); top = [0]; ram = [0]
        def kijk():
            while not stop.is_set():
                try: top[0] = max(top[0], int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.split()[0]))
                except (OSError, ValueError, IndexError, subprocess.TimeoutExpired): return
                ram[0] = max(ram[0], geheugen()); stop.wait(.5)
        d = threading.Thread(target=kijk, daemon=True); d.start(); t0 = time.time(); bpy.ops.render.render(write_still=True); stop.set(); d.join()
        T[s] = dict(seconden=round(time.time() - t0, 1), vram_piek_mb=top[0], ram_piek_mb=ram[0], haar=a.haar, haren=TEL.get("haren"), breed=a.breed, samples=a.samples, pixel=a.pixel, licht=a.licht, apparaat=app["apparaat"], blender=bpy.app.version_string); print("BEELD", s, T[s], flush=True); js.write_text(json.dumps(T, indent=1))


if __name__ == "__main__": main()
