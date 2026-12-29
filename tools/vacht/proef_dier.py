"""Test of de generator los van de mammoet werkt: een zelfgemaakte romp met het startprofiel van de wolf.

blender -b --factory-startup --python-exit-code 1 -P tools/vacht/proef_dier.py -- UIT.png
"""
import sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]; import groom, apparaat, profielen.wolf as wolf
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; n = 40; g = np.linspace(-1, 1, n + 1); v, f, uv = [], [], []
for a in range(3):                 # kubus met vierhoeken, opgeblazen tot een langgerekte romp
    for s in (-1, 1):
        b = len(v); A, B = np.meshgrid(g, g, indexing="ij"); q = np.zeros((A.size, 3)); q[:, a] = s; q[:, (a + 1) % 3] = A.ravel() * s; q[:, (a + 2) % 3] = B.ravel(); q /= np.linalg.norm(q, axis=1, keepdims=True); v += (q * (.75, .35, .35) + (0, 0, .6)).tolist(); k = a * 2 + (s > 0)
        for i in range(n):
            for j in range(n): h = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f.append([b + x * (n + 1) + y for x, y in h]); uv += [((k % 3 + .02 + .96 * x / n) / 3, (k // 3 + .02 + .96 * y / n) / 2) for x, y in h]
m = bpy.data.meshes.new("romp"); m.from_pydata(v, [], f); l = m.uv_layers.new(name="AndereNaam"); l.data.foreach_set("uv", np.array(uv).ravel()); m.shade_smooth(); o = bpy.data.objects.new("romp", m); sc.collection.objects.link(o); groom.maak(o, wolf)
z = bpy.data.objects.new("zon", bpy.data.lights.new("zon", "SUN")); z.data.energy = 4; z.rotation_euler = Vector((-.5, -.8, 1)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(z); w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .55, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6; sc.world = w; c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c; r = Vector((-.5, -1, .25)).normalized(); c.location = Vector((0, 0, .6)) + r * 4.4; c.rotation_euler = (-r).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 80
sc.render.engine = "CYCLES"; apparaat.kies(sc, None); sc.cycles.samples = 64; sc.render.resolution_x, sc.render.resolution_y = 800, 520; sc.render.filepath = str(Path(sys.argv[sys.argv.index("--") + 1]).resolve()); bpy.ops.render.render(write_still=True); print("KLAAR")
