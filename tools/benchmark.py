"""Haarbenchmark voor Cycles: een vlak vol rechte haren, vaste camera en licht. Slaat geen .blend op.

blender -b --factory-startup --python-exit-code 1 -P tools/benchmark.py -- UIT.png [--haren 200000] [--samples 16] [--denoise] [--breed 640] [--hoog 360]
Kies het apparaat met GENESIS_RENDER (auto, cpu, optix, ...), zie tools/apparaat.py.
Drukt een regel BENCH met JSON af: apparaat, instellingen, seconden en piekgeheugen volgens Cycles (hoogste Mem-waarde tijdens het renderen, scènegeheugen, niet het hele proces).
De eerste GPU-render na een update of herstart laadt kernels en is trager; meet dan twee keer.
"""
import argparse, json, re, sys, time
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent)); import apparaat

p = argparse.ArgumentParser(); p.add_argument("uit"); p.add_argument("--haren", type=int, default=200000); p.add_argument("--samples", type=int, default=16)
p.add_argument("--denoise", action="store_true"); p.add_argument("--breed", type=int, default=640); p.add_argument("--hoog", type=int, default=360)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; info = apparaat.kies(sc)
sc.cycles.samples = a.samples; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = a.denoise
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = a.breed, a.hoog, 100
sc.render.filepath = str(Path(a.uit).resolve()); sc.render.image_settings.file_format = "PNG"

bpy.ops.mesh.primitive_plane_add(size=2); vlak = bpy.context.active_object
if a.haren:
    vlak.modifiers.new("haar", "PARTICLE_SYSTEM"); s = vlak.particle_systems[0].settings
    s.type = "HAIR"; s.count = a.haren; s.hair_length = .15; s.display_step = 2; s.render_step = 3; s.root_radius = .2
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -1.6, 1.2); cam.rotation_euler = (.95, 0, 0)
lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA")); lamp.data.energy = 300; lamp.data.size = 2; lamp.location = (1, -1, 2); sc.collection.objects.link(lamp)
sc.world = bpy.data.worlds.new("w")

piek = [0.0]
def stats(regel):
    m = re.search(r"(?:Peak|Mem)[: ]+([\d.]+)([KMG])", str(regel))  # Cycles 5.3 meldt alleen Mem; het maximum is de piek
    if m: piek[0] = max(piek[0], float(m[1]) * {"K": 1 / 1024, "M": 1, "G": 1024}[m[2]])
bpy.app.handlers.render_stats.append(stats)

t = time.perf_counter(); bpy.ops.render.render(write_still=True)
print("BENCH " + json.dumps(dict(blender=bpy.app.version_string, **info, haren=a.haren, samples=a.samples, denoise=a.denoise,
                                 resolutie="%dx%d" % (a.breed, a.hoog), seconden=round(time.perf_counter() - t, 2), piek_mb=round(piek[0]) or None)))
